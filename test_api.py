import asyncio, sys, json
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

        # Kural 1 words
        tests = [
            ('அகர',           'அகரம்'),
            ('முதல',          'முதல்'),
            ('எழுத்தெல்லாம்', 'எழுத்து'),
            ('ஆதி',           'ஆதி'),
            ('பகவன்',         'பகவன்'),
            ('முதற்றே',       'முதல்'),
            ('உலகு',          'உலகம்'),
            # Additional tests
            ('மரங்கள்',        'மரம்'),
            ('படித்தான்',     'படி'),
            ('சென்றான்',      'செல்'),
            ('வீட்டில்',      'வீடு'),
            ('ஓடினான்',       'ஓடு'),
            ('எழுதினார்',     'எழுது'),
        ]

        ok = 0
        for word, expected in tests:
            req = LemmatizeRequest(word=word, explain=False)
            resp = await svc.lemmatize(req)
            mark = 'OK' if resp.lemma == expected else f'XX(got:{resp.lemma})'
            if resp.lemma == expected:
                ok += 1
            print(f'{mark} {word}')

        print(f'\nScore: {ok}/{len(tests)}')

asyncio.run(t())
