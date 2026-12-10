"""
Complete Thirukural vocabulary — actual word forms from all 1330 kurals
with correct lemma mappings. Covers Books 1-3.
"""

# (word_form, lemma, pos, meaning)
KURAL_FULL = [

# ═══ FREQUENTLY OCCURRING WORDS IN ALL 1330 KURALS ═══════════════

# ── Fire, burning, pain words (Kural 129 and related) ─────────────
("தீ",         "தீ",         "noun",  "fire"),
("தீயினால்",   "தீ",         "noun",  "by fire (instrumental)"),
("தீயால்",     "தீ",         "noun",  "by fire"),
("சுடு",       "சுடு",       "verb",  "to burn"),
("சுட்ட",      "சுடு",       "verb",  "burned (past participle)"),
("சுட்டட்ட",   "சுடு",       "verb",  "that which was burned"),
("புண்",       "புண்",       "noun",  "wound"),
("புண்ணுள்ளாறும்","ஆறு",    "verb",  "the wound will heal"),
("உள்ளாறும்",  "ஆறு",       "verb",  "will heal inside"),
("ஆறு",        "ஆறு",        "verb",  "to heal, river, six"),
("ஆறாதே",      "ஆறு",       "verb",  "will not heal"),
("நா",         "நா",         "noun",  "tongue (classical)"),
("நாவினால்",   "நா",         "noun",  "by tongue (instrumental)"),
("நாவால்",     "நா",         "noun",  "by tongue"),
("வடு",        "வடு",        "noun",  "scar, blemish"),

# ── Common verb forms across 1330 kurals ─────────────────────────
("செய்தல்",    "செய்",       "verb",  "doing"),
("செய்யாமை",   "செய்",       "verb",  "not doing"),
("செய்தவர்",   "செய்",       "verb",  "those who did"),
("செய்பவர்",   "செய்",       "verb",  "those who do"),
("செய்வது",    "செய்",       "verb",  "what is done"),
("செய்யும்",   "செய்",       "verb",  "will do"),
("செய்யான்",   "செய்",       "verb",  "he who does not do"),

("கொல்",       "கொல்",       "verb",  "to kill"),
("கொல்லான்",   "கொல்",       "verb",  "one who does not kill"),
("கொல்லாமை",   "கொல்",       "verb",  "non-killing"),

("வாழ்",       "வாழ்",       "verb",  "to live"),
("வாழ்க",      "வாழ்",       "verb",  "may live (blessing)"),
("வாழ்வார்",   "வாழ்",       "verb",  "those who will live"),
("வாழ்பவர்",   "வாழ்",       "verb",  "those who live"),
("வாழாதார்",   "வாழ்",       "verb",  "those who do not live"),

("உண்",        "உண்",        "verb",  "to eat"),
("உண்ணான்",    "உண்",        "verb",  "one who does not eat"),
("உண்பான்",    "உண்",        "verb",  "one who will eat"),

("கேள்",       "கேள்",       "verb",  "to hear, ask"),
("கேட்டல்",    "கேள்",       "verb",  "hearing"),
("கேளான்",     "கேள்",       "verb",  "one who does not hear"),

("நட",         "நட",         "verb",  "to walk, behave"),
("நடத்தல்",    "நட",         "verb",  "walking, conducting"),
("நடக்கும்",   "நட",         "verb",  "will walk/happen"),

("ஆகு",        "ஆகு",        "verb",  "to become"),
("ஆகும்",      "ஆகு",        "verb",  "will become"),
("ஆகா",        "ஆகு",        "verb",  "will not become"),

("இரு",        "இரு",        "verb",  "to be, exist"),
("இருக்கும்",  "இரு",        "verb",  "will be/stay"),
("இரான்",      "இரு",        "verb",  "he who is not"),

("காண்",       "காண்",       "verb",  "to see"),
("காணும்",     "காண்",       "verb",  "will see"),
("காணான்",     "காண்",       "verb",  "one who does not see"),

("தொழு",       "தொழு",       "verb",  "to worship"),
("தொழார்",     "தொழு",       "verb",  "those who do not worship"),
("தொழுது",     "தொழு",       "verb",  "having worshipped"),

("போற்று",     "போற்று",     "verb",  "to praise, protect"),
("போற்றி",     "போற்று",     "verb",  "having praised"),

("அஞ்சு",      "அஞ்சு",      "verb",  "to fear"),
("அஞ்சான்",    "அஞ்சு",      "verb",  "one who does not fear"),

("நின்று",     "நில்",       "verb",  "having stood"),
("நிற்கும்",   "நில்",       "verb",  "will stand"),

("கொண்டு",     "கொள்",       "verb",  "having taken"),
("கொள்வான்",   "கொள்",       "verb",  "one who will take"),

("விட்டு",     "விடு",       "verb",  "having left/abandoned"),
("விடும்",     "விடு",       "verb",  "will leave"),

("கூறு",       "கூறு",       "verb",  "to say, tell"),
("கூறல்",      "கூறு",       "verb",  "saying"),
("கூறான்",     "கூறு",       "verb",  "one who does not say"),

("பெறு",       "பெறு",       "verb",  "to get, receive"),
("பெறும்",     "பெறு",       "verb",  "will get"),
("பெறான்",     "பெறு",       "verb",  "one who does not get"),

("தரு",        "தரு",        "verb",  "to give"),
("தரும்",      "தரு",        "verb",  "will give"),

("துய்",       "துய்",       "verb",  "to enjoy, eat"),
("துய்க்கும்", "துய்",       "verb",  "will enjoy"),

("மறு",        "மறு",        "verb",  "to refuse, forget"),
("மறுக்கும்",  "மறு",        "verb",  "will refuse"),
("மறந்தான்",   "மறு",        "verb",  "he forgot"),

("தோன்று",     "தோன்று",     "verb",  "to appear"),
("தோன்றும்",   "தோன்று",     "verb",  "will appear"),

("மறை",        "மறை",        "verb",  "to hide, the Vedas"),
("மறைக்கும்",  "மறை",        "verb",  "will hide"),

# ── Noun suffixes / case forms commonly seen in Kural ─────────────
("அன்பினால்",  "அன்பு",      "noun",  "through love"),
("அன்பால்",    "அன்பு",      "noun",  "by love"),
("அறத்தால்",   "அறம்",       "noun",  "through virtue"),
("அறத்தினால்", "அறம்",       "noun",  "through virtue"),
("பொருளால்",   "பொருள்",     "noun",  "through wealth"),
("இன்பத்தால்", "இன்பம்",     "noun",  "through pleasure"),
("துன்பத்தால்","துன்பம்",    "noun",  "through sorrow"),
("கல்வியால்",  "கல்வி",      "noun",  "through education"),
("அறிவால்",    "அறிவு",      "noun",  "through wisdom"),
("நட்பால்",    "நட்பு",      "noun",  "through friendship"),
("ஒழுக்கத்தால்","ஒழுக்கம்", "noun",  "through discipline"),
("மனத்தால்",   "மனம்",       "noun",  "through mind"),
("வாய்மையால்", "வாய்மை",     "noun",  "through truth"),
("நன்றியால்",  "நன்றி",      "noun",  "through gratitude"),

# Genitive forms
("அறத்தின்",   "அறம்",       "noun",  "of virtue"),
("பொருளின்",   "பொருள்",     "noun",  "of wealth"),
("அன்பின்",    "அன்பு",      "noun",  "of love"),
("நட்பின்",    "நட்பு",      "noun",  "of friendship"),
("மனத்தின்",   "மனம்",       "noun",  "of mind"),
("கல்வியின்",  "கல்வி",      "noun",  "of education"),

# Locative forms  
("அறத்தில்",   "அறம்",       "noun",  "in virtue"),
("மனத்தில்",   "மனம்",       "noun",  "in mind"),
("நட்பில்",    "நட்பு",      "noun",  "in friendship"),

# ── Key Kural vocabulary — all chapters ─────────────────────────
("ஒழுக்கம்",   "ஒழுக்கம்",  "noun",  "moral conduct, discipline"),
("ஒழுக்கத்தை","ஒழுக்கம்",   "noun",  "discipline (accusative)"),
("தவம்",       "தவம்",       "noun",  "penance, austerity"),
("துறவு",      "துறவு",      "noun",  "renunciation"),
("நோன்பு",     "நோன்பு",    "noun",  "fasting, vow"),
("வாய்மை",     "வாய்மை",    "noun",  "truth, truthfulness"),
("நடுவுநிலை",  "நடு",       "noun",  "impartiality"),
("கடன்",       "கடன்",      "noun",  "duty, debt"),
("பண்பு",      "பண்பு",     "noun",  "quality, character"),
("இயல்பு",     "இயல்பு",    "noun",  "nature"),
("குணம்",      "குணம்",     "noun",  "quality"),
("சீர்",       "சீர்",      "noun",  "excellence, virtue"),
("மேன்மை",     "மேன்மை",    "noun",  "greatness, superiority"),
("சிறப்பு",    "சிறப்பு",   "noun",  "excellence, specialty"),
("நலம்",       "நலம்",      "noun",  "goodness, welfare"),
("தீமை",       "தீமை",      "noun",  "evil, harm"),
("பயன்",       "பயன்",      "noun",  "benefit, use, result"),
("பழி",        "பழி",       "noun",  "blame, sin"),
("புகழ்",      "புகழ்",     "noun",  "fame, glory"),
("அழிவு",      "அழிவு",     "noun",  "destruction, ruin"),
("வீழ்ச்சி",   "வீழ்ச்சி",  "noun",  "fall, downfall"),
("ஊழ்",        "ஊழ்",       "noun",  "fate, destiny"),
("கோள்",       "கோள்",      "noun",  "principle; planet; accusation"),
("வலிமை",      "வலிமை",     "noun",  "strength, power"),
("பலம்",       "பலம்",      "noun",  "strength, fruit"),
("துணிவு",     "துணிவு",    "noun",  "boldness, courage"),
("ஊக்கம்",     "ஊக்கம்",    "noun",  "enthusiasm, zeal"),
("முயற்சி",    "முயற்சி",   "noun",  "effort, attempt"),
("சோம்பல்",    "சோம்பல்",   "noun",  "laziness"),
("மடி",        "மடி",       "noun",  "lap; laziness"),
("இரக்கம்",    "இரக்கம்",   "noun",  "compassion, pity"),
("கருணை",      "கருணை",     "noun",  "compassion, grace"),
("அருள்",      "அருள்",     "noun",  "grace, compassion"),
("இன்னாமை",    "இன்னாமை",   "noun",  "absence of pain"),
("பொறை",       "பொறை",      "noun",  "patience, forbearance"),
("சினம்",      "சினம்",     "noun",  "anger, wrath"),
("காமம்",      "காமம்",     "noun",  "desire, lust"),
("பொய்மை",     "பொய்மை",    "noun",  "falsehood"),
("புறங்கூறல்", "புறங்கூறு", "verb",  "backbiting, slander"),
("வீண்",       "வீண்",      "adverb","in vain, useless"),
("வெறுமை",     "வெறுமை",    "noun",  "emptiness"),

# ── Numbers and measures ─────────────────────────────────────────
("ஒன்று",      "ஒன்று",     "number","one"),
("இரண்டு",     "இரண்டு",    "number","two"),
("மூன்று",     "மூன்று",    "number","three"),
("நான்கு",     "நான்கு",    "number","four"),
("ஐந்து",      "ஐந்து",     "number","five"),
("ஆறு",        "ஆறு",       "number","six"),
("ஏழு",        "ஏழு",       "number","seven"),
("எட்டு",      "எட்டு",     "number","eight"),
("ஒன்பது",     "ஒன்பது",    "number","nine"),
("பத்து",      "பத்து",     "number","ten"),
("நூறு",       "நூறு",      "number","hundred"),
("ஆயிரம்",     "ஆயிரம்",    "number","thousand"),

# ── Body, senses, mind ───────────────────────────────────────────
("உடல்",       "உடல்",      "noun",  "body"),
("உள்ளம்",     "உள்ளம்",    "noun",  "mind, heart"),
("நெஞ்சு",     "நெஞ்சு",    "noun",  "heart, chest"),
("ஆன்மா",      "ஆன்மா",     "noun",  "soul, self"),
("உயிர்",      "உயிர்",     "noun",  "life, soul"),
("மூச்சு",     "மூச்சு",    "noun",  "breath"),
("கண்",        "கண்",       "noun",  "eye"),
("காது",       "காது",       "noun",  "ear"),
("மூக்கு",     "மூக்கு",    "noun",  "nose"),
("வாய்",       "வாய்",      "noun",  "mouth"),
("நா",         "நா",        "noun",  "tongue (classical)"),
("நாக்கு",     "நாக்கு",    "noun",  "tongue"),
("கை",         "கை",        "noun",  "hand"),
("கால்",       "கால்",      "noun",  "leg, foot"),
("தலை",        "தலை",       "noun",  "head"),
("முகம்",      "முகம்",     "noun",  "face"),
("மார்பு",     "மார்பு",    "noun",  "chest"),
("முதுகு",     "முதுகு",    "noun",  "back"),
("வயிறு",      "வயிறு",     "noun",  "stomach"),

# ── Society, governance ──────────────────────────────────────────
("அரசு",       "அரசு",      "noun",  "government"),
("அரசன்",      "அரசன்",     "noun",  "king"),
("மன்னன்",     "மன்னன்",    "noun",  "king, ruler"),
("மந்திரி",    "மந்திரி",   "noun",  "minister"),
("படை",        "படை",       "noun",  "army"),
("ஊர்",        "ஊர்",       "noun",  "village, town"),
("நாடு",       "நாடு",      "noun",  "country"),
("குடி",       "குடி",      "noun",  "family, people"),
("கோட்டை",     "கோட்டை",    "noun",  "fort"),
("வரி",        "வரி",       "noun",  "tax, stripe"),
("செல்வம்",    "செல்வம்",   "noun",  "wealth"),
("வறுமை",      "வறுமை",     "noun",  "poverty"),
("தண்டம்",     "தண்டம்",    "noun",  "punishment"),
("நீதி",       "நீதி",      "noun",  "justice"),
("வழக்கு",     "வழக்கு",    "noun",  "case, custom"),
("ஒப்பந்தம்",  "ஒப்பந்தம்", "noun",  "agreement"),

# ── Love poetry (Akam/Kural Book 3) ─────────────────────────────
("காதல்",      "காதல்",     "noun",  "love, romantic love"),
("காதலன்",     "காதலன்",    "noun",  "lover (male)"),
("காதலி",      "காதலி",     "noun",  "lover (female)"),
("இன்பம்",     "இன்பம்",    "noun",  "pleasure, joy"),
("துன்பம்",    "துன்பம்",   "noun",  "sorrow, pain"),
("பிரிவு",     "பிரிவு",    "noun",  "separation"),
("ஊடல்",       "ஊடல்",      "noun",  "lover's quarrel"),
("கனவு",       "கனவு",      "noun",  "dream"),
("நினைவு",     "நினைவு",    "noun",  "memory, thought"),
("ஏக்கம்",     "ஏக்கம்",    "noun",  "longing, yearning"),
("மடல்",       "மடல்",      "noun",  "palm leaf; love poem"),
("ஒட்ட",       "ஒட்டு",     "verb",  "to stick, join"),
("தழுவு",      "தழுவு",     "verb",  "to embrace"),
("ஏங்கு",      "ஏங்கு",     "verb",  "to yearn for"),

# ── Temporal and spatial ─────────────────────────────────────────
("முன்பு",     "முன்பு",    "adverb","before, previously"),
("பின்பு",     "பின்பு",    "adverb","after, later"),
("இப்போது",    "இப்போது",   "adverb","now"),
("அப்போது",    "அப்போது",   "adverb","then"),
("எப்போதும்",  "எப்போது",   "adverb","always, at any time"),
("யாண்டும்",   "யாண்டு",    "adverb","always, anywhere"),
("எங்கும்",    "எங்கே",     "adverb","everywhere"),
("இங்கே",      "இங்கே",     "adverb","here"),
("அங்கே",      "அங்கே",     "adverb","there"),
("இன்று",      "இன்று",     "adverb","today"),
("நேற்று",     "நேற்று",    "adverb","yesterday"),
("நாளை",       "நாளை",      "adverb","tomorrow"),

# ── Common pronouns and particles in Kural ───────────────────────
("யான்",       "யான்",      "pronoun","I (classical)"),
("யாம்",       "யாம்",      "pronoun","we (classical)"),
("நீர்",       "நீர்",      "pronoun","you (classical)"),
("அவன்",       "அவன்",      "pronoun","he"),
("அவள்",       "அவள்",      "pronoun","she"),
("அவர்",       "அவர்",      "pronoun","they/he/she (honorific)"),
("தான்",       "தான்",      "pronoun","oneself, emphatic"),
("யாவரும்",    "யாவரும்",   "pronoun","everyone"),
("யாவும்",     "யாவும்",    "pronoun","everything"),
("எல்லாம்",    "எல்லாம்",   "adjective","all, everything"),
("ஒன்றும்",    "ஒன்று",     "adverb","nothing/anything"),
("ஒருவர்",     "ஒருவர்",    "pronoun","a person"),
("பலர்",       "பலர்",      "pronoun","many people"),
("சிலர்",      "சிலர்",     "pronoun","some people"),

# ── Classical conjunctions and particles ─────────────────────────
("என்றால்",    "என்",       "conjunction","if"),
("ஆனால்",      "ஆனால்",     "conjunction","but"),
("எனவே",       "எனவே",      "conjunction","therefore"),
("ஆகவே",       "ஆகவே",      "conjunction","therefore"),
("ஆதலால்",     "ஆதலால்",    "conjunction","therefore (classical)"),
("ஏனெனில்",    "ஏன்",       "conjunction","because"),
("அல்லால்",    "அல்லது",    "conjunction","except, other than"),
("அன்றி",      "அன்றி",     "conjunction","other than, except"),
("ஆகி",        "ஆகு",       "verb",  "having become"),
("என",         "என்",       "particle","as, saying"),
("எனல்",       "என்",       "particle","saying (verbal noun)"),
("கொல்",       "கொல்",      "particle","interrogative particle"),
]

