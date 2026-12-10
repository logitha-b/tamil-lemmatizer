#!/usr/bin/env python3
"""Seed Thirukural and classical Tamil words into the dictionary."""
import asyncio, sys, logging
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import select, func
from app.core.config import get_settings
from app.models.dictionary import DictionaryEntry

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

# (lemma, word, pos, meaning)  — classical Tamil / Thirukural vocabulary
THIRUKURAL_DICT = [
    # Kural 1 words
    ("அகரம்","அகரம்","noun","the letter A, beginning"),
    ("அகர","அகர","noun","beginning (classical form)"),
    ("முதல்","முதல்","noun","first, beginning"),
    ("முதல","முதல","noun","that which is first (classical)"),
    ("எழுத்து","எழுத்து","noun","letter, writing"),
    ("எழுத்துக்கள்","எழுத்து","noun","letters (plural)"),
    ("ஆதி","ஆதி","noun","the beginning, the primordial"),
    ("பகவன்","பகவன்","noun","God, the Divine one"),
    ("பகவான்","பகவான்","noun","God, Lord"),
    ("உலகு","உலகு","noun","the world"),
    ("உலகம்","உலகம்","noun","world"),
    # Classical verbs
    ("கல்","கல்","verb","to learn"),
    ("கற்று","கற்று","verb","having learned"),
    ("கற்க","கற்க","verb","learn (imperative)"),
    ("செய்","செய்","verb","to do, perform"),
    ("செய்க","செய்க","verb","do (imperative, classical)"),
    ("வாழ்","வாழ்","verb","to live"),
    ("வாழ்க","வாழ்க","verb","may you live (blessing)"),
    ("காண்","காண்","verb","to see"),
    ("கூறு","கூறு","verb","to say, tell"),
    ("நட","நட","verb","to walk, behave"),
    ("ஒழுகு","ஒழுகு","verb","to flow, conduct oneself"),
    ("அஞ்சு","அஞ்சு","verb","to fear"),
    ("தெரி","தெரி","verb","to know, understand"),
    ("விரும்பு","விரும்பு","verb","to desire, love"),
    # Classical nouns — virtue and ethics
    ("அறம்","அறம்","noun","virtue, righteousness, dharma"),
    ("பொருள்","பொருள்","noun","wealth, meaning, thing"),
    ("இன்பம்","இன்பம்","noun","pleasure, joy, happiness"),
    ("வீடு","வீடு","noun","liberation, house"),
    ("ஒழுக்கம்","ஒழுக்கம்","noun","discipline, moral conduct"),
    ("அன்பு","அன்பு","noun","love, affection"),
    ("அன்பினால்","அன்பு","noun","through love"),
    ("நட்பு","நட்பு","noun","friendship"),
    ("கடன்","கடன்","noun","duty, debt"),
    ("மெய்","மெய்","noun","body, truth"),
    ("பொய்","பொய்","noun","lie, falsehood"),
    ("துன்பம்","துன்பம்","noun","sorrow, suffering"),
    ("இன்னாமை","இன்னாமை","noun","not causing pain"),
    ("மகிழ்ச்சி","மகிழ்ச்சி","noun","happiness, joy"),
    # Governance
    ("அரசு","அரசு","noun","government, king"),
    ("அரசன்","அரசன்","noun","king"),
    ("நீதி","நீதி","noun","justice"),
    ("படை","படை","noun","army"),
    ("ஊழ்","ஊழ்","noun","fate, destiny"),
    # Knowledge
    ("கல்வி","கல்வி","noun","education, learning"),
    ("அறிவு","அறிவு","noun","intelligence, wisdom"),
    ("ஞானம்","ஞானம்","noun","spiritual wisdom"),
    ("கேள்வி","கேள்வி","noun","question, what is heard"),
    ("புத்தகம்","புத்தகம்","noun","book"),
    ("நூல்","நூல்","noun","book, thread, scripture"),
    # People
    ("மக்கள்","மக்கள்","noun","people, children"),
    ("பெரியோர்","பெரியோர்","noun","great people, elders"),
    ("சான்றோர்","சான்றோர்","noun","virtuous people"),
    ("குடி","குடி","noun","lineage, people, family"),
    ("இல்","இல்","noun","household (classical)"),
    ("இல்லம்","இல்லம்","noun","home, household"),
    ("இல்லறம்","இல்லறம்","noun","domestic life"),
    ("மனைவி","மனைவி","noun","wife"),
    ("கணவன்","கணவன்","noun","husband"),
    ("மகன்","மகன்","noun","son"),
    ("மகள்","மகள்","noun","daughter"),
    ("தாய்","தாய்","noun","mother"),
    ("தந்தை","தந்தை","noun","father"),
    ("நண்பன்","நண்பன்","noun","friend (male)"),
    ("நண்பி","நண்பி","noun","friend (female)"),
    # Nature (classical)
    ("நீர்","நீர்","noun","water (classical)"),
    ("தீ","தீ","noun","fire"),
    ("மண்","மண்","noun","earth, soil"),
    ("வளி","வளி","noun","air, wind (classical)"),
    ("ஆகாயம்","ஆகாயம்","noun","sky, space"),
    ("கடல்","கடல்","noun","sea, ocean"),
    ("மலை","மலை","noun","mountain"),
    ("காடு","காடு","noun","forest"),
    ("வயல்","வயல்","noun","field, paddy field"),
    ("ஆறு","ஆறு","noun","river"),
    ("மழை","மழை","noun","rain"),
    ("வெயில்","வெயில்","noun","sunlight, heat"),
    # Pronouns (classical)
    ("யான்","யான்","pronoun","I (classical literary)"),
    ("யாம்","யாம்","pronoun","we (classical literary)"),
    ("நீர்","நீர்","pronoun","you (classical, respectful)"),
    ("அவர்","அவர்","pronoun","he/she/they (honorific)"),
    ("இவர்","இவர்","pronoun","this person"),
    ("எவர்","எவர்","pronoun","who? which person?"),
    ("தான்","தான்","pronoun","oneself, self, emphatic"),
    # Adjectives
    ("நல்ல","நல்ல","adjective","good"),
    ("தீய","தீய","adjective","bad, evil"),
    ("பெரிய","பெரிய","adjective","big, great"),
    ("சிறிய","சிறிய","adjective","small, little"),
    ("நேர்மையான","நேர்மையான","adjective","honest"),
    ("உயர்ந்த","உயர்ந்த","adjective","elevated, great"),
    ("தாழ்ந்த","தாழ்ந்த","adjective","low, humble"),
    ("புதிய","புதிய","adjective","new"),
    ("பழைய","பழைய","adjective","old, ancient"),
    ("அழகிய","அழகிய","adjective","beautiful (classical)"),
    ("அழகான","அழகான","adjective","beautiful"),
    ("இனிய","இனிய","adjective","sweet, pleasant"),
    ("கடின","கடின","adjective","hard, difficult"),
    ("மென்மையான","மென்மையான","adjective","soft, gentle"),
    # Ancient poem vocabulary
    ("பாடல்","பாடல்","noun","song, poem"),
    ("கவிதை","கவிதை","noun","poetry"),
    ("பாட்டு","பாட்டு","noun","song"),
    ("சங்கம்","சங்கம்","noun","academy, assembly"),
    ("தமிழ்","தமிழ்","noun","Tamil language"),
    ("மொழி","மொழி","noun","language"),
    ("செய்யுள்","செய்யுள்","noun","verse, poetry"),
    ("உரை","உரை","noun","prose, commentary"),
    ("குறள்","குறள்","noun","short verse (couplet)"),
    ("திருக்குறள்","திருக்குறள்","noun","Thirukkural (sacred couplets)"),
    ("திருவள்ளுவர்","திருவள்ளுவர்","noun","Thiruvalluvar (poet)"),
    # More common verbs (roots)
    ("இரு","இரு","verb","to be, exist, stay"),
    ("ஆகு","ஆகு","verb","to become"),
    ("போ","போ","verb","to go"),
    ("வரு","வரு","verb","to come"),
    ("செல்","செல்","verb","to go, proceed"),
    ("ஓடு","ஓடு","verb","to run"),
    ("நில்","நில்","verb","to stand, stop"),
    ("உட்கார்","உட்கார்","verb","to sit"),
    ("படு","படு","verb","to lie down, suffer"),
    ("எழு","எழு","verb","to rise, wake up"),
    ("தூங்கு","தூங்கு","verb","to sleep"),
    ("சாப்பிடு","சாப்பிடு","verb","to eat"),
    ("குடி","குடி","verb","to drink"),
    ("பேசு","பேசு","verb","to speak"),
    ("கேட்கு","கேட்கு","verb","to ask, listen"),
    ("பார்","பார்","verb","to see, look"),
    ("எழுது","எழுது","verb","to write"),
    ("படி","படி","verb","to read, study"),
    ("தா","தா","verb","to give (classical)"),
    ("கொடு","கொடு","verb","to give"),
    ("வாங்கு","வாங்கு","verb","to buy, receive"),
    ("எடு","எடு","verb","to take"),
    ("வை","வை","verb","to keep, place"),
    ("அனுப்பு","அனுப்பு","verb","to send"),
    ("திரும்பு","திரும்பு","verb","to return"),
    ("மாற்று","மாற்று","verb","to change"),
    ("தொடங்கு","தொடங்கு","verb","to begin"),
    ("முடி","முடி","verb","to finish, complete"),
    ("நினை","நினை","verb","to think, remember"),
    ("மற","மற","verb","to forget"),
    ("அறி","அறி","verb","to know"),
    ("புரி","புரி","verb","to understand"),
    ("நட","நட","verb","to walk"),
    ("ஆடு","ஆடு","verb","to dance, play"),
    ("பாடு","பாடு","verb","to sing"),
    ("விளையாடு","விளையாடு","verb","to play"),
    ("சிரி","சிரி","verb","to laugh"),
    ("அழு","அழு","verb","to cry"),
    ("கட்டு","கட்டு","verb","to build, tie"),
    ("உடை","உடை","verb","to break"),
    ("திற","திற","verb","to open"),
    ("மூடு","மூடு","verb","to close"),
]


async def main():
    settings = get_settings()
    engine = create_async_engine(settings.database_url, echo=False)
    factory = async_sessionmaker(engine, expire_on_commit=False)

    async with factory() as session:
        existing = await session.scalar(
            select(func.count()).select_from(DictionaryEntry)
            .where(DictionaryEntry.source_repository == "thirukural")
        )
        if existing and existing > 10:
            logger.info(f"Thirukural data already seeded ({existing} entries). Skipping.")
            await engine.dispose()
            return

        entries = [
            DictionaryEntry(
                lemma=lemma, word=word,
                part_of_speech=pos, meaning=meaning,
                source_repository="thirukural", confidence=1.0,
            )
            for lemma, word, pos, meaning in THIRUKURAL_DICT
        ]
        session.add_all(entries)
        await session.commit()
        logger.info(f"Seeded {len(entries)} Thirukural/classical Tamil dictionary entries.")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
