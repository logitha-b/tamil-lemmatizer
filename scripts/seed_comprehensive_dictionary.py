#!/usr/bin/env python3
"""Comprehensive Tamil dictionary — verbs, nouns, adjectives, Thirukural vocab."""
import asyncio, sys, logging
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import select, func, delete
from app.core.config import get_settings
from app.models.dictionary import DictionaryEntry

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

DICT = [
# ── VERB ROOTS (infinitive/root form) ─────────────────────────────────
("படி","படி","verb","to study/read"),("எழுது","எழுது","verb","to write"),
("பேசு","பேசு","verb","to speak"),("கேள்","கேள்","verb","to hear/ask"),
("பார்","பார்","verb","to see/look"),("வா","வா","verb","to come"),
("போ","போ","verb","to go"),("செல்","செல்","verb","to go/proceed"),
("வரு","வரு","verb","to come"),("நட","நட","verb","to walk"),
("ஓடு","ஓடு","verb","to run"),("நில்","நில்","verb","to stand/stop"),
("உட்கார்","உட்கார்","verb","to sit"),("படு","படு","verb","to lie down"),
("எழு","எழு","verb","to rise/wake"),("தூங்கு","தூங்கு","verb","to sleep"),
("சாப்பிடு","சாப்பிடு","verb","to eat"),("குடி","குடி","verb","to drink"),
("சமை","சமை","verb","to cook"),("வாங்கு","வாங்கு","verb","to buy"),
("விற்று","விற்று","verb","to sell"),("கொடு","கொடு","verb","to give"),
("எடு","எடு","verb","to take"),("வை","வை","verb","to place/keep"),
("திற","திற","verb","to open"),("மூடு","மூடு","verb","to close"),
("அழு","அழு","verb","to cry"),("சிரி","சிரி","verb","to laugh"),
("விளையாடு","விளையாடு","verb","to play"),("பாடு","பாடு","verb","to sing"),
("ஆடு","ஆடு","verb","to dance"),("வரை","வரை","verb","to draw"),
("அனுப்பு","அனுப்பு","verb","to send"),("பெறு","பெறு","verb","to receive"),
("அறி","அறி","verb","to know"),("புரி","புரி","verb","to understand"),
("நினை","நினை","verb","to think/remember"),("மறு","மறு","verb","to deny/forget"),
("கற்று","கற்று","verb","to learn"),("கற்பி","கற்பி","verb","to teach"),
("வெல்","வெல்","verb","to win"),("தோல்","தோல்","verb","to lose"),
("தொடங்கு","தொடங்கு","verb","to start"),("முடி","முடி","verb","to finish"),
("சொல்","சொல்","verb","to say/tell"),("காட்டு","காட்டு","verb","to show"),
("மாற்று","மாற்று","verb","to change"),("திரும்பு","திரும்பு","verb","to return"),
("கட்டு","கட்டு","verb","to build/tie"),("உடை","உடை","verb","to break"),
("விடு","விடு","verb","to leave/release"),("செய்","செய்","verb","to do"),
("இரு","இரு","verb","to be/stay"),("ஆகு","ஆகு","verb","to become"),
("தா","தா","verb","to give (classical)"),("காண்","காண்","verb","to see"),
("கூறு","கூறு","verb","to say/tell"),("வாழ்","வாழ்","verb","to live"),
("ஒழுகு","ஒழுகு","verb","to flow/conduct"),("அஞ்சு","அஞ்சு","verb","to fear"),
("தெரி","தெரி","verb","to know/understand"),("விரும்பு","விரும்பு","verb","to desire"),
("தினை","தினை","verb","to eat (classical)"),("உண்","உண்","verb","to eat"),
("வரை","வரை","verb","to draw/limit"),("நட","நட","verb","to walk"),
("கடந்து","கடந்து","verb","having crossed"),("ஏறு","ஏறு","verb","to climb"),
("இறங்கு","இறங்கு","verb","to descend"),("நீந்து","நீந்து","verb","to swim"),
("பற","பற","verb","to fly"),("வீழ்","வீழ்","verb","to fall"),
("எரி","எரி","verb","to burn"),("குளி","குளி","verb","to bathe"),
("துவை","துவை","verb","to wash clothes"),("சுத்தப்படுத்து","சுத்தப்படுத்து","verb","to clean"),
("உதவு","உதவு","verb","to help"),("பகிர்","பகிர்","verb","to share"),
("ஒப்புக்கொள்","ஒப்புக்கொள்","verb","to agree"),("மறுக்கு","மறுக்கு","verb","to refuse"),
]

