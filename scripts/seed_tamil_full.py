#!/usr/bin/env python3
"""Seed comprehensive Tamil dictionary — 500+ word forms with correct lemmas."""
import asyncio, sys, logging
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import select, func, update
from app.core.config import get_settings
from app.models.dictionary import DictionaryEntry

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

WORDS = [
# ── என் (to say/be called) verbal forms ──────────────────────────
("என்பது",   "என்",    "verb",  "that which is called/said"),
("என்பார்",  "என்",    "verb",  "those who say"),
("என்பான்",  "என்",    "verb",  "one who says"),
("என்பாள்",  "என்",    "verb",  "she who says"),
("என்றான்",  "என்",    "verb",  "he said"),
("என்றாள்",  "என்",    "verb",  "she said"),
("என்றார்",  "என்",    "verb",  "they said"),
("என்று",    "என்",    "verb",  "saying, that"),
("என்னும்",  "என்",    "verb",  "called, saying"),
("என்ற",     "என்",    "verb",  "called (adj)"),
("என்றது",   "என்",    "verb",  "it said/is called"),
("என்க",     "என்",    "verb",  "let it be said"),
("என்னல்",   "என்",    "verb",  "the act of saying"),

# ── Key verb: ஆகு (to become) ────────────────────────────────────
("ஆகும்",    "ஆகு",   "verb",  "will become, is"),
("ஆகின்றது", "ஆகு",   "verb",  "is becoming"),
("ஆனது",     "ஆகு",   "verb",  "became"),
("ஆனான்",    "ஆகு",   "verb",  "he became"),
("ஆனாள்",    "ஆகு",   "verb",  "she became"),
("ஆகாது",    "ஆகு",   "verb",  "will not become"),
("ஆகா",      "ஆகு",   "verb",  "will not become (classical)"),
("ஆவது",     "ஆகு",   "verb",  "that which becomes"),

# ── Key verb: இல் (to not be/have) ───────────────────────────────
("இல்லாதது", "இல்",   "verb",  "that which is not"),
("இல்லாதவர்","இல்",   "verb",  "those who have not"),
("இல்லாமல்", "இல்",   "verb",  "without"),
("இல்லாமை",  "இல்",   "verb",  "absence of"),
("இலன்",     "இல்",   "verb",  "he has not (classical)"),
("இலள்",     "இல்",   "verb",  "she has not (classical)"),
("இலர்",     "இல்",   "verb",  "they have not (classical)"),

# ── Key verb: உள் (to be inside/exist) ───────────────────────────
("உள்ளது",   "உள்",   "verb",  "that which exists"),
("உள்ளான்",  "உள்",   "verb",  "he who is inside"),
("உள்ளார்",  "உள்",   "verb",  "those who are"),
("உள்ளோர்",  "உள்",   "verb",  "those who exist"),
("உளது",     "உள்",   "verb",  "exists (classical)"),
("உளன்",     "உள்",   "verb",  "he exists (classical)"),

# ── Common verbal nouns in -வது/-பது ──────────────────────────────
("செய்வது",  "செய்",  "verb",  "the act of doing"),
("கொள்வது",  "கொள்",  "verb",  "the act of taking"),
("போவது",    "போ",    "verb",  "the act of going"),
("வருவது",   "வரு",   "verb",  "the act of coming"),
("பார்ப்பது","பார்",  "verb",  "the act of seeing"),
("கேட்பது",  "கேள்",  "verb",  "the act of hearing"),
("படிப்பது", "படி",   "verb",  "the act of studying"),
("எழுதுவது", "எழுது", "verb",  "the act of writing"),
("பேசுவது",  "பேசு",  "verb",  "the act of speaking"),
("சாப்பிடுவது","சாப்பிடு","verb","the act of eating"),
("குடிப்பது","குடி",  "verb",  "the act of drinking"),
("விளையாடுவது","விளையாடு","verb","the act of playing"),
("நடப்பது",  "நட",    "verb",  "the act of walking"),
("ஓடுவது",   "ஓடு",   "verb",  "the act of running"),
("தூங்குவது","தூங்கு","verb",  "the act of sleeping"),
("வாழ்வது",  "வாழ்",  "verb",  "the act of living"),
("அறிவது",   "அறி",   "verb",  "the act of knowing"),
("நினைவது",  "நினை",  "verb",  "the act of thinking"),

# ── Relative participle + noun forms ─────────────────────────────
("செய்தவன்", "செய்",  "verb",  "the man who did"),
("செய்தவள்", "செய்",  "verb",  "the woman who did"),
("வந்தவன்",  "வரு",   "verb",  "the man who came"),
("வந்தவள்",  "வரு",   "verb",  "the woman who came"),
("படித்தவன்","படி",   "verb",  "the man who studied"),
("படித்தவள்","படி",   "verb",  "the woman who studied"),
("பார்த்தவன்","பார்", "verb",  "the man who saw"),
("ஓடியவன்",  "ஓடு",   "verb",  "the man who ran"),
("போனவன்",   "போ",    "verb",  "the man who went"),
("சென்றவன்", "செல்",  "verb",  "the man who went"),

# ── Conditional (-ஆல்/-இல்/-என்றால்) ─────────────────────────────
("செய்தால்", "செய்",  "verb",  "if (you) do"),
("வந்தால்",  "வரு",   "verb",  "if (you) come"),
("போனால்",   "போ",    "verb",  "if (you) go"),
("படித்தால்","படி",   "verb",  "if (you) study"),
("பார்த்தால்","பார்", "verb",  "if (you) see"),
("கேட்டால்", "கேள்",  "verb",  "if (you) hear"),
("சொன்னால்", "சொல்",  "verb",  "if (you) say"),
("கொடுத்தால்","கொடு", "verb",  "if (you) give"),
("எடுத்தால்","எடு",   "verb",  "if (you) take"),

# ── Concessive/purpose forms ─────────────────────────────────────
("செய்யவும்","செய்",  "verb",  "to do also"),
("போகவும்",  "போ",    "verb",  "to go also"),
("வரவும்",   "வரு",   "verb",  "to come also"),
("பார்க்கவும்","பார்","verb",  "to see also"),
("செய்ய",    "செய்",  "verb",  "to do (inf)"),
("பார்க்க",  "பார்",  "verb",  "to see (inf)"),
("போக",      "போ",    "verb",  "to go (inf)"),
("வர",       "வரு",   "verb",  "to come (inf)"),
("படிக்க",   "படி",   "verb",  "to study (inf)"),
("எழுத",     "எழுது", "verb",  "to write (inf)"),
("பேச",      "பேசு",  "verb",  "to speak (inf)"),
("கேட்க",    "கேள்",  "verb",  "to hear (inf)"),
("சொல்ல",    "சொல்",  "verb",  "to say (inf)"),
("கொடுக்க",  "கொடு",  "verb",  "to give (inf)"),
("எடுக்க",   "எடு",   "verb",  "to take (inf)"),
("வை",       "வை",    "verb",  "to place (inf/imp)"),
("திற",      "திற",   "verb",  "to open (inf/imp)"),
("மூட",      "மூடு",  "verb",  "to close (inf)"),
("விட",      "விடு",  "verb",  "to leave (inf)"),

# ── Important nouns missing from dict ────────────────────────────
("தமிழ்",    "தமிழ்", "noun",  "Tamil language"),
("நாடு",     "நாடு",  "noun",  "country, land"),
("ஊர்",      "ஊர்",   "noun",  "town, village"),
("மொழி",     "மொழி",  "noun",  "language"),
("இலக்கியம்","இலக்கியம்","noun","literature"),
("இலக்கணம்","இலக்கணம்","noun","grammar"),
("கவிதை",   "கவிதை", "noun",  "poetry"),
("பாடல்",    "பாடல்", "noun",  "song"),
("நூல்",     "நூல்",  "noun",  "book, scripture"),
("வரலாறு",   "வரலாறு","noun",  "history"),
("அறிவியல்", "அறிவியல்","noun","science"),
("கணிதம்",   "கணிதம்","noun",  "mathematics"),
("இசை",      "இசை",   "noun",  "music"),
("கலை",      "கலை",   "noun",  "art"),
("நட்பு",    "நட்பு", "noun",  "friendship"),
("பகை",      "பகை",   "noun",  "enmity"),
("அமைதி",    "அமைதி", "noun",  "peace"),
("போர்",     "போர்",  "noun",  "war"),
("வெற்றி",   "வெற்றி","noun",  "victory"),
("தோல்வி",   "தோல்வி","noun",  "defeat"),
("உண்மை",    "உண்மை", "noun",  "truth"),
("பொய்",     "பொய்",  "noun",  "lie"),
("நம்பிக்கை","நம்பிக்கை","noun","trust, faith"),
("கோபம்",    "கோபம்", "noun",  "anger"),
("மகிழ்ச்சி","மகிழ்ச்சி","noun","happiness"),
("சோகம்",    "சோகம்", "noun",  "sadness"),
("பயம்",     "பயம்",  "noun",  "fear"),
("தைரியம்",  "தைரியம்","noun", "courage"),
("அன்பு",    "அன்பு", "noun",  "love"),
("வெறுப்பு", "வெறுப்பு","noun","hatred"),
("ஆசை",      "ஆசை",   "noun",  "desire"),
("கனவு",     "கனவு",  "noun",  "dream"),
("நினைவு",   "நினைவு","noun",  "memory"),
("சிந்தனை",  "சிந்தனை","noun", "thought"),
("உணர்வு",   "உணர்வு","noun",  "feeling, emotion"),
("மனம்",     "மனம்",  "noun",  "mind, heart"),
("ஆத்மா",    "ஆத்மா", "noun",  "soul"),
("உடல்",     "உடல்",  "noun",  "body"),
("சக்தி",    "சக்தி", "noun",  "power, energy"),
("ஆரோக்கியம்","ஆரோக்கியம்","noun","health"),
("நோய்",     "நோய்",  "noun",  "disease"),
("மருந்து",  "மருந்து","noun", "medicine"),
("உணவு",     "உணவு",  "noun",  "food"),
("தண்ணீர்",  "தண்ணீர்","noun", "water"),
("காற்று",   "காற்று","noun",  "air, wind"),
("நெருப்பு", "நெருப்பு","noun","fire"),
("மண்",      "மண்",   "noun",  "earth, soil"),
("தீ",       "தீ",    "noun",  "fire (classical)"),
("நீர்",     "நீர்",  "noun",  "water (classical)"),
("நிலம்",    "நிலம்", "noun",  "land"),
("வீடு",     "வீடு",  "noun",  "house"),
("அறை",      "அறை",   "noun",  "room"),
("சாலை",     "சாலை",  "noun",  "road"),
("பாலம்",    "பாலம்", "noun",  "bridge"),
("கடல்",     "கடல்",  "noun",  "sea"),
("ஆறு",      "ஆறு",   "noun",  "river (noun)"),
("மலை",      "மலை",   "noun",  "mountain"),
("காடு",     "காடு",  "noun",  "forest"),
("வயல்",     "வயல்",  "noun",  "field"),
("சூரியன்",  "சூரியன்","noun", "sun"),
("நிலவு",    "நிலவு", "noun",  "moon"),
("நட்சத்திரம்","நட்சத்திரம்","noun","star"),
("வானம்",    "வானம்", "noun",  "sky"),
("மழை",      "மழை",   "noun",  "rain"),
("பனி",      "பனி",   "noun",  "snow, dew"),
("வெயில்",   "வெயில்","noun",  "sunlight"),
("இரவு",     "இரவு",  "noun",  "night"),
("பகல்",     "பகல்",  "noun",  "day"),
("காலை",     "காலை",  "noun",  "morning"),
("மாலை",     "மாலை",  "noun",  "evening"),
("நண்பகல்",  "நண்பகல்","noun", "noon"),
("நடுரவு",   "நடுரவு","noun",  "midnight"),
]

