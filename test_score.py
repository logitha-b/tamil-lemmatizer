import asyncio, sys
sys.path.insert(0, '/app')

async def t():
    from app.core.database import AsyncSessionFactory
    from app.engines import (UnicodeNormalizerEngine, TokenAnalyzerEngine,
        MorphologicalEngine, SandhiEngine, CandidateGenerator,
        ConfidenceEngine, CandidateRanker, GrammarValidator,
        ContextValidator, CorpusValidator, ReverseGenerator,
        ExplainabilityEngine, DictionaryEngine, EvolutionGraphBuilder)
    from app.repositories import (DictionaryRepository,
        LemmaHistoryRepository, TransformationMemoryRepository)
    from app.services.lemmatization_service import LemmatizationService
    from app.schemas.lemma import LemmatizeRequest

    morph = MorphologicalEngine()
    sandhi = SandhiEngine()
    conf = ConfidenceEngine()

    async with AsyncSessionFactory() as session:
        dict_repo = DictionaryRepository(session)
        hist_repo = LemmaHistoryRepository(session)
        mem_repo = TransformationMemoryRepository(session)
        dict_engine = DictionaryEngine(dict_repo)

        svc = LemmatizationService(
            normalizer=UnicodeNormalizerEngine(),
            token_analyzer=TokenAnalyzerEngine(),
            candidate_generator=CandidateGenerator(morph, sandhi),
            confidence_engine=conf,
            ranker=CandidateRanker(conf),
            grammar_validator=GrammarValidator(),
            context_validator=ContextValidator(None),
            corpus_validator=CorpusValidator(None),
            reverse_generator=ReverseGenerator(),
            explainer=ExplainabilityEngine(),
            dictionary_engine=dict_engine,
            graph_builder=EvolutionGraphBuilder(),
            history_repo=hist_repo,
            memory_repo=mem_repo,
        )

        req = LemmatizeRequest(word='எழுத்தெல்லாம்', explain=False)
        resp = await svc.lemmatize(req)
        print(f'FINAL: {resp.lemma}')
        for c in resp.all_candidates[:5]:
            s = c.scores
            print(f'  {c.candidate}: dict={s.dictionary_score:.2f} rule={s.rule_score:.2f} final={s.final_score:.2f} verified={c.is_dictionary_verified}')

asyncio.run(t())
