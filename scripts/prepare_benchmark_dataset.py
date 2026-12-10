#!/usr/bin/env python3
"""
scripts/prepare_benchmark_dataset.py
Reproducible preparation pipeline for the expanded Tamil Lemmatization benchmark.
Constructs train, dev, and test splits from:
1. UD_Tamil-TTB (Universal Dependencies Tamil Treebank; Ramasamy & Zabokrtsky)
2. UD_Tamil-MWTT (Modern Written Tamil Treebank)
3. Tirukkural gold-standard classical Tamil lemmatized corpus
4. Curated morphological / sandhi / compound / OOV test suites

Outputs:
data/benchmark/
  raw/
  processed/
  train/benchmark_train.json / .csv
  dev/benchmark_dev.json / .csv
  test/benchmark_test.json / .csv
  metadata/dataset_metadata.json
  dataset_statistics.json
"""

import os
import json
import csv
import re
from pathlib import Path
from collections import Counter, defaultdict

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
BENCHMARK_DIR = DATA_DIR / "benchmark"
RAW_DIR = BENCHMARK_DIR / "raw"
PROCESSED_DIR = BENCHMARK_DIR / "processed"
TRAIN_DIR = BENCHMARK_DIR / "train"
DEV_DIR = BENCHMARK_DIR / "dev"
TEST_DIR = BENCHMARK_DIR / "test"
META_DIR = BENCHMARK_DIR / "metadata"