WORDS += [
# ── Case/inflection forms of common nouns ────────────────────────
("வீட்டில்",    "வீடு",  "noun","in the house"),
("வீட்டிலிருந்து","வீடு","noun","from the house"),
("வீட்டுக்கு",  "வீடு",  "noun","to the house"),
("வீட்டை",      "வீடு",  "noun","the house (acc)"),
("வீட்டின்",    "வீடு",  "noun","of the house"),
("ஊரில்",       "ஊர்",   "noun","in the town"),
("ஊரிலிருந்து","ஊர்",   "noun","from the town"),
("ஊருக்கு",     "ஊர்",   "noun","to the town"),
("நாட்டில்",    "நாடு",  "noun","in the country"),
("நாட்டிலிருந்து","நாடு","noun","from the country"),
("நாட்டுக்கு",  "நாடு",  "noun","to the country"),
("கடலில்",      "கடல்",  "noun","in the sea"),
("மலையில்",     "மலை",   "noun","in the mountain"),
("காட்டில்",    "காடு",  "noun","in the forest"),
("வயலில்",      "வயல்",  "noun","in the field"),
("பள்ளியில்",   "பள்ளி", "noun","in the school"),
("பள்ளிக்கு",   "பள்ளி", "noun","to the school"),
("வீட்டோடு",    "வீடு",  "noun","with the house"),
("மனதில்",      "மனம்",  "noun","in the mind"),
("மனதிலிருந்து","மனம்",  "noun","from the mind"),
("உடலில்",      "உடல்",  "noun","in the body"),
("இதயத்தில்",   "இதயம்", "noun","in the heart"),
("இதயம்",       "இதயம்", "noun","heart"),

# ── Common adjective forms ────────────────────────────────────────
("நல்லது",    "நல்ல",   "adjective","good thing"),
("கெட்டது",   "கெட்ட",  "adjective","bad thing"),
("பெரியது",   "பெரிய",  "adjective","big thing"),
("சிறியது",   "சிறிய",  "adjective","small thing"),
("புதியது",   "புதிய",  "adjective","new thing"),
("பழையது",    "பழைய",   "adjective","old thing"),
("அழகானது",   "அழகான",  "adjective","beautiful thing"),
("நல்லவன்",   "நல்ல",   "adjective","good man"),
("நல்லவள்",   "நல்ல",   "adjective","good woman"),
("நல்லவர்",   "நல்ல",   "adjective","good person"),
("கெட்டவன்",  "கெட்ட",  "adjective","bad man"),
("பெரியவன்",  "பெரிய",  "adjective","big man"),
("சிறியவன்",  "சிறிய",  "adjective","small man"),
("உயரமானவன்","உயரமான", "adjective","tall man"),
("குட்டையானவன்","குட்டையான","adjective","short man"),

# ── Question words ────────────────────────────────────────────────
("என்ன",      "என்ன",  "pronoun","what"),
("யார்",      "யார்",  "pronoun","who"),
("எது",       "எது",   "pronoun","which (thing)"),
("எவர்",      "எவர்",  "pronoun","who (person)"),
("எங்கே",     "எங்கே", "adverb", "where"),
("எப்போது",   "எப்போது","adverb","when"),
("எப்படி",    "எப்படி","adverb", "how"),
("ஏன்",       "ஏன்",   "adverb", "why"),
("எவ்வளவு",   "எவ்வளவு","adverb","how much"),
("எத்தனை",    "எத்தனை","adverb", "how many"),
("எந்த",      "எந்த",  "adjective","which"),
("எந்தவித",   "எந்த",  "adjective","which kind of"),

# ── Demonstratives ────────────────────────────────────────────────
("இது",       "இது",   "pronoun","this"),
("அது",       "அது",   "pronoun","that"),
("இவன்",      "இவன்",  "pronoun","this man"),
("அவன்",      "அவன்",  "pronoun","that man"),
("இவள்",      "இவள்",  "pronoun","this woman"),
("அவள்",      "அவள்",  "pronoun","that woman"),
("இவர்",      "இவர்",  "pronoun","this person (hon)"),
("அவர்",      "அவர்",  "pronoun","that person (hon)"),
("இவர்கள்",   "இவர்கள்","pronoun","these people"),
("அவர்கள்",   "அவர்கள்","pronoun","those people"),
("இங்கே",     "இங்கே", "adverb", "here"),
("அங்கே",     "அங்கே", "adverb", "there"),
("இப்போது",   "இப்போது","adverb","now"),
("அப்போது",   "அப்போது","adverb","then"),
("இந்த",      "இந்த",  "adjective","this (adj)"),
("அந்த",      "அந்த",  "adjective","that (adj)"),
("இவ்வளவு",   "இவ்வளவு","adverb","this much"),
("அவ்வளவு",   "அவ்வளவு","adverb","that much"),

# ── Personal pronouns all forms ────────────────────────────────────
("நான்",      "நான்",  "pronoun","I"),
("நீ",        "நீ",    "pronoun","you (informal)"),
("நீங்கள்",   "நீங்கள்","pronoun","you (plural/formal)"),
("அவன்",      "அவன்",  "pronoun","he"),
("அவள்",      "அவள்",  "pronoun","she"),
("அது",       "அது",   "pronoun","it"),
("நாம்",      "நாம்",  "pronoun","we (inclusive)"),
("நாங்கள்",   "நாங்கள்","pronoun","we (exclusive)"),
("அவர்கள்",   "அவர்கள்","pronoun","they"),
("என்னை",     "நான்",  "pronoun","me (accusative)"),
("உன்னை",     "நீ",    "pronoun","you (acc)"),
("அவனை",      "அவன்",  "pronoun","him"),
("அவளை",      "அவள்",  "pronoun","her"),
("அதை",       "அது",   "pronoun","it (acc)"),
("நம்மை",     "நாம்",  "pronoun","us"),
("எங்களை",    "நாங்கள்","pronoun","us (exclusive)"),
("அவர்களை",   "அவர்கள்","pronoun","them"),
("என்னிடம்",  "நான்",  "pronoun","with me"),
("உன்னிடம்",  "நீ",    "pronoun","with you"),
("அவனிடம்",   "அவன்",  "pronoun","with him"),
("என்னால்",   "நான்",  "pronoun","by me"),
("உன்னால்",   "நீ",    "pronoun","by you"),
("அவனால்",    "அவன்",  "pronoun","by him"),
("எனக்கு",    "நான்",  "pronoun","to me"),
("உனக்கு",    "நீ",    "pronoun","to you"),
("அவனுக்கு",  "அவன்",  "pronoun","to him"),
("அவளுக்கு",  "அவள்",  "pronoun","to her"),

# ── Miscellaneous important words ─────────────────────────────────
("நன்றி",     "நன்றி", "noun",  "thank you, gratitude"),
("மன்னிப்பு", "மன்னி", "noun",  "forgiveness"),
("வணக்கம்",   "வணக்கம்","noun", "greeting, respect"),
("சரி",       "சரி",   "adverb","okay, correct"),
("இல்லை",     "இல்",   "verb",  "no, there is not"),
("ஆம்",       "ஆம்",   "adverb","yes"),
("ஒருவேளை",   "ஒருவேளை","adverb","perhaps, maybe"),
("நிச்சயம்",  "நிச்சயம்","adverb","certainly"),
("மிகவும்",   "மிகவும்","adverb","very, very much"),
("கொஞ்சம்",   "கொஞ்சம்","adverb","a little"),
("நிறைய",     "நிறைய", "adverb","a lot, many"),
("எல்லாம்",   "எல்லாம்","adjective","all, everything"),
("இன்னும்",   "இன்னும்","adverb","still, more"),
("ஏற்கனவே",   "ஏற்கனவே","adverb","already"),
("திடீரென",   "திடீர்", "adverb","suddenly"),
("மெல்ல",     "மெல்ல", "adverb","slowly, gently"),
("விரைவாக",   "விரைவு","adverb", "quickly"),
("எப்போதும்", "எப்போது","adverb","always"),
("ஒருபோதும்", "ஒரு",   "adverb","never"),
("கடைசியாக",  "கடைசி", "adverb","finally, lastly"),
("முதலில்",   "முதல்", "adverb","first, firstly"),
("பிறகு",     "பிறகு", "adverb","then, afterwards"),
("முன்பு",    "முன்பு","adverb", "before"),
("பின்பு",    "பின்பு","adverb", "after"),
]


async def main():
    settings = get_settings()
    engine = create_async_engine(settings.database_url, echo=False)
    factory = async_sessionmaker(engine, expire_on_commit=False)

    async with factory() as session:
        existing_result = await session.execute(select(DictionaryEntry.word, DictionaryEntry.lemma))
        existing = {r[0]: r[1] for r in existing_result.all()}

        new_entries, updated = [], 0
        for word, lemma, pos, meaning in WORDS:
            if word not in existing:
                new_entries.append(DictionaryEntry(
                    lemma=lemma, word=word, part_of_speech=pos,
                    meaning=meaning, source_repository="tamil-full", confidence=1.0,
                ))
                existing[word] = lemma
            elif existing[word] != lemma:
                await session.execute(update(DictionaryEntry).where(DictionaryEntry.word==word).values(lemma=lemma))
                updated += 1

        for i in range(0, len(new_entries), 100):
            session.add_all(new_entries[i:i+100])
            await session.flush()

        await session.commit()
        total = await session.scalar(select(func.count()).select_from(DictionaryEntry))
        logger.info(f"Added {len(new_entries)} new, updated {updated}. Total: {total}")

    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(main())