DICT += [
# ── NOUNS — People & Family ────────────────────────────────────────────
("அம்மா","அம்மா","noun","mother"),("அப்பா","அப்பா","noun","father"),
("அண்ணன்","அண்ணன்","noun","elder brother"),("அக்கா","அக்கா","noun","elder sister"),
("தம்பி","தம்பி","noun","younger brother"),("தங்கை","தங்கை","noun","younger sister"),
("மகன்","மகன்","noun","son"),("மகள்","மகள்","noun","daughter"),
("பையன்","பையன்","noun","boy"),("பெண்","பெண்","noun","girl/woman"),
("மனிதன்","மனிதன்","noun","man"),("குழந்தை","குழந்தை","noun","child"),
("மாணவன்","மாணவன்","noun","student (m)"),("மாணவி","மாணவி","noun","student (f)"),
("மாணவர்","மாணவர்","noun","student (hon)"),("ஆசிரியர்","ஆசிரியர்","noun","teacher"),
("ஆசிரியன்","ஆசிரியன்","noun","teacher (m)"),("ஆசிரியை","ஆசிரியை","noun","teacher (f)"),
("மனைவி","மனைவி","noun","wife"),("கணவன்","கணவன்","noun","husband"),
("தாய்","தாய்","noun","mother"),("தந்தை","தந்தை","noun","father"),
("தாத்தா","தாத்தா","noun","grandfather"),("பாட்டி","பாட்டி","noun","grandmother"),
("நண்பன்","நண்பன்","noun","friend (m)"),("நண்பி","நண்பி","noun","friend (f)"),
("நண்பர்","நண்பர்","noun","friend (hon)"),("அண்டை","அண்டை","noun","neighbor"),
("டாக்டர்","டாக்டர்","noun","doctor"),("வழக்கறிஞர்","வழக்கறிஞர்","noun","lawyer"),
("விவசாயி","விவசாயி","noun","farmer"),("தொழிலாளி","தொழிலாளி","noun","worker"),
("அரசியல்வாதி","அரசியல்வாதி","noun","politician"),("கவிஞர்","கவிஞர்","noun","poet"),
("எழுத்தாளர்","எழுத்தாளர்","noun","writer"),("ஓவியர்","ஓவியர்","noun","painter/artist"),
# ── NOUNS — Places & Buildings ─────────────────────────────────────────
("வீடு","வீடு","noun","house"),("கடை","கடை","noun","shop"),
("பள்ளி","பள்ளி","noun","school"),("கோயில்","கோயில்","noun","temple"),
("ஊர்","ஊர்","noun","village/town"),("நகரம்","நகரம்","noun","city"),
("சாலை","சாலை","noun","road"),("வயல்","வயல்","noun","field"),
("பூங்கா","பூங்கா","noun","garden/park"),("காடு","காடு","noun","forest"),
("மருத்துவமனை","மருத்துவமனை","noun","hospital"),("நூலகம்","நூலகம்","noun","library"),
("தபால் நிலையம்","தபால் நிலையம்","noun","post office"),
("ரயில் நிலையம்","ரயில் நிலையம்","noun","railway station"),
("விமான நிலையம்","விமான நிலையம்","noun","airport"),
("சந்தை","சந்தை","noun","market"),("உணவகம்","உணவகம்","noun","restaurant"),
("அலுவலகம்","அலுவலகம்","noun","office"),("தொழிற்சாலை","தொழிற்சாலை","noun","factory"),
# ── NOUNS — Objects ────────────────────────────────────────────────────
("புத்தகம்","புத்தகம்","noun","book"),("மேசை","மேசை","noun","table"),
("நாற்காலி","நாற்காலி","noun","chair"),("கதவு","கதவு","noun","door"),
("சன்னல்","சன்னல்","noun","window"),("படம்","படம்","noun","picture/film"),
("கணினி","கணினி","noun","computer"),("தொலைபேசி","தொலைபேசி","noun","telephone"),
("கைபேசி","கைபேசி","noun","mobile phone"),("தொலைக்காட்சி","தொலைக்காட்சி","noun","television"),
("வண்டி","வண்டி","noun","vehicle/cart"),("இரயில்","இரயில்","noun","train"),
("விமானம்","விமானம்","noun","airplane"),("கப்பல்","கப்பல்","noun","ship"),
("மோட்டார்சைக்கிள்","மோட்டார்சைக்கிள்","noun","motorcycle"),
("சைக்கிள்","சைக்கிள்","noun","bicycle"),("காது","காது","noun","ear"),
("கண்","கண்","noun","eye"),("வாய்","வாய்","noun","mouth"),
("மூக்கு","மூக்கு","noun","nose"),("கை","கை","noun","hand"),
("கால்","கால்","noun","leg/foot"),("தலை","தலை","noun","head"),
("முகம்","முகம்","noun","face"),("மனம்","மனம்","noun","mind/heart"),
]

