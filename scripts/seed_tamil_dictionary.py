#!/usr/bin/env python3
"""Seed a comprehensive built-in Tamil dictionary."""
import asyncio, sys, logging
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import select, func
from app.core.config import get_settings
from app.models.dictionary import DictionaryEntry

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

# (lemma, word, part_of_speech, meaning)
DICTIONARY = [
    # Nouns - body/nature
    ("மரம்","மரம்","noun","tree"), ("பூ","பூ","noun","flower"), ("பழம்","பழம்","noun","fruit"),
    ("இலை","இலை","noun","leaf"), ("வேர்","வேர்","noun","root"), ("கிளை","கிளை","noun","branch"),
    ("நீர்","நீர்","noun","water"), ("நெருப்பு","நெருப்பு","noun","fire"),
    ("மண்","மண்","noun","earth/soil"), ("காற்று","காற்று","noun","wind/air"),
    ("வானம்","வானம்","noun","sky"), ("கடல்","கடல்","noun","sea"),
    ("மலை","மலை","noun","mountain"), ("நதி","நதி","noun","river"),
    ("சூரியன்","சூரியன்","noun","sun"), ("நிலா","நிலா","noun","moon"),
    ("நட்சத்திரம்","நட்சத்திரம்","noun","star"), ("மழை","மழை","noun","rain"),
    ("பனி","பனி","noun","snow/dew"), ("இரவு","இரவு","noun","night"),
    ("பகல்","பகல்","noun","day"), ("காலை","காலை","noun","morning"),
    ("மாலை","மாலை","noun","evening"),
    # Animals
    ("நாய்","நாய்","noun","dog"), ("பூனை","பூனை","noun","cat"),
    ("பசு","பசு","noun","cow"), ("குதிரை","குதிரை","noun","horse"),
    ("யானை","யானை","noun","elephant"), ("சிங்கம்","சிங்கம்","noun","lion"),
    ("புலி","புலி","noun","tiger"), ("குரங்கு","குரங்கு","noun","monkey"),
    ("பறவை","பறவை","noun","bird"), ("மீன்","மீன்","noun","fish"),
    ("தவளை","தவளை","noun","frog"), ("பாம்பு","பாம்பு","noun","snake"),
    ("கோழி","கோழி","noun","hen"), ("காடை","காடை","noun","quail"),
    # People/family
    ("அம்மா","அம்மா","noun","mother"), ("அப்பா","அப்பா","noun","father"),
    ("அண்ணன்","அண்ணன்","noun","elder brother"), ("அக்கா","அக்கா","noun","elder sister"),
    ("தம்பி","தம்பி","noun","younger brother"), ("தங்கை","தங்கை","noun","younger sister"),
    ("மகன்","மகன்","noun","son"), ("மகள்","மகள்","noun","daughter"),
    ("பையன்","பையன்","noun","boy"), ("பெண்","பெண்","noun","girl/woman"),
    ("மனிதன்","மனிதன்","noun","man"), ("குழந்தை","குழந்தை","noun","child"),
    ("மாணவன்","மாணவன்","noun","student (m)"), ("மாணவர்","மாணவர்","noun","students/student"),
    # Places/objects
    ("வீடு","வீடு","noun","house"), ("கடை","கடை","noun","shop"),
    ("பள்ளி","பள்ளி","noun","school"), ("கோயில்","கோயில்","noun","temple"),
    ("ஊர்","ஊர்","noun","village/town"), ("நகரம்","நகரம்","noun","city"),
    ("சாலை","சாலை","noun","road"), ("வயல்","வயல்","noun","field"),
    ("புத்தகம்","புத்தகம்","noun","book"), ("மேசை","மேசை","noun","table"),
    ("நாற்காலி","நாற்காலி","noun","chair"), ("கதவு","கதவு","noun","door"),
    ("சன்னல்","சன்னல்","noun","window"), ("படம்","படம்","noun","picture/film"),
    ("கணினி","கணினி","noun","computer"), ("தொலைபேசி","தொலைபேசி","noun","telephone"),
    # Verbs (root forms)
    ("படி","படி","verb","to study/read"), ("எழுது","எழுது","verb","to write"),
    ("பேசு","பேசு","verb","to speak"), ("கேள்","கேள்","verb","to hear/ask"),
    ("பார்","பார்","verb","to see/look"), ("வா","வா","verb","to come"),
    ("போ","போ","verb","to go"), ("செல்","செல்","verb","to go"),
    ("வரு","வரு","verb","to come"), ("நட","நட","verb","to walk"),
    ("ஓடு","ஓடு","verb","to run"), ("நில்","நில்","verb","to stand"),
    ("உட்கார்","உட்கார்","verb","to sit"), ("படு","படு","verb","to lie down"),
    ("தூங்கு","தூங்கு","verb","to sleep"), ("எழு","எழு","verb","to wake/rise"),
    ("சாப்பிடு","சாப்பிடு","verb","to eat"), ("குடி","குடி","verb","to drink"),
    ("சமை","சமை","verb","to cook"), ("வாங்கு","வாங்கு","verb","to buy"),
    ("விற்று","விற்று","verb","to sell"), ("கொடு","கொடு","verb","to give"),
    ("எடு","எடு","verb","to take"), ("வை","வை","verb","to keep/put"),
    ("திற","திற","verb","to open"), ("மூடு","மூடு","verb","to close"),
    ("அழு","அழு","verb","to cry"), ("சிரி","சிரி","verb","to laugh"),
    ("விளையாடு","விளையாடு","verb","to play"), ("பாடு","பாடு","verb","to sing"),
    ("ஆடு","ஆடு","verb","to dance"), ("வரை","வரை","verb","to draw"),
    # Adjectives
    ("நல்ல","நல்ல","adjective","good"), ("கெட்ட","கெட்ட","adjective","bad"),
    ("பெரிய","பெரிய","adjective","big"), ("சிறிய","சிறிய","adjective","small"),
    ("அழகான","அழகான","adjective","beautiful"), ("உயரமான","உயரமான","adjective","tall"),
    ("குட்டையான","குட்டையான","adjective","short"), ("கனமான","கனமான","adjective","heavy"),
    ("இலகுவான","இலகுவான","adjective","light"), ("வேகமான","வேகமான","adjective","fast"),
    ("மெதுவான","மெதுவான","adjective","slow"), ("சூடான","சூடான","adjective","hot"),
    ("குளிரான","குளிரான","adjective","cold"), ("புதிய","புதிய","adjective","new"),
    ("பழைய","பழைய","adjective","old"),
    # Colors
    ("சிவப்பு","சிவப்பு","noun","red"), ("நீலம்","நீலம்","noun","blue"),
    ("பச்சை","பச்சை","noun","green"), ("மஞ்சள்","மஞ்சள்","noun","yellow"),
    ("கருப்பு","கருப்பு","noun","black"), ("வெள்ளை","வெள்ளை","noun","white"),
    ("ஆரஞ்சு","ஆரஞ்சு","noun","orange"), ("வெள்ளி","வெள்ளி","noun","silver"),
    # Numbers
    ("ஒன்று","ஒன்று","number","one"), ("இரண்டு","இரண்டு","number","two"),
    ("மூன்று","மூன்று","number","three"), ("நான்கு","நான்கு","number","four"),
    ("ஐந்து","ஐந்து","number","five"), ("ஆறு","ஆறு","number","six"),
    ("ஏழு","ஏழு","number","seven"), ("எட்டு","எட்டு","number","eight"),
    ("ஒன்பது","ஒன்பது","number","nine"), ("பத்து","பத்து","number","ten"),
    # Common words
    ("நான்","நான்","pronoun","I"), ("நீ","நீ","pronoun","you"),
    ("அவன்","அவன்","pronoun","he"), ("அவள்","அவள்","pronoun","she"),
    ("அது","அது","pronoun","it"), ("நாம்","நாம்","pronoun","we"),
    ("இது","இது","pronoun","this"), ("அந்த","அந்த","adjective","that"),
    ("இந்த","இந்த","adjective","this"), ("என்","என்","pronoun","my"),
    ("உன்","உன்","pronoun","your"), ("இல்லை","இல்லை","adverb","no/not"),
    ("ஆம்","ஆம்","adverb","yes"), ("மிகவும்","மிகவும்","adverb","very"),
    ("மட்டும்","மட்டும்","adverb","only"), ("இப்போது","இப்போது","adverb","now"),
    ("நேற்று","நேற்று","adverb","yesterday"), ("நாளை","நாளை","adverb","tomorrow"),
    ("இன்று","இன்று","adverb","today"), ("எப்போது","எப்போது","adverb","when"),
    ("எங்கே","எங்கே","adverb","where"), ("ஏன்","ஏன்","adverb","why"),
    ("எப்படி","எப்படி","adverb","how"), ("என்ன","என்ன","pronoun","what"),
    # Additional verbs
    ("அனுப்பு","அனுப்பு","verb","to send"), ("பெறு","பெறு","verb","to receive"),
    ("அறி","அறி","verb","to know"), ("புரி","புரி","verb","to understand"),
    ("நினை","நினை","verb","to think/remember"), ("மறு","மறு","verb","to forget/deny"),
    ("கற்று","கற்று","verb","to learn"), ("கற்பி","கற்பி","verb","to teach"),
    ("வெல்","வெல்","verb","to win"), ("தோல்","தோல்","verb","to lose"),
    ("தொடங்கு","தொடங்கு","verb","to start"), ("முடி","முடி","verb","to finish"),
    ("சொல்","சொல்","verb","to say/tell"), ("கேட்கு","கேட்கு","verb","to ask/listen"),
    ("காட்டு","காட்டு","verb","to show"), ("மாற்று","மாற்று","verb","to change"),
    ("திரும்பு","திரும்பு","verb","to return"), ("நடத்து","நடத்து","verb","to conduct"),
    ("கட்டு","கட்டு","verb","to build/tie"), ("உடை","உடை","verb","to break"),
    ("விடு","விடு","verb","to leave/release"),
]


async def main():
    settings = get_settings()
    engine = create_async_engine(settings.database_url, echo=False)
    factory = async_sessionmaker(engine, expire_on_commit=False)

    async with factory() as session:
        existing = await session.scalar(select(func.count()).select_from(DictionaryEntry))
        if existing and existing > 10:
            logger.info(f"Dictionary already has {existing} entries. Skipping.")
            await engine.dispose()
            return

        entries = [
            DictionaryEntry(
                lemma=lemma, word=word,
                part_of_speech=pos, meaning=meaning,
                source_repository="builtin", confidence=1.0,
            )
            for lemma, word, pos, meaning in DICTIONARY
        ]
        session.add_all(entries)
        await session.commit()
        logger.info(f"Seeded {len(entries)} dictionary entries.")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