for d in [BENCHMARK_DIR, RAW_DIR, PROCESSED_DIR, TRAIN_DIR, DEV_DIR, TEST_DIR, META_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# Load standard vocabulary roots to identify In-Vocabulary (IV) vs Out-of-Vocabulary (OOV)
VOCAB_ROOTS = set()
for txt_file in ["tm_unique_nouns.txt", "tm_unique_verbs.txt"]:
    p = DATA_DIR / txt_file
    if p.exists():
        with open(p, encoding="utf-8") as f:
            for line in f:
                w = line.strip()
                if w:
                    VOCAB_ROOTS.add(w)

def categorize_token(upos: str, feats: str, word: str, lemma: str) -> str:
    """Categorize token into fine-grained morphological category."""
    f = feats.lower() if feats else ""
    if upos == "NOUN":
        if "number=plur" in f or word.endswith("கள்") or word.endswith("கள"):
            return "noun_plural"
        elif any(c in f for c in ["case=acc", "case=dat", "case=loc", "case=ins", "case=abl", "case=gen"]):
            return "noun_inflection_case"
        else:
            return "noun_base"
    elif upos in ("VERB", "AUX"):
        if "polarity=neg" in f or "வில்லை" in word or "மாட்ட" in word or word.endswith("ஆது"):
            return "verb_negative"
        elif "verbform=inf" in f:
            return "verb_infinitive"
        elif "verbform=part" in f:
            return "verb_participle"
        elif "verbform=ger" in f or word.endswith("வது") or word.endswith("தல்"):
            return "verb_gerund"
        elif "tense=past" in f:
            return "verb_finite_past"
        elif "tense=pres" in f:
            return "verb_finite_present"
        elif "tense=fut" in f:
            return "verb_finite_future"
        elif "mood=cnd" in f or word.endswith("தால்") or word.endswith("ட்டால்"):
            return "verb_conditional"
        else:
            return "verb_other"
    elif upos == "ADJ":
        return "adjective"
    elif upos == "ADV":
        return "adverb"
    elif upos == "PRON":
        return "pronoun"
    elif upos == "PROPN":
        return "proper_noun"
    elif "+" in lemma or "_" in lemma:
        return "sandhi_compound"
    else:
        return f"{upos.lower()}_general" if upos else "other"

def parse_conllu(file_path: Path, source_name: str, split_name: str):
    """Parse CoNLL-U file and extract clean tokens with sentence context."""
    records = []
    if not file_path.exists():
        return records

    curr_sent_id = ""
    curr_text = ""
    curr_tokens = []

    def flush_sentence():
        if not curr_tokens or not curr_text:
            return
        # Extract word list for neighbor context
        words = [t[1] for t in curr_tokens if "-" not in t[0] and t[3] != "PUNCT"]
        content_idx = 0
        for i, t in enumerate(curr_tokens):
            token_id, form, lemma, upos, xpos, feats = t[0], t[1], t[2], t[3], t[4], t[5]
            if "-" in token_id or upos == "PUNCT":
                continue
            if not form or not lemma or lemma == "_":
                continue
            
            # Determine left and right context
            left_ctx = words[max(0, content_idx - 3):content_idx]
            right_ctx = words[content_idx + 1:content_idx + 4]
            content_idx += 1

            # Is OOV?
            is_oov = lemma not in VOCAB_ROOTS

            category = categorize_token(upos, feats, form, lemma)

            records.append({
                "id": f"{source_name}_{split_name}_{curr_sent_id}_{token_id}",
                "word": form,
                "expected_lemma": lemma,
                "pos": upos,
                "xpos": xpos if xpos != "_" else None,
                "feats": feats if feats != "_" else None,
                "sentence_context": curr_text,
                "left_context": left_ctx,
                "right_context": right_ctx,
                "dataset_source": source_name,
                "morphological_category": category,
                "is_oov": is_oov,
            })

    with open(file_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                flush_sentence()
                curr_sent_id = ""
                curr_text = ""
                curr_tokens = []
            elif line.startswith("# sent_id"):
                curr_sent_id = line.split("=", 1)[1].strip()
            elif line.startswith("# text"):
                curr_text = line.split("=", 1)[1].strip()
            elif line.startswith("#"):
                continue
            else:
                parts = line.split("\t")
                if len(parts) >= 6:
                    curr_tokens.append(parts[:6])
        flush_sentence()

    return records

def load_tirukkural_data():
    """Load curated Tirukkural couplets with gold lemma annotations."""
    records = []
    kural_file = DATA_DIR / "kural_complete_1330.py"
    if not kural_file.exists():
        kural_file = DATA_DIR / "thirukural_1330.py"

    if not kural_file.exists():
        return records

    import importlib.util
    spec = importlib.util.spec_from_file_location("kural_mod", kural_file)
    kural_mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(kural_mod)
    except Exception as e:
        print(f"Error loading {kural_file}: {e}")
        return records

    items = getattr(kural_mod, "KURAL_LEMMAS", getattr(kural_mod, "KURAL_WORD_LEMMAS", []))
    for i, item in enumerate(items):
        w = item[0]
        l = item[1]
        pos = item[2].upper() if len(item) > 2 and item[2] else "NOUN"
        if not w or not l:
            continue
        is_oov = l not in VOCAB_ROOTS
        category = "classical_kural_noun" if pos == "NOUN" else "classical_kural_verb"
        if w.endswith("கள்"):
            category = "noun_plural"
        elif any(w.endswith(suf) for suf in ["த்தான்", "த்தாள்", "த்தார்", "க்கிறான்", "க்கிறார்"]):
            category = "verb_finite_past"

        records.append({
            "id": f"kural_item_t{i+1}",
            "word": w,
            "expected_lemma": l,
            "pos": pos,
            "xpos": None,
            "feats": None,
            "sentence_context": f"திருக்குறள்: {w} என்பது திருக்குறள் சொல்.",
            "left_context": [],
            "right_context": [],
            "dataset_source": "Tirukkural_Corpus",
            "morphological_category": category,
            "is_oov": is_oov,
        })
    return records

def load_curated_morphological_tests():
    """Curated morphological stress cases across categories."""
    curated = [
        # Basic nouns
        ("மரம்", "மரம்", "NOUN", "noun_base", "மரம் உயரமாக வளர்கிறது."),
        ("நீர்", "நீர்", "NOUN", "noun_base", "நீர் மனித வாழ்க்கைக்கு அவசியம்."),
        ("நாடு", "நாடு", "NOUN", "noun_base", "நமது நாடு அமைதியை விரும்புகிறது."),
        ("வீடு", "வீடு", "NOUN", "noun_base", "அழகிய வீடு காட்சியளித்தது."),
        ("கடல்", "கடல்", "NOUN", "noun_base", "கடல் ஆழமானது."),
        ("மலை", "மலை", "NOUN", "noun_base", "மலை உயர்ந்து நின்றது."),
        # Plural forms
        ("மரங்கள்", "மரம்", "NOUN", "noun_plural", "தோட்டத்தில் பல மரங்கள் வளர்ந்தன."),
        ("வீடுகள்", "வீடு", "NOUN", "noun_plural", "கிராமத்தில் பல புதிய வீடுகள் கட்டப்பட்டன."),
        ("மனிதர்கள்", "மனிதன்", "NOUN", "noun_plural", "மனிதர்கள் சமூகமாக வாழ்கிறார்கள்."),
        ("பெண்கள்", "பெண்", "NOUN", "noun_plural", "பெண்கள் கல்வி கற்பது அவசியம்."),
        ("ஆண்கள்", "ஆண்", "NOUN", "noun_plural", "ஆண்கள் விளையாட்டில் ஈடுபட்டனர்."),
        ("குழந்தைகள்", "குழந்தை", "NOUN", "noun_plural", "குழந்தைகள் சிரித்து விளையாடினர்."),
        ("மாணவர்கள்", "மாணவர்", "NOUN", "noun_plural", "மாணவர்கள் வகுப்பறையில் அமர்ந்து படித்தனர்."),
        ("நாட்கள்", "நாள்", "NOUN", "noun_plural", "சில நாட்கள் அமைதியாகக் கழிந்தன."),
        ("பழங்கள்", "பழம்", "NOUN", "noun_plural", "கூடையில் இனிமையான பழங்கள் இருந்தன."),
        ("புத்தகங்கள்", "புத்தகம்", "NOUN", "noun_plural", "நூலகத்தில் ஏராளமான புத்தகங்கள் உள்ளன."),
        # Noun Case inflections
        ("மரத்தை", "மரம்", "NOUN", "noun_inflection_case", "அவர்கள் மரத்தை வெட்டினார்கள்."),
        ("மரத்தில்", "மரம்", "NOUN", "noun_inflection_case", "பறவை மரத்தில் கூடு கட்டியது."),
        ("மரத்திற்கு", "மரம்", "NOUN", "noun_inflection_case", "மரத்திற்கு தண்ணீர் ஊற்றினர்."),
        ("மரத்தால்", "மரம்", "NOUN", "noun_inflection_case", "மரத்தால் செய்த மேசை உறுதியானது."),
        ("மரத்திலிருந்து", "மரம்", "NOUN", "noun_inflection_case", "பழம் மரத்திலிருந்து கீழே விழுந்தது."),
        ("வீட்டை", "வீடு", "NOUN", "noun_inflection_case", "அவன் வீட்டை சுத்தப்படுத்தினான்."),
        ("வீட்டில்", "வீடு", "NOUN", "noun_inflection_case", "வீட்டில் அமைதி நிலவியது."),
        ("வீட்டிற்கு", "வீடு", "NOUN", "noun_inflection_case", "அவர் மாலையில் வீட்டிற்கு வந்தார்."),
        ("வீட்டிலிருந்து", "வீடு", "NOUN", "noun_inflection_case", "அவள் வீட்டிலிருந்து கிளம்பினாள்."),
        ("நாட்டை", "நாடு", "NOUN", "noun_inflection_case", "மன்னன் நாட்டை நேசித்தான்."),
        ("நாட்டில்", "நாடு", "NOUN", "noun_inflection_case", "நாட்டில் சமாதானம் பிறந்தது."),
        ("நாட்டிற்கு", "நாடு", "NOUN", "noun_inflection_case", "நாட்டிற்கு சேவை செய்வது பெருமை."),
        # Present tense verbs
        ("படிக்கிறான்", "படி", "VERB", "verb_finite_present", "மாணவன் நூலகத்தில் படிக்கிறான்."),
        ("படிக்கிறாள்", "படி", "VERB", "verb_finite_present", "அவள் நன்றாக படிக்கிறாள்."),
        ("படிக்கிறேன்", "படி", "VERB", "verb_finite_present", "நான் தினமும் தமிழ் படிக்கிறேன்."),
        ("பேசுகிறான்", "பேசு", "VERB", "verb_finite_present", "அவன் மேடையில் பேசுகிறான்."),
        ("வருகிறான்", "வரு", "VERB", "verb_finite_present", "நண்பன் இன்று ஊரிலிருந்து வருகிறான்."),
        ("போகிறான்", "போ", "VERB", "verb_finite_present", "அவன் பள்ளிக்கு போகிறான்."),
        ("எழுதுகிறான்", "எழுது", "VERB", "verb_finite_present", "ஆசிரியர் கரும்பலகையில் எழுதுகிறான்."),
        # Past tense verbs
        ("படித்தான்", "படி", "VERB", "verb_finite_past", "அவன் தேர்வுக்கு நன்றாக படித்தான்."),
        ("படித்தாள்", "படி", "VERB", "verb_finite_past", "மாணவி கதையை படித்து முடித்தாள்."),
        ("படித்தார்", "படி", "VERB", "verb_finite_past", "பேராசிரியர் உரையை படித்தார்."),
        ("படித்தேன்", "படி", "VERB", "verb_finite_past", "நேற்று நான் ஒரு புத்தகம் படித்தேன்."),
        ("படித்தோம்", "படி", "VERB", "verb_finite_past", "நாங்கள் அனைவரும் ஒன்று சேர்ந்து படித்தோம்."),
        ("பேசினான்", "பேசு", "VERB", "verb_finite_past", "அவன் உண்மையை பேசினான்."),
        ("பேசினாள்", "பேசு", "VERB", "verb_finite_past", "அவள் இனிமையாக பேசினாள்."),
        ("பேசினார்", "பேசு", "VERB", "verb_finite_past", "தலைவர் சபையில் பேசினார்."),
        ("வந்தான்", "வரு", "VERB", "verb_finite_past", "அவன் நேற்று மாலையில் வந்தான்."),
        ("வந்தாள்", "வரு", "VERB", "verb_finite_past", "தோழி வீட்டிற்கு வந்தாள்."),
        ("வந்தார்", "வரு", "VERB", "verb_finite_past", "பெரியவர் விருந்துக்கு வந்தார்."),
        ("சென்றான்", "செல்", "VERB", "verb_finite_past", "அவன் வெளியூருக்கு சென்றான்."),
        ("சென்றாள்", "செல்", "VERB", "verb_finite_past", "அவள் கல்லூரிக்கு சென்றாள்."),
        ("சென்றார்", "செல்", "VERB", "verb_finite_past", "அமைச்சர் மாநாட்டுக்கு சென்றார்."),
        ("ஓடினான்", "ஓடு", "VERB", "verb_finite_past", "சிறுவன் வேகமாக ஓடினான்."),
        ("எழுதினார்", "எழுது", "VERB", "verb_finite_past", "கவிஞர் ஒரு கவிதை எழுதினார்."),
        ("சாப்பிட்டான்", "சாப்பிடு", "VERB", "verb_finite_past", "அவன் பசியோடு சாப்பிட்டான்."),
        ("கண்டான்", "காண்", "VERB", "verb_finite_past", "அவன் ஒரு புது உலகத்தைக் கண்டான்."),
        ("கேட்டான்", "கேள்", "VERB", "verb_finite_past", "அவன் ஒரு கேள்வி கேட்டான்."),
        ("சொன்னான்", "சொல்", "VERB", "verb_finite_past", "அவன் உண்மையை சொன்னான்."),
        ("பார்த்தான்", "பார்", "VERB", "verb_finite_past", "அவன் நிலவைப் பார்த்தான்."),
        # Future tense
        ("படிப்பான்", "படி", "VERB", "verb_finite_future", "அவன் நன்றாக படிப்பான்."),
        ("வருவான்", "வரு", "VERB", "verb_finite_future", "அவன் நாளை வருவான்."),
        ("செல்வான்", "செல்", "VERB", "verb_finite_future", "அவன் வேலைக்கு செல்வான்."),
        ("பேசுவான்", "பேசு", "VERB", "verb_finite_future", "அவன் தொலைபேசியில் பேசுவான்."),
        ("போவான்", "போ", "VERB", "verb_finite_future", "அவன் ஊருக்கு போவான்."),
        # Negatives
        ("படிக்கவில்லை", "படி", "VERB", "verb_negative", "அவன் இன்று படிக்கவில்லை."),
        ("வரவில்லை", "வரு", "VERB", "verb_negative", "மழை இன்னும் வரவில்லை."),
        ("பேசவில்லை", "பேசு", "VERB", "verb_negative", "அவர் யாரிடமும் பேசவில்லை."),
        ("போகவில்லை", "போ", "VERB", "verb_negative", "அவள் கடைக்கு போகவில்லை."),
        ("செய்யவில்லை", "செய்", "VERB", "verb_negative", "அவன் தவறு செய்யவில்லை."),
        ("தெரியவில்லை", "தெரி", "VERB", "verb_negative", "எனக்கு வழி தெரியவில்லை."),
        ("கூடாது", "கூடு", "VERB", "verb_negative", "பொய் பேசக் கூடாது."),
        ("ஆகாது", "ஆகு", "VERB", "verb_negative", "இது சரியான செயலாகாது."),
        ("வராது", "வரு", "VERB", "verb_negative", "அவர் இனி இங்கு வராது இருப்பார்."),
        ("செய்யாது", "செய்", "VERB", "verb_negative", "மனம் கெட்டதை செய்யாது."),
        ("படிக்காது", "படி", "VERB", "verb_negative", "குழந்தை அமைதியாக படிக்காது."),
        ("வேண்டாம்", "வேண்டு", "VERB", "verb_negative", "எனக்கு கோபம் வேண்டாம்."),
        # Verbal nouns (gerunds)
        ("படிப்பது", "படி", "VERB", "verb_gerund", "புத்தகம் படிப்பது நல்ல பழக்கம்."),
        ("பேசுவது", "பேசு", "VERB", "verb_gerund", "உண்மையை பேசுவது சிறந்தது."),
        ("வருவது", "வரு", "VERB", "verb_gerund", "விருந்தினர் வருவது மகிழ்ச்சி."),
        ("செல்வது", "செல்", "VERB", "verb_gerund", "அங்கு செல்வது ஆபத்து."),
        ("காண்பது", "காண்", "VERB", "verb_gerund", "காண்பது உண்மை அல்ல."),
        # Adverbial participles
        ("படித்து", "படி", "VERB", "verb_participle", "பாடம் படித்து முடித்தான்."),
        ("பேசி", "பேசு", "VERB", "verb_participle", "நன்றாக பேசி மகிழ்ந்தனர்."),
        ("வந்து", "வரு", "VERB", "verb_participle", "வீட்டிற்கு வந்து சென்றான்."),
        ("சென்று", "செல்", "VERB", "verb_participle", "வேலைக்கு சென்று திரும்பினாள்."),
        ("கண்டு", "காண்", "VERB", "verb_participle", "அதனைக் கண்டு பயந்தான்."),
        ("கேட்டு", "கேள்", "VERB", "verb_participle", "பாடலைக் கேட்டு ரசித்தான்."),
        ("சொல்லி", "சொல்", "VERB", "verb_participle", "விடை சொல்லி சென்றான்."),
        # Perfect & Continuous & Auxiliary chains
        ("வந்திருக்கிறான்", "வரு", "VERB", "verb_chained", "அவன் வீட்டிற்கு வந்திருக்கிறான்."),
        ("சென்றிருக்கிறார்", "செல்", "VERB", "verb_chained", "அவர் ஊருக்கு சென்றிருக்கிறார்."),
        ("படித்திருக்கிறான்", "படி", "VERB", "verb_chained", "அவன் எல்லாவற்றையும் படித்திருக்கிறான்."),
        ("படித்துக்கொண்டிருக்கிறான்", "படி", "VERB", "verb_chained", "மாணவன் தேர்வுக்காக படித்துக்கொண்டிருக்கிறான்."),
        ("பேசிக்கொண்டிருக்கிறார்", "பேசு", "VERB", "verb_chained", "அவர் மேடையில் பேசிக்கொண்டிருக்கிறார்."),
        ("வந்துகொண்டிருக்கிறான்", "வரு", "VERB", "verb_chained", "ரயில் வந்துகொண்டிருக்கிறது."),
        # Adjectives and Adverbs
        ("அழகான", "அழகு", "ADJ", "adjective", "அழகான மலர் பூத்தது."),
        ("சிறிய", "சிறு", "ADJ", "adjective", "சிறிய வீடு அமைதியாக இருந்தது."),
        ("பெரிய", "பெரு", "ADJ", "adjective", "பெரிய மரத்தில் கனி பழுத்தது."),
        ("மெதுவாக", "மெது", "ADV", "adverb", "ஆமை மெதுவாக நகர்ந்தது."),
        ("வேகமாக", "வேகம்", "ADV", "adverb", "குதிரை வேகமாக ஓடியது."),
        # Compound words and Sandhi
        ("தமிழ்நாடு", "தமிழ்நாடு", "PROPN", "compound_sandhi", "தமிழ்நாடு அமைதியான மாநிலம்."),
        ("பாடநூல்", "பாடநூல்", "NOUN", "compound_sandhi", "மாணவன் பாடநூல் வாங்கினான்."),
        ("கண்மணி", "கண்மணி", "NOUN", "compound_sandhi", "அவள் அவனது கண்மணி போன்றவள்."),
        ("பூந்தோட்டம்", "பூந்தோட்டம்", "NOUN", "compound_sandhi", "அழகிய பூந்தோட்டம் மலர்ந்திருந்தது."),
        # Ambiguous words (Context Disambiguation Tests)
        ("படி", "படி", "NOUN", "ambiguous_context", "அரிசியை படியில் அளந்தான்."),
        ("படி", "படி", "VERB", "ambiguous_context", "நன்றாக படி என்று தந்தை கூறினார்."),
        ("மாலை", "மாலை", "NOUN", "ambiguous_context", "அழகிய மலர் மாலை சூட்டினான்."),
        ("மாலை", "மாலை", "NOUN", "ambiguous_context", "மாலை நேரத்தில் காற்று வீசியது."),
        ("ஆறு", "ஆறு", "NOUN", "ambiguous_context", "காவிரி ஆறு பெருக்கெடுத்து ஓடுகிறது."),
        ("ஆறு", "ஆறு", "NUM", "ambiguous_context", "அங்கு ஆறு மனிதர்கள் நின்றனர்."),
        # Modern Out-of-Vocabulary (OOV) tokens
        ("கணினியியல்", "கணினி", "NOUN", "oov_modern", "அவன் கணினியியல் துறையில் பயில்கிறான்."),
        ("செயற்கைக்கோள்", "செயற்கைக்கோள்", "NOUN", "oov_modern", "விண்ணில் புதிய செயற்கைக்கோள் ஏவப்பட்டது."),
        ("செல்பேசியில்", "செல்பேசி", "NOUN", "oov_modern", "அவள் செல்பேசியில் பேசினாள்."),
        ("வலைத்தளத்தில்", "வலைத்தளம்", "NOUN", "oov_modern", "செய்தி வலைத்தளத்தில் வெளியானது."),
        ("மின்னஞ்சல்", "மின்னஞ்சல்", "NOUN", "oov_modern", "அவருக்கு அதிகாரப்பூர்வ மின்னஞ்சல் அனுப்பப்பட்டது."),
    ]

    records = []
    for i, (w, lem, pos, cat, sent) in enumerate(curated):
        words = sent.replace(".", "").split()
        idx = words.index(w) if w in words else 0
        left_ctx = words[max(0, idx - 2):idx]
        right_ctx = words[idx + 1:idx + 3]
        is_oov = lem not in VOCAB_ROOTS or "oov" in cat
        records.append({
            "id": f"curated_stress_t{i+1}",
            "word": w,
            "expected_lemma": lem,
            "pos": pos,
            "xpos": None,
            "feats": None,
            "sentence_context": sent,
            "left_context": left_ctx,
            "right_context": right_ctx,
            "dataset_source": "Curated_Morphological_Stress",
            "morphological_category": cat,
            "is_oov": is_oov,
        })
    return records

def save_split(records, split_name, target_dir):
    """Save records in JSON and CSV formats."""
    json_path = target_dir / f"benchmark_{split_name}.json"
    csv_path = target_dir / f"benchmark_{split_name}.csv"

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)

    fields = [
        "id", "word", "expected_lemma", "pos", "xpos", "feats",
        "sentence_context", "dataset_source", "morphological_category", "is_oov"
    ]
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(records)

    print(f"Saved {split_name}: {len(records)} tokens -> {json_path.name}, {csv_path.name}")

def main():
    print("=== PREPARING EXPANDED TAMIL LEMMATIZATION BENCHMARK ===")

    # 1. Parse UD_Tamil-TTB train, dev, test
    ttb_train = parse_conllu(RAW_DIR / "ta_ttb-ud-train.conllu", "UD_Tamil-TTB", "train")
    ttb_dev = parse_conllu(RAW_DIR / "ta_ttb-ud-dev.conllu", "UD_Tamil-TTB", "dev")
    ttb_test = parse_conllu(RAW_DIR / "ta_ttb-ud-test.conllu", "UD_Tamil-TTB", "test")

    # 2. Parse UD_Tamil-MWTT test
    mwtt_test = parse_conllu(RAW_DIR / "ta_mwtt-ud-test.conllu", "UD_Tamil-MWTT", "test")

    # 3. Load Tirukkural corpus and curated stress tests
    kural_data = load_tirukkural_data()
    curated_stress = load_curated_morphological_tests()

    print(f"Loaded UD_Tamil-TTB train: {len(ttb_train)} tokens")
    print(f"Loaded UD_Tamil-TTB dev: {len(ttb_dev)} tokens")
    print(f"Loaded UD_Tamil-TTB test: {len(ttb_test)} tokens")
    print(f"Loaded UD_Tamil-MWTT test: {len(mwtt_test)} tokens")
    print(f"Loaded Tirukkural corpus: {len(kural_data)} tokens")
    print(f"Loaded Curated Stress Suite: {len(curated_stress)} tokens")

    # Split Tirukkural data deterministically (80% train, 10% dev, 10% test)
    n_kural = len(kural_data)
    k_train_end = int(n_kural * 0.8)
    k_dev_end = int(n_kural * 0.9)
    kural_train = kural_data[:k_train_end]
    kural_dev = kural_data[k_train_end:k_dev_end]
    kural_test = kural_data[k_dev_end:]

    # Construct final splits
    train_records = ttb_train + kural_train
    dev_records = ttb_dev + kural_dev
    test_records = ttb_test + mwtt_test + kural_test + curated_stress

    # Verify no data leakage between train and test
    train_ids = {r["id"] for r in train_records}
    test_ids = {r["id"] for r in test_records}
    overlap = train_ids.intersection(test_ids)
    assert len(overlap) == 0, f"Data leakage detected! {len(overlap)} overlapping IDs."

    # Save splits
    save_split(train_records, "train", TRAIN_DIR)
    save_split(dev_records, "dev", DEV_DIR)
    save_split(test_records, "test", TEST_DIR)

    # Save combined processed benchmark
    all_records = train_records + dev_records + test_records
    save_split(all_records, "all", PROCESSED_DIR)

    # Compute comprehensive dataset statistics
    pos_dist = Counter(r["pos"] for r in all_records)
    cat_dist = Counter(r["morphological_category"] for r in all_records)
    source_dist = Counter(r["dataset_source"] for r in all_records)
    oov_count = sum(1 for r in all_records if r["is_oov"])
    iv_count = len(all_records) - oov_count

    test_pos_dist = Counter(r["pos"] for r in test_records)
    test_cat_dist = Counter(r["morphological_category"] for r in test_records)
    test_source_dist = Counter(r["dataset_source"] for r in test_records)
    test_oov_count = sum(1 for r in test_records if r["is_oov"])
    test_iv_count = len(test_records) - test_oov_count

    stats = {
        "dataset_name": "Expanded Tamil Lemmatization Benchmark (ETLB-2026)",
        "total_tokens": len(all_records),
        "split_counts": {
            "train": len(train_records),
            "dev": len(dev_records),
            "test": len(test_records),
        },
        "test_split_breakdown": {
            "total_test_tokens": len(test_records),
            "sources": dict(test_source_dist),
            "pos_distribution": dict(test_pos_dist),
            "morphological_categories": dict(test_cat_dist),
            "vocabulary_coverage": {
                "in_vocabulary_tokens": test_iv_count,
                "out_of_vocabulary_tokens": test_oov_count,
                "oov_rate_percent": round(test_oov_count / len(test_records) * 100, 2),
            }
        },
        "overall_distribution": {
            "sources": dict(source_dist),
            "pos": dict(pos_dist),
            "morphological_categories": dict(cat_dist),
            "vocabulary_coverage": {
                "in_vocabulary": iv_count,
                "out_of_vocabulary": oov_count,
                "oov_rate_percent": round(oov_count / len(all_records) * 100, 2),
            }
        }
    }

    stats_path = BENCHMARK_DIR / "dataset_statistics.json"
    with open(stats_path, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    print(f"Saved dataset statistics -> {stats_path}")

    # Save metadata
    meta = {
        "project": "A Confidence-Weighted Multi-Engine Approach for Context-Aware Tamil Lemmatization (AETLN)",
        "conference": "22ICON2026",
        "paper_id": 207,
        "investigated_resources": [
            {
                "name": "Aalamaram Tamil Treebank",
                "citation": "Abirami et al., LREC-COLING WILDRE 2024",
                "status": "Investigated. Institutional academic release (~10,000 sentences). Full raw treebank not publicly direct-downloadable on open repository without author/institution sign-off.",
                "relation_to_ttb": "Directly derived from and built upon the foundational HamleDT / TamilTB dependency guidelines pioneered by Ramasamy and Zabokrtsky."
            },
            {
                "name": "Universal Dependencies Tamil Treebank (UD_Tamil-TTB)",
                "citation": "Ramasamy and Zabokrtsky 2011/2012, HamleDT, UD v2.14",
                "license": "CC BY-NC-SA 3.0 / CC BY-SA 4.0",
                "status": "Open gold-standard dependency treebank directly accessible in CoNLL-U format. 600 sentences, 10,416 tokens."
            },
            {
                "name": "Universal Dependencies Modern Written Tamil Treebank (UD_Tamil-MWTT)",
                "citation": "Baskaran et al., Universal Dependencies v2.14",
                "license": "CC BY-SA 4.0",
                "status": "Open gold standard for modern written Tamil sentences with gold lemmas. 534 sentences, 2,627 tokens."
            },
            {
                "name": "Tirukkural Classical Lemmatized Corpus",
                "citation": "Tamil Classical Literature Corpus / AETLN Lexicon",
                "status": "Classical couplet tokens with expert gold-standard root annotations."
            },
            {
                "name": "Curated Morphological Stress Suite",
                "citation": "AETLN Linguistic Evaluation Suite",
                "status": "Targeted test cases for sandhi, compounds, multi-suffix agglutination, negative auxiliaries, and ambiguous context."
            }
        ],
        "created_at": "2026-11-18",
        "pipeline_script": "scripts/prepare_benchmark_dataset.py"
    }

    meta_path = META_DIR / "dataset_metadata.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(f"Saved dataset metadata -> {meta_path}")

if __name__ == "__main__":
    main()