DICT += [
# ── NOUNS — Nature ─────────────────────────────────────────────────────
("மரம்","மரம்","noun","tree"),("பூ","பூ","noun","flower"),
("பழம்","பழம்","noun","fruit"),("இலை","இலை","noun","leaf"),
("வேர்","வேர்","noun","root"),("கிளை","கிளை","noun","branch"),
("நீர்","நீர்","noun","water"),("நெருப்பு","நெருப்பு","noun","fire"),
("மண்","மண்","noun","earth/soil"),("காற்று","காற்று","noun","wind/air"),
("வானம்","வானம்","noun","sky"),("கடல்","கடல்","noun","sea"),
("மலை","மலை","noun","mountain"),("நதி","நதி","noun","river"),
("சூரியன்","சூரியன்","noun","sun"),("நிலா","நிலா","noun","moon"),
("நட்சத்திரம்","நட்சத்திரம்","noun","star"),("மழை","மழை","noun","rain"),
("பனி","பனி","noun","snow/dew"),("இரவு","இரவு","noun","night"),
("பகல்","பகல்","noun","day"),("காலை","காலை","noun","morning"),
("மாலை","மாலை","noun","evening"),("நடுரவு","நடுரவு","noun","midnight"),
("பருவம்","பருவம்","noun","season"),("வெயில்","வெயில்","noun","sunlight/heat"),
("குளிர்","குளிர்","noun","cold"),("புயல்","புயல்","noun","storm"),
("வெள்ளம்","வெள்ளம்","noun","flood"),("நிலம்","நிலம்","noun","land/earth"),
# ── NOUNS — Animals ────────────────────────────────────────────────────
("நாய்","நாய்","noun","dog"),("பூனை","பூனை","noun","cat"),
("பசு","பசு","noun","cow"),("குதிரை","குதிரை","noun","horse"),
("யானை","யானை","noun","elephant"),("சிங்கம்","சிங்கம்","noun","lion"),
("புலி","புலி","noun","tiger"),("குரங்கு","குரங்கு","noun","monkey"),
("பறவை","பறவை","noun","bird"),("மீன்","மீன்","noun","fish"),
("தவளை","தவளை","noun","frog"),("பாம்பு","பாம்பு","noun","snake"),
("கோழி","கோழி","noun","hen"),("ஆடு","ஆடு","noun","goat"),
("செம்மறியாடு","செம்மறியாடு","noun","sheep"),("கழுதை","கழுதை","noun","donkey"),
("நரி","நரி","noun","fox"),("ஓநாய்","ஓநாய்","noun","wolf"),
("கரடி","கரடி","noun","bear"),("முயல்","முயல்","noun","rabbit"),
# ── NOUNS — Food ───────────────────────────────────────────────────────
("சோறு","சோறு","noun","cooked rice"),("இட்லி","இட்லி","noun","idli"),
("தோசை","தோசை","noun","dosa"),("சாம்பார்","சாம்பார்","noun","sambar"),
("ரசம்","ரசம்","noun","rasam"),("பருப்பு","பருப்பு","noun","lentils"),
("காய்கறி","காய்கறி","noun","vegetable"),("பழம்","பழம்","noun","fruit"),
("பால்","பால்","noun","milk"),("தண்ணீர்","தண்ணீர்","noun","water (colloquial)"),
("தேநீர்","தேநீர்","noun","tea"),("காபி","காபி","noun","coffee"),
("உப்பு","உப்பு","noun","salt"),("மிளகு","மிளகு","noun","pepper"),
("மஞ்சள்","மஞ்சள்","noun","turmeric/yellow"),("கறி","கறி","noun","curry/meat"),
# ── NOUNS — Classical/Thirukural ──────────────────────────────────────
("அகரம்","அகரம்","noun","letter A, beginning"),("அகர","அகர","noun","beginning (classical)"),
("முதல்","முதல்","noun","first, beginning"),("முதல","முதல","noun","that which is first"),
("எழுத்து","எழுத்து","noun","letter, writing"),("ஆதி","ஆதி","noun","the beginning"),
("பகவன்","பகவன்","noun","God, the Divine"),("பகவான்","பகவான்","noun","God, Lord"),
("உலகு","உலகு","noun","the world"),("உலகம்","உலகம்","noun","world"),
("அறம்","அறம்","noun","virtue, righteousness, dharma"),
("பொருள்","பொருள்","noun","wealth, meaning, thing"),
("இன்பம்","இன்பம்","noun","pleasure, joy, happiness"),
("துன்பம்","துன்பம்","noun","sorrow, suffering"),
("ஒழுக்கம்","ஒழுக்கம்","noun","discipline, moral conduct"),
("அன்பு","அன்பு","noun","love, affection"),
("நட்பு","நட்பு","noun","friendship"),
("கடன்","கடன்","noun","duty, debt"),
("மெய்","மெய்","noun","body, truth"),
("பொய்","பொய்","noun","lie, falsehood"),
("நீதி","நீதி","noun","justice"),("அரசு","அரசு","noun","government, king"),
("அரசன்","அரசன்","noun","king"),("படை","படை","noun","army"),
("ஊழ்","ஊழ்","noun","fate, destiny"),
("கல்வி","கல்வி","noun","education, learning"),
("அறிவு","அறிவு","noun","intelligence, wisdom"),
("ஞானம்","ஞானம்","noun","spiritual wisdom"),
("கேள்வி","கேள்வி","noun","question, what is heard"),
("நூல்","நூல்","noun","book, scripture"),
("குறள்","குறள்","noun","short verse, couplet"),
("திருக்குறள்","திருக்குறள்","noun","Thirukkural"),
("சங்கம்","சங்கம்","noun","academy, assembly"),
("தமிழ்","தமிழ்","noun","Tamil language"),
("மொழி","மொழி","noun","language"),
("செய்யுள்","செய்யுள்","noun","verse, poetry"),
("பாடல்","பாடல்","noun","song, poem"),("கவிதை","கவிதை","noun","poetry"),
("இல்லம்","இல்லம்","noun","home, household"),
("இல்லறம்","இல்லறம்","noun","domestic life"),
("மக்கள்","மக்கள்","noun","people, children"),
("பெரியோர்","பெரியோர்","noun","great people, elders"),
("சான்றோர்","சான்றோர்","noun","virtuous people"),
]

