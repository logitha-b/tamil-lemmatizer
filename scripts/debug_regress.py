"""Debug காமத்திற்கு and அழுக்கு regressions."""
import sys, asyncio
sys.path.insert(0, '/app')
async def debug():
    from app.core.database import AsyncSessionFactory
    from app.engines import (UnicodeNormalizerEngine, TokenAnalyzerEngine,
        MorphologicalEngine, SandhiEngine, CandidateGenerator, ConfidenceEngine,
        CandidateRanker, GrammarValidator, ContextValidator, CorpusValidator,
        ReverseGenerator, ExplainabilityEngine, DictionaryEngine, EvolutionGraphBuilder)
    from app.repositories import (DictionaryRepository, LemmaHistoryRepository,
        TransformationMemoryRepository)
    from app.services.lemmatization_service import LemmatizationService
    from app.schemas.lemma import LemmatizeRequest
    import logging; logging.disable(logging.CRITICAL)
    async with AsyncSessionFactory() as session:
        svc = LemmatizationService(
            normalizer=UnicodeNormalizerEngine(), token_analyzer=TokenAnalyzerEngine(),
            candidate_generator=CandidateGenerator(MorphologicalEngine(), SandhiEngine()),
            confidence_engine=ConfidenceEngine(), ranker=CandidateRanker(ConfidenceEngine()),
            grammar_validator=GrammarValidator(), context_validator=ContextValidator(None),
            corpus_validator=CorpusValidator(None), reverse_generator=ReverseGenerator(),
            explainer=ExplainabilityEngine(),
            dictionary_engine=DictionaryEngine(DictionaryRepository(session)),
            graph_builder=EvolutionGraphBuilder(), history_repo=LemmaHistoryRepository(session),
            memory_repo=TransformationMemoryRepository(session),
        )
        for word, expected in [("காமத்திற்கு","காமம்"), ("அழுக்கு","அழுக்கு")]:
            resp = await svc.lemmatize(LemmatizeRequest(word=word, explain=True))
            print(f"\n=== {word} expected={expected} got={resp.lemma} ===")
            if resp.all_candidates:
                for c in sorted(resp.all_candidates, key=lambda x: -x.scores.final_score)[:6]:
                    print(f"  {c.candidate:20} dict={c.scores.dictionary_score:.2f} "
                          f"rule={c.scores.rule_score:.2f} final={c.scores.final_score:.2f} "
                          f"verified={c.is_dictionary_verified} src={c.source_engine}")
asyncio.run(debug())
