import sys, asyncio
sys.path.insert(0, '/app')
async def fix():
    from app.core.database import AsyncSessionFactory
    from sqlalchemy import text
    # Run the ablative tests to see what's actually happening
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
        for word, expected in [("கடலிலிருந்து","கடல்"), ("அழுக்கு","அழுக்கு")]:
            resp = await svc.lemmatize(LemmatizeRequest(word=word, explain=True))
            print(f"\n{word} -> {resp.lemma} (expected {expected})")
            if resp.all_candidates:
                for c in sorted(resp.all_candidates, key=lambda x: -x.scores.final_score)[:4]:
                    print(f"  {c.candidate:20} dict={c.scores.dictionary_score:.2f} rule={c.scores.rule_score:.2f} final={c.scores.final_score:.2f} verified={c.is_dictionary_verified}")

asyncio.run(fix())