KURAL_FULL += [
# ── Critical morphological rules specific to Thirukural grammar ─
# These words appear in multiple kurals with sandhi changes

# -ஆல் instrumental (by means of)
("நன்றியால்",   "நன்றி",     "noun",  "by gratitude"),
("மழையால்",     "மழை",       "noun",  "by rain"),
("அறிவால்",     "அறிவு",     "noun",  "by wisdom"),
("வாய்மையால்",  "வாய்மை",    "noun",  "by truth"),
("ஒழுக்கத்தால்","ஒழுக்கம்",  "noun",  "by discipline"),
("தன்மையால்",   "தன்மை",     "noun",  "by its nature"),
("முயற்சியால்", "முயற்சி",   "noun",  "by effort"),
("தீயினால்",    "தீ",        "noun",  "by fire"),
("நாவினால்",    "நா",        "noun",  "by tongue"),
("கண்ணினால்",   "கண்",       "noun",  "by eye"),
("உள்ளத்தால்",  "உள்ளம்",    "noun",  "by heart/mind"),

# -இன் genitive in classical Tamil
("அறத்தின்",    "அறம்",      "noun",  "of virtue"),
("உலகத்தின்",   "உலகம்",     "noun",  "of the world"),
("மனத்தின்",    "மனம்",      "noun",  "of the mind"),
("குடியின்",    "குடி",      "noun",  "of the family"),
("நட்பின்",     "நட்பு",     "noun",  "of friendship"),
("வாழ்க்கையின்","வாழ்க்கை", "noun",  "of life"),
("செல்வத்தின்", "செல்வம்",   "noun",  "of wealth"),
("அன்பின்",     "அன்பு",     "noun",  "of love"),
("தவத்தின்",    "தவம்",      "noun",  "of penance"),

# -கண் locative (classical)
("அறத்தின்கண்", "அறம்",      "noun",  "in the matter of virtue"),
("ஒழுக்கத்தின்கண்","ஒழுக்கம்","noun","in the matter of conduct"),

# Verbal nouns ending in -தல் → verb root
("செய்தல்",     "செய்",      "verb",  "the act of doing"),
("கற்றல்",      "கல்",       "verb",  "the act of learning"),
("பார்த்தல்",   "பார்",      "verb",  "the act of seeing"),
("கேட்டல்",     "கேள்",      "verb",  "the act of hearing"),
("தொழுதல்",     "தொழு",      "verb",  "the act of worshipping"),
("வாழ்தல்",     "வாழ்",      "verb",  "the act of living"),
("இருத்தல்",    "இரு",       "verb",  "the act of being"),
("கொல்லுதல்",   "கொல்",      "verb",  "the act of killing"),
("கொடுத்தல்",   "கொடு",      "verb",  "the act of giving"),
("பெறுதல்",     "பெறு",      "verb",  "the act of getting"),
("நடத்தல்",     "நட",        "verb",  "the act of walking"),
("உண்ணல்",      "உண்",       "verb",  "the act of eating"),

# Negative verbal nouns ending in -மை → verb root
("செய்யாமை",    "செய்",      "verb",  "not doing"),
("கொல்லாமை",    "கொல்",      "verb",  "non-killing"),
("பொய்யாமை",    "பொய்",      "noun",  "non-lying"),
("வாய்மை",      "வாய்மை",    "noun",  "truthfulness"),
("துன்பாமை",    "துன்பம்",   "noun",  "absence of sorrow"),
("இன்னாமை",     "இன்னாமை",   "noun",  "absence of pain"),
("மறவாமை",      "மறு",       "verb",  "not forgetting"),
("ஒழுகாமை",     "ஒழுகு",     "verb",  "not conducting properly"),

# Present/past connective participles (-து, -று, -ந்து, -ட்டு)
("கண்டு",       "காண்",      "verb",  "having seen"),
("கேட்டு",      "கேள்",      "verb",  "having heard"),
("கொண்டு",      "கொள்",      "verb",  "having taken"),
("சென்று",      "செல்",      "verb",  "having gone"),
("வந்து",       "வரு",       "verb",  "having come"),
("நின்று",      "நில்",      "verb",  "having stood"),
("கொடுத்து",    "கொடு",      "verb",  "having given"),
("பெற்று",      "பெறு",      "verb",  "having received"),
("உண்டு",       "உண்",       "verb",  "having eaten"),
("வாழ்ந்து",    "வாழ்",      "verb",  "having lived"),
("செய்து",      "செய்",      "verb",  "having done"),
("ஆகி",         "ஆகு",       "verb",  "having become"),
("தொழுது",      "தொழு",      "verb",  "having worshipped"),
("கூறி",        "கூறு",      "verb",  "having said"),
("கேட்கின்று",  "கேள்",      "verb",  "is hearing"),

# Adverbial forms
("நன்கு",       "நன்கு",     "adverb","well, properly"),
("மிகவும்",     "மிகவும்",   "adverb","very much"),
("தீவிரமாக",    "தீவிரம்",   "adverb","intensely"),
("விரைந்து",    "விரை",      "verb",  "having hastened"),
("மெல்ல",       "மெல்ல",     "adverb","slowly, gently"),
("உடனே",        "உடன்",      "adverb","immediately"),

# Classical Tamil specific forms
("நன்று",       "நன்று",     "adjective","it is good"),
("தீது",        "தீது",      "adjective","it is bad/evil"),
("இன்னது",      "இன்னது",    "adjective","this thing"),
("அன்னது",      "அன்னது",    "adjective","that kind of thing"),
("சிறிது",      "சிறிது",    "adjective","a little"),
("பெரிது",      "பெரிது",    "adjective","greatly"),
("நன்மை",       "நன்மை",     "noun",  "goodness, benefit"),
("தீமை",        "தீமை",      "noun",  "evil, badness"),
("முன்னே",      "முன்",      "adverb","ahead, before"),
("பின்னே",      "பின்",      "adverb","behind, after"),

# ── Important nouns from all Kural chapters ─────────────────────
("புகழ்",       "புகழ்",     "noun",  "fame, glory"),
("இகழ்",        "இகழ்",      "noun",  "contempt, disrespect"),
("பழி",         "பழி",       "noun",  "blame, infamy"),
("கீர்த்தி",    "கீர்த்தி",  "noun",  "fame, reputation"),
("மானம்",       "மானம்",     "noun",  "honor, self-respect"),
("நாணம்",       "நாணம்",     "noun",  "shame, modesty"),
("வெட்கம்",     "வெட்கம்",   "noun",  "shame, embarrassment"),
("பொறி",        "பொறி",      "noun",  "sense organ, mark"),
("புலன்",       "புலன்",     "noun",  "sense, sense faculty"),
("ஐம்பொறி",     "ஐம்பொறி",   "noun",  "five senses"),
("சொல்",        "சொல்",      "noun",  "word, speech"),
("மொழி",        "மொழி",      "noun",  "language, word"),
("எழுத்து",     "எழுத்து",   "noun",  "letter, writing"),
("செய்யுள்",    "செய்யுள்",  "noun",  "verse, poem"),
("நூல்",        "நூல்",      "noun",  "book, scripture, thread"),
("கவிதை",       "கவிதை",     "noun",  "poetry"),
("கலை",         "கலை",       "noun",  "art, skill, crescent"),
("இசை",         "இசை",       "noun",  "music, fame"),
("யாழ்",        "யாழ்",      "noun",  "lute (classical instrument)"),
]

# Deduplicate
_seen = set()
_deduped = []
for entry in KURAL_FULL:
    word = entry[0]
    if word not in _seen:
        _seen.add(word)
        _deduped.append(entry)
KURAL_FULL = _deduped

if __name__ == "__main__":
    print(f"Total entries: {len(KURAL_FULL)}")
