"""Lemmatization service - orchestrates all NLP engines end to end."""
from __future__ import annotations
import time
import uuid
from app.engines import (
    UnicodeNormalizerEngine, TokenAnalyzerEngine, CandidateGenerator,
    ConfidenceEngine, CandidateRanker, GrammarValidator, ContextValidator,
    CorpusValidator, ReverseGenerator, ExplainabilityEngine, DictionaryEngine,
    EvolutionGraphBuilder,
)
from app.repositories import (
    LemmaHistoryRepository, TransformationMemoryRepository
)
from app.schemas.lemma import (
    LemmatizeRequest, LemmatizeResponse, LemmaCandidate,
    TransformationStep, ScoreBreakdown, ExplanationResult,
    SentenceLemmatizeRequest, SentenceLemmatizeResponse, TokenLemma,
)
from app.models.lemma_history import LemmaHistory
from app.core.logging import get_logger

logger = get_logger(__name__)


class LemmatizationService:
    """
    Full pipeline:
    Input → Unicode Normalizer → Token Analyzer → Candidate Generator
    → Morphological → Sandhi → Dictionary Verify → Grammar Validate
    → Context Validate → Corpus Validate → Reverse Generate → Rank → Explain
    → Persist → Return
    """

    def __init__(
        self,
        normalizer: UnicodeNormalizerEngine,
        token_analyzer: TokenAnalyzerEngine,
        candidate_generator: CandidateGenerator,
        confidence_engine: ConfidenceEngine,
        ranker: CandidateRanker,
        grammar_validator: GrammarValidator,
        context_validator: ContextValidator,
        corpus_validator: CorpusValidator,
        reverse_generator: ReverseGenerator,
        explainer: ExplainabilityEngine,
        dictionary_engine: DictionaryEngine,
        graph_builder: EvolutionGraphBuilder,
        history_repo: LemmaHistoryRepository,
        memory_repo: TransformationMemoryRepository,
    ) -> None:
        self._normalizer = normalizer
        self._token_analyzer = token_analyzer
        self._candidate_generator = candidate_generator
        self._confidence = confidence_engine
        self._ranker = ranker
        self._grammar = grammar_validator
        self._context = context_validator
        self._corpus = corpus_validator
        self._reverse = reverse_generator
        self._explainer = explainer
        self._dictionary = dictionary_engine
        self._graph = graph_builder
        self._history_repo = history_repo
        self._memory_repo = memory_repo

    async def lemmatize(self, request: LemmatizeRequest) -> LemmatizeResponse:
        start = time.perf_counter()
        logger.info("lemmatize_start", word=request.word)

        # Step 1: Unicode normalization
        norm_result = await self._normalizer.normalize(request.word)
        normalized = norm_result.normalized

        # Step 2: Check transformation memory for known path
        if not request.isolate_memory:
            memory_hit = await self._memory_repo.find_best_path(normalized)
            if memory_hit and memory_hit.average_confidence >= 0.75:
                lemma = memory_hit.lemma
                confidence = memory_hit.average_confidence
                logger.info("memory_hit", word=normalized, lemma=lemma)
                elapsed = (time.perf_counter() - start) * 1000
                return LemmatizeResponse(
                    original_word=request.word,
                    normalized_word=normalized,
                    lemma=lemma,
                    confidence=confidence,
                    explanation=None,
                    execution_time_ms=elapsed,
                )

        # Step 3: Token analysis
        features = await self._token_analyzer.analyze(normalized)

        # Step 4: Generate candidates
        raw_candidates = await self._candidate_generator.generate(features)

        # Step 5: Score each candidate
        scored: list[dict] = []

        # Pre-check: verify the word itself in dictionary first.
        # Inject candidates based on match type and quality:
        # - exact/word_form: always inject (direct dictionary knowledge)
        # - fuzzy: inject ONLY if the matched lemma is significantly shorter
        #   than the input (genuine reduction) AND not a completely different word.
        #   This blocks bad fuzzy matches like கரையவில்லை→வில்லை
        #   while keeping good ones like மரத்தினால்→மரம், கடல்→கடல்.
        word_dict_result = await self._dictionary.verify(normalized)
        match_type = word_dict_result.get("match_type", "")
        matched_lemma = word_dict_result.get("matched_lemma")

        should_inject = False
        if word_dict_result["is_verified"] and matched_lemma:
            if match_type in ("exact", "word_form"):
                should_inject = True

        if should_inject:
            dict_lemma = matched_lemma
            from app.engines.interfaces import LemmaCandidate as LC
            if dict_lemma != normalized:
                raw_candidates.insert(0, LC(
                    candidate=dict_lemma,
                    path=[{"step": "dictionary_lookup", "input": normalized, "output": dict_lemma}],
                    operations=["dictionary_lookup"],
                    initial_confidence=0.95 if match_type in ("exact", "word_form") else 0.80,
                    source_engine="dictionary",
                ))
            else:
                # Word IS its own lemma — lower confidence so morph can beat it
                raw_candidates.insert(0, LC(
                    candidate=normalized,
                    path=[{"step": "dictionary_identity", "input": normalized, "output": normalized}],
                    operations=["dictionary_identity"],
                    initial_confidence=0.82,  # above morph identity (0.75) but below explicit lookup
                    source_engine="dictionary",
                ))

        for cand in raw_candidates:
            dict_result = await self._dictionary.verify(cand.candidate)
            grammar_result = await self._grammar.validate(
                cand.candidate, normalized, features.probable_pos
            )
            corpus_result = await self._corpus.validate(cand.candidate)
            context_result = await self._context.validate(
                candidate=cand.candidate,
                context_words=request.context or [],
                left_words=request.left_context or [],
                right_words=request.right_context or [],
                sentence=request.sentence,
            )
            reverse_result = await self._reverse.validate(
                normalized, cand.candidate, cand.path
            )

            # Memory score: how often we've seen this lemma for similar words
            memory_score = 0.3
            mem = await self._memory_repo.find_best_path(normalized)
            if mem and mem.lemma == cand.candidate:
                memory_score = min(1.0, 0.3 + mem.execution_count * 0.05)

            rule_score = cand.initial_confidence

            # Add edge to evolution graph
            if cand.path:
                for step in cand.path:
                    self._graph.add_transformation(
                        source_state=step.get("input", normalized),
                        target_state=step.get("output", cand.candidate),
                        transformation_name=step.get("step", "unknown"),
                        confidence=cand.initial_confidence,
                    )

            scored.append({
                "candidate": cand.candidate,
                "path": cand.path,
                "source_engine": cand.source_engine,
                "rule_score": rule_score,
                # If this candidate came from dictionary lookup, give it max dict score
                "dictionary_score": 1.0 if cand.source_engine == "dictionary" else dict_result["confidence"],
                "grammar_score": grammar_result["confidence"],
                "corpus_score": corpus_result["corpus_score"],
                "context_score": context_result["context_score"],
                "transformation_score": rule_score,
                "reverse_validation_score": reverse_result["confidence"],
                "memory_score": memory_score,
                # Dictionary candidate always verified; identity candidate NOT verified
                # if dict maps the word to a different lemma (prevents raw word from winning)
                "is_dictionary_verified": (
                    True if cand.source_engine == "dictionary"
                    else (
                        dict_result["is_verified"] and
                        dict_result.get("matched_lemma") == cand.candidate
                    )
                ),
                "is_grammar_valid": grammar_result["is_valid"],
                "reverse_match": reverse_result["exact_match"],
                "reverse_generated": reverse_result["regenerated"],
            })

        # Step 6: Rank candidates
        ranked = self._ranker.rank(scored)
        best = ranked[0] if ranked else None

        if best is None:
            lemma = normalized
            final_conf = 0.1
        else:
            lemma = best.candidate
            final_conf = best.final_score

        # Step 7: Build response candidates
        response_candidates = [
            LemmaCandidate(
                candidate=r.candidate,
                transformation_path=[
                    TransformationStep(
                        step_index=i,
                        engine=step.get("step", ""),
                        rule_name=step.get("rule"),
                        input_state=step.get("input", ""),
                        output_state=step.get("output", r.candidate),
                        confidence=step.get("confidence", r.final_score),
                        execution_time_ms=0.0,
                    )
                    for i, step in enumerate(r.path)
                ],
                scores=ScoreBreakdown(
                    dictionary_score=r.dictionary_score,
                    grammar_score=r.grammar_score,
                    rule_score=r.rule_score,
                    context_score=r.context_score,
                    corpus_score=r.corpus_score,
                    transformation_score=r.transformation_score,
                    reverse_validation_score=r.reverse_validation_score,
                    memory_score=r.memory_score,
                    final_score=r.final_score,
                ),
                source_engine=r.source_engine,
                is_dictionary_verified=r.is_dictionary_verified,
                is_grammar_valid=r.is_grammar_valid,
                reverse_match=r.reverse_match,
            )
            for r in ranked
        ]

        # Step 8: Explain
        explanation = None
        if request.explain and best:
            rules_used = [step.get("rule") for step in best.path if step.get("rule")]
            best_scored = next((s for s in scored if s["candidate"] == best.candidate), {})

            # Normalize path steps to match TransformationStep schema
            normalized_path = []
            for i, step in enumerate(best.path):
                normalized_path.append({
                    "step_index": i,
                    "engine": step.get("step", step.get("engine", "unknown")),
                    "rule_name": step.get("rule", step.get("rule_name")),
                    "input_state": step.get("input", step.get("input_state", request.word)),
                    "output_state": step.get("output", step.get("output_state", best.candidate)),
                    "confidence": step.get("confidence", best.final_score),
                    "execution_time_ms": step.get("execution_time_ms", 0.0),
                })

            # Build detailed morpheme step chain using MorphemeChainBuilder
            from app.engines.explainability_engine import MorphemeChainBuilder
            detailed_steps = MorphemeChainBuilder.build(request.word, best.candidate, best.path)

            exp_dict = await self._explainer.explain(
                original_word=request.word,
                normalized_word=normalized,
                all_candidates=scored,
                selected_candidate={"candidate": best.candidate, "path": detailed_steps},
                rules_used=[r for r in rules_used if r],
                dictionary_verified=best_scored.get("is_dictionary_verified", False),
                grammar_valid=best_scored.get("is_grammar_valid", True),
                context_evidence=None,
                corpus_evidence=None,
                reverse_validation={"exact_match": best_scored.get("reverse_match", False)},
                final_confidence=final_conf,
            )

            # Build ExplanationResult safely
            try:
                explanation = ExplanationResult(**{
                    k: v for k, v in exp_dict.items()
                    if k in ExplanationResult.model_fields
                })
            except Exception as exp_err:
                logger.warning("explanation_build_error", error=str(exp_err))
                explanation = None

        # Step 9: Persist history
        history_entry = LemmaHistory(
            original_word=request.word,
            predicted_lemma=lemma,
            confidence_score=final_conf,
            rule_score=best.rule_score if best else 0.0,
            grammar_score=best.grammar_score if best else 0.0,
            dictionary_score=best.dictionary_score if best else 0.0,
            corpus_score=best.corpus_score if best else 0.0,
            reverse_validation_score=best.reverse_validation_score if best else 0.0,
        )
        await self._history_repo.create(history_entry)

        # Step 10: Record successful path in memory (isolated during evaluation)
        if not request.isolate_memory and best and best.final_score >= 0.70:
            is_valid = best.is_dictionary_verified or best.is_grammar_valid or best.reverse_match
            await self._memory_repo.record_successful_path(
                word=normalized,
                lemma=lemma,
                steps=best.path,
                confidence=final_conf,
                is_linguistically_valid=is_valid,
            )

        elapsed = (time.perf_counter() - start) * 1000
        logger.info("lemmatize_complete", word=request.word, lemma=lemma, confidence=final_conf, ms=elapsed)

        return LemmatizeResponse(
            original_word=request.word,
            normalized_word=normalized,
            lemma=lemma,
            confidence=final_conf,
            all_candidates=response_candidates,
            explanation=explanation,
            execution_time_ms=elapsed,
        )

    async def lemmatize_sentence(
        self, request: SentenceLemmatizeRequest
    ) -> SentenceLemmatizeResponse:
        start = time.perf_counter()
        tokens = request.sentence.split()
        results: list[TokenLemma] = []

        from app.engines.compound_splitter import CompoundSplitter
        from app.schemas.lemma import CompoundPart
        splitter = CompoundSplitter()

        pos = 0
        for token in tokens:
            # Try compound splitting first
            parts = splitter.split(token)
            if parts and len(parts) > 1:
                # Token is a compound — emit one TokenLemma per component
                for j, (surface, lemma_hint) in enumerate(parts):
                    # Use the compound dict lemma directly — it's the authoritative source
                    # Do NOT re-lemmatize, as that can over-strip classical roots
                    final_lemma = lemma_hint if lemma_hint else surface
                    results.append(TokenLemma(
                        token=token,
                        lemma=final_lemma,
                        confidence=0.90,
                        position=pos,
                        is_compound=True,
                        components=[CompoundPart(surface=surface, lemma=final_lemma)],
                    ))
                    pos += 1
            else:
                # Single token — normal lemmatization
                lemma_req = LemmatizeRequest(word=token, context=tokens, explain=False)
                try:
                    resp = await self.lemmatize(lemma_req)
                    results.append(TokenLemma(
                        token=token, lemma=resp.lemma,
                        confidence=resp.confidence, position=pos,
                        is_compound=False, components=[],
                    ))
                except Exception as exc:
                    logger.warning("token_lemmatize_error", token=token, error=str(exc))
                    results.append(TokenLemma(
                        token=token, lemma=token, confidence=0.0, position=pos,
                        is_compound=False, components=[],
                    ))
                pos += 1

        elapsed = (time.perf_counter() - start) * 1000
        return SentenceLemmatizeResponse(
            original_sentence=request.sentence,
            tokens=results,
            execution_time_ms=elapsed,
        )