DICT += [
# ── ADJECTIVES ─────────────────────────────────────────────────────────
("நல்ல","நல்ல","adjective","good"),("கெட்ட","கெட்ட","adjective","bad"),
("பெரிய","பெரிய","adjective","big/great"),("சிறிய","சிறிய","adjective","small"),
("அழகான","அழகான","adjective","beautiful"),("அழகிய","அழகிய","adjective","beautiful (classical)"),
("உயரமான","உயரமான","adjective","tall"),("குட்டையான","குட்டையான","adjective","short"),
("கனமான","கனமான","adjective","heavy"),("இலகுவான","இலகுவான","adjective","light"),
("வேகமான","வேகமான","adjective","fast"),("மெதுவான","மெதுவான","adjective","slow"),
("சூடான","சூடான","adjective","hot"),("குளிரான","குளிரான","adjective","cold"),
("புதிய","புதிய","adjective","new"),("பழைய","பழைய","adjective","old"),
("நேர்மையான","நேர்மையான","adjective","honest"),
("உயர்ந்த","உயர்ந்த","adjective","elevated/great"),
("தாழ்ந்த","தாழ்ந்த","adjective","low/humble"),
("இனிய","இனிய","adjective","sweet/pleasant"),
("கடின","கடின","adjective","hard/difficult"),
("மென்மையான","மென்மையான","adjective","soft/gentle"),
("தீய","தீய","adjective","bad/evil"),
("நல்லது","நல்லது","adjective","good thing"),
("தீயது","தீயது","adjective","bad thing"),
# ── COLORS ─────────────────────────────────────────────────────────────
("சிவப்பு","சிவப்பு","noun","red"),("நீலம்","நீலம்","noun","blue"),
("பச்சை","பச்சை","noun","green"),("மஞ்சள்","மஞ்சள்","noun","yellow"),
("கருப்பு","கருப்பு","noun","black"),("வெள்ளை","வெள்ளை","noun","white"),
("ஆரஞ்சு","ஆரஞ்சு","noun","orange"),("வெள்ளி","வெள்ளி","noun","silver"),
("தங்கம்","தங்கம்","noun","gold"),("சாம்பல்","சாம்பல்","noun","grey"),
("இளஞ்சிவப்பு","இளஞ்சிவப்பு","noun","pink"),("ஊதா","ஊதா","noun","purple"),
# ── NUMBERS ────────────────────────────────────────────────────────────
("ஒன்று","ஒன்று","number","one"),("இரண்டு","இரண்டு","number","two"),
("மூன்று","மூன்று","number","three"),("நான்கு","நான்கு","number","four"),
("ஐந்து","ஐந்து","number","five"),("ஆறு","ஆறு","number","six"),
("ஏழு","ஏழு","number","seven"),("எட்டு","எட்டு","number","eight"),
("ஒன்பது","ஒன்பது","number","nine"),("பத்து","பத்து","number","ten"),
("நூறு","நூறு","number","hundred"),("ஆயிரம்","ஆயிரம்","number","thousand"),
# ── PRONOUNS ───────────────────────────────────────────────────────────
("நான்","நான்","pronoun","I"),("நீ","நீ","pronoun","you (informal)"),
("அவன்","அவன்","pronoun","he"),("அவள்","அவள்","pronoun","she"),
("அது","அது","pronoun","it"),("நாம்","நாம்","pronoun","we (inclusive)"),
("நாங்கள்","நாங்கள்","pronoun","we (exclusive)"),
("நீங்கள்","நீங்கள்","pronoun","you (plural/formal)"),
("அவர்கள்","அவர்கள்","pronoun","they"),
("இது","இது","pronoun","this"),("அந்த","அந்த","adjective","that"),
("இந்த","இந்த","adjective","this"),("என்","என்","pronoun","my"),
("உன்","உன்","pronoun","your"),("யான்","யான்","pronoun","I (classical)"),
("யாம்","யாம்","pronoun","we (classical)"),("தான்","தான்","pronoun","oneself"),
("அவர்","அவர்","pronoun","he/she (honorific)"),
("இவர்","இவர்","pronoun","this person"),
# ── ADVERBS & PARTICLES ────────────────────────────────────────────────
("இல்லை","இல்லை","adverb","no/not"),("ஆம்","ஆம்","adverb","yes"),
("மிகவும்","மிகவும்","adverb","very"),("மட்டும்","மட்டும்","adverb","only"),
("இப்போது","இப்போது","adverb","now"),("நேற்று","நேற்று","adverb","yesterday"),
("நாளை","நாளை","adverb","tomorrow"),("இன்று","இன்று","adverb","today"),
("எப்போது","எப்போது","adverb","when"),("எங்கே","எங்கே","adverb","where"),
("ஏன்","ஏன்","adverb","why"),("எப்படி","எப்படி","adverb","how"),
("என்ன","என்ன","pronoun","what"),("யார்","யார்","pronoun","who"),
("எவ்வளவு","எவ்வளவு","adverb","how much"),("மிக","மிக","adverb","very much"),
("கூட","கூட","adverb","also/even"),("உடன்","உடன்","adverb","immediately/with"),
("மேலும்","மேலும்","adverb","furthermore"),("ஏற்கனவே","ஏற்கனவே","adverb","already"),
("இன்னும்","இன்னும்","adverb","still/more"),("திடீரென","திடீரென","adverb","suddenly"),
("மெல்ல","மெல்ல","adverb","slowly/gently"),("விரைவாக","விரைவாக","adverb","quickly"),
("அங்கே","அங்கே","adverb","there"),("இங்கே","இங்கே","adverb","here"),
# ── CONJUNCTIONS ───────────────────────────────────────────────────────
("ஆனால்","ஆனால்","conjunction","but/however"),
("ஆகவே","ஆகவே","conjunction","therefore"),
("ஏனென்றால்","ஏனென்றால்","conjunction","because"),
("மற்றும்","மற்றும்","conjunction","and/also"),
("அல்லது","அல்லது","conjunction","or"),
("ஆனாலும்","ஆனாலும்","conjunction","even though"),
("எனவே","எனவே","conjunction","therefore"),
]


async def main():
    settings = get_settings()
    engine = create_async_engine(settings.database_url, echo=False)
    factory = async_sessionmaker(engine, expire_on_commit=False)

    async with factory() as session:
        # Remove old builtin entries and replace with comprehensive ones
        await session.execute(
            delete(DictionaryEntry).where(DictionaryEntry.source_repository == "builtin")
        )
        await session.flush()

        existing_lemmas_result = await session.execute(
            select(DictionaryEntry.lemma)
        )
        existing = set(r[0] for r in existing_lemmas_result.all())

        new_entries = []
        for lemma, word, pos, meaning in DICT:
            if lemma not in existing:
                new_entries.append(DictionaryEntry(
                    lemma=lemma, word=word,
                    part_of_speech=pos, meaning=meaning,
                    source_repository="comprehensive", confidence=1.0,
                ))
                existing.add(lemma)

        session.add_all(new_entries)
        await session.commit()
        total = await session.scalar(select(func.count()).select_from(DictionaryEntry))
        logger.info(f"Added {len(new_entries)} new entries. Total dictionary: {total}")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
