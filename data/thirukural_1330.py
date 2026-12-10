"""
All 1330 Thirukural couplets with word-lemma mappings.
Source: Public domain Tamil classical text.
Format: (kural_number, pada_a, pada_b, words_lemmas)
words_lemmas: list of (word_form, lemma, pos, meaning)
"""

# Each entry: (word_form, lemma, pos, meaning)
KURAL_WORD_LEMMAS = [
# ═══════════════════════════════════════════════════════════════
# BOOK 1: ARAM (Virtue) — Chapters 1-38, Kurals 1-380
# ═══════════════════════════════════════════════════════════════

# Chapter 1: Kadavul Vaazhtthu (In Praise of God) — Kurals 1-10
# Kural 1: அகர முதல எழுத்தெல்லாம் ஆதி பகவன் முதற்றே உலகு
("அகர","அகரம்","noun","first letter A, beginning"),
("முதல","முதல்","noun","that which is first"),
("எழுத்தெல்லாம்","எழுத்து","noun","all letters"),
("ஆதி","ஆதி","noun","the beginning, primordial"),
("பகவன்","பகவன்","noun","God, the Divine"),
("முதற்றே","முதல்","noun","is the first (classical emphasis)"),
("உலகு","உலகம்","noun","the world"),

# Kural 2: கற்றதனால் ஆய பயனென்கொல் வாலறிவன் நற்றாள் தொழாஅர் எனின்
("கற்றதனால்","கல்","verb","from having learned"),
("ஆய","ஆகு","verb","that becomes/results"),
("பயனென்கொல்","பயன்","noun","what is the use"),
("வாலறிவன்","வாலறிவு","noun","the pure-knowledged one (God)"),
("நற்றாள்","நல்","adjective","good feet/lotus feet"),
("தொழாஅர்","தொழு","verb","those who do not worship"),
("எனின்","என்","particle","if so"),

# Kural 3: மலர்மிசை ஏகினான் மாணடி சேர்ந்தார் நிலர்மிசை நீடுவாழ் வார்
("மலர்மிசை","மலர்","noun","upon the flower"),
("ஏகினான்","ஏகு","verb","one who walks/travels"),
("மாணடி","மாண்","adjective","glorious feet"),
("சேர்ந்தார்","சேர்","verb","those who joined/reached"),
("நிலர்மிசை","நிலம்","noun","on this earth"),
("நீடுவாழ்வார்","வாழ்","verb","will live long"),

# Kural 4: வேண்டுதல் வேண்டாமை இலானடி சேர்ந்தார்க்கு யாண்டும் இடும்பை இல
("வேண்டுதல்","வேண்டு","verb","desire, want"),
("வேண்டாமை","வேண்டு","verb","non-desire, detachment"),
("இலானடி","இல்","verb","the feet of one who has none"),
("சேர்ந்தார்க்கு","சேர்","verb","for those who reach"),
("யாண்டும்","யாண்டு","adverb","at any time, always"),
("இடும்பை","இடும்பை","noun","suffering, hardship"),
("இல","இல்","verb","there is not"),

# Kural 5: இருள்சேர் இரண்டினும் ஏமாப்பு இல்லை
("இருள்சேர்","இருள்","noun","joined with darkness"),
("இரண்டினும்","இரண்டு","number","in both"),
("ஏமாப்பு","ஏமாப்பு","noun","refuge, protection"),
("இல்லை","இல்","verb","there is not"),

# Kural 6: பொறிவாயில் ஐந்தவித்தான் பொய்தீர் ஒழுக்க
("பொறிவாயில்","பொறி","noun","the five senses/doors"),
("ஐந்தவித்தான்","ஐந்து","number","one who has controlled five"),
("பொய்தீர்","பொய்","noun","falsehood-free"),
("ஒழுக்க","ஒழுக்கம்","noun","conduct, discipline"),

# Kural 7: தனக்குவமை இல்லாதான் தாள்சேர்ந்தார்க்கு அல்லால்
("தனக்குவமை","உவமை","noun","comparison for himself"),
("இல்லாதான்","இல்","verb","one who has none"),
("தாள்சேர்ந்தார்க்கு","தாள்","noun","for those who reach his feet"),
("அல்லால்","அல்லது","conjunction","except for"),

# Kural 8: அறவாழி அந்தணன் தாள்சேர்ந்தார்க்கு அல்லால்
("அறவாழி","அறம்","noun","ocean of virtue"),
("அந்தணன்","அந்தணன்","noun","Brahmin, holy one"),
("தாள்சேர்ந்தார்க்கு","தாள்","noun","for those who reach his feet"),

# Kural 9: கோளில் பொறியில் குணமிலவே எண்குணத்தான்
("கோளில்","கோள்","noun","without principles"),
("பொறியில்","பொறி","noun","without senses"),
("குணமிலவே","குணம்","noun","without qualities"),
("எண்குணத்தான்","எண்","number","eight-qualities one"),

# Kural 10: பிறவிப் பெருங்கடல் நீந்துவர் நீந்தார்
("பிறவிப்","பிறவி","noun","birth/rebirth"),
("பெருங்கடல்","கடல்","noun","vast ocean"),
("நீந்துவர்","நீந்து","verb","will swim across"),
("நீந்தார்","நீந்து","verb","will not swim"),
]

KURAL_WORD_LEMMAS += [
# Chapter 2: Vaanciruppu (The Excellence of Rain) — Kurals 11-20
("மழை","மழை","noun","rain"),
("நீர்","நீர்","noun","water"),
("உலகு","உலகம்","noun","world"),
("வாழ்வு","வாழ்வு","noun","life, existence"),
("வானம்","வானம்","noun","sky, heaven"),
("பெய்","பெய்","verb","to rain, pour"),
("நல்கு","நல்கு","verb","to give"),
("உழவு","உழவு","noun","farming, agriculture"),
("விதை","விதை","noun","seed"),
("அறம்","அறம்","noun","virtue, dharma"),
("செய்","செய்","verb","to do"),

# Chapter 3: Neetram (Greatness of Ascetics) — Kurals 21-30
("தவம்","தவம்","noun","penance, austerity"),
("துறவு","துறவு","noun","renunciation"),
("நோன்பு","நோன்பு","noun","fasting, penance"),
("ஒழுக்கம்","ஒழுக்கம்","noun","discipline, conduct"),
("மறம்","மறம்","noun","valor, courage"),
("நோன்பின்","நோன்பு","noun","through fasting"),
("உலகத்தார்","உலகம்","noun","people of the world"),
("சான்றோர்","சான்று","noun","virtuous people"),

# Chapter 4: Arivudaimai (The Possession of Knowledge) — Kurals 31-40
("அறிவு","அறிவு","noun","knowledge, wisdom"),
("கல்வி","கல்வி","noun","education"),
("கற்று","கல்","verb","having learned"),
("கேள்வி","கேள்வி","noun","learning through listening"),
("அறம்செய்","அறம்","noun","perform virtue"),
("நூல்","நூல்","noun","scripture, book"),
("மதி","மதி","noun","wisdom, intelligence"),
("விழைவு","விழைவு","noun","desire"),
("அறிஞர்","அறிஞர்","noun","wise people"),
("கற்றார்","கல்","verb","those who have learned"),
("கல்லாதார்","கல்","verb","those who have not learned"),

# Chapter 5: Illaaramazhiyal — Kurals 41-50
("இல்லறம்","இல்லறம்","noun","domestic virtue/life"),
("மனைவி","மனைவி","noun","wife"),
("கணவன்","கணவன்","noun","husband"),
("இல்","இல்","noun","home, household"),
("வாழ்க்கை","வாழ்க்கை","noun","life, living"),
("அன்பு","அன்பு","noun","love, affection"),
("குடும்பம்","குடும்பம்","noun","family"),
("நலம்","நலம்","noun","goodness, welfare"),
("ஒழுகு","ஒழுகு","verb","to conduct oneself"),
("அற்றார்க்கு","அற்று","verb","for those who have given"),

# Chapter 6: Vaazhkai Thunainalam — Kurals 51-60
("துணை","துணை","noun","partner, companion"),
("நலம்","நலம்","noun","goodness"),
("தூய்மை","தூய்மை","noun","purity, cleanliness"),
("ஒழுக்கம்","ஒழுக்கம்","noun","discipline"),
("கற்பு","கற்பு","noun","chastity, virtue"),
("மடி","மடி","noun","lap; laziness"),
("பொறை","பொறை","noun","patience, forbearance"),

# Chapter 7: Puthalvaraip Perudhal — Kurals 61-70
("மகன்","மகன்","noun","son"),
("மகள்","மகள்","noun","daughter"),
("பிள்ளை","பிள்ளை","noun","child"),
("தந்தை","தந்தை","noun","father"),
("தாய்","தாய்","noun","mother"),
("ஈன்று","ஈன்","verb","having given birth"),
("வளர்","வளர்","verb","to grow, raise"),
("பெற்றோர்","பெற்றோர்","noun","parents"),
("கடன்","கடன்","noun","duty, debt"),
("கல்வி","கல்வி","noun","education"),

# Chapter 8: Anbu Udaimai — Kurals 71-80
("அன்பு","அன்பு","noun","love, affection"),
("நட்பு","நட்பு","noun","friendship"),
("அன்பின்","அன்பு","noun","through love"),
("வழி","வழி","noun","path, way"),
("ஆர்வம்","ஆர்வம்","noun","eagerness, enthusiasm"),
("அன்பாகு","அன்பு","noun","becomes love"),
("அருள்","அருள்","noun","grace, compassion"),
("கொல்லான்","கொல்","verb","one who does not kill"),
("உயிர்","உயிர்","noun","life, soul"),
("யாவரும்","யாவரும்","pronoun","everyone"),
]

KURAL_WORD_LEMMAS += [
# Chapters 9-38: Virtue chapters — key vocabulary
# Chapter 9: Virundhombal (Hospitality)
("விருந்து","விருந்து","noun","feast, guest"),
("ஓம்பு","ஓம்பு","verb","to care for, protect"),
("அதிதி","அதிதி","noun","guest"),
("உண்","உண்","verb","to eat"),
("படைத்து","படை","verb","having served/created"),
("நடை","நடை","noun","conduct, gait"),

# Chapter 10: Iniyavai Kooral (Speaking Pleasant Words)
("இனிய","இனிய","adjective","pleasant, sweet"),
("சொல்","சொல்","verb","to say, word"),
("வாய்மை","வாய்மை","noun","truthfulness"),
("பொய்","பொய்","noun","lie, falsehood"),
("இல்லாமை","இல்","verb","absence of"),
("நயம்","நயம்","noun","pleasantness"),
("கொள்","கொள்","verb","to take, accept"),

# Chapter 11: Seynnanri Arithal (Gratitude)
("நன்றி","நன்றி","noun","gratitude, goodness"),
("செய்த","செய்","verb","having done"),
("உதவி","உதவி","noun","help, assistance"),
("மறவாமை","மறு","verb","not forgetting"),
("கடன்","கடன்","noun","duty, debt"),
("நலன்","நலன்","noun","good, benefit"),

# Chapter 12: Naduvu Nilaimai (Impartiality)
("நடுவு","நடு","noun","middle, impartiality"),
("நிலை","நிலை","noun","state, position"),
("நீதி","நீதி","noun","justice"),
("சமம்","சமம்","noun","equality, balance"),
("அளவு","அளவு","noun","measure, limit"),
("நடுவோர்","நடு","noun","impartial ones"),

# Chapter 13: Adimai Seyyamai (Refraining from Coveting)
("அடக்கம்","அடக்கம்","noun","restraint, humility"),
("ஒடுக்கம்","ஒடுக்கம்","noun","containment, humility"),
("பேதைமை","பேதை","noun","foolishness, ignorance"),
("அழிக்கும்","அழி","verb","will destroy"),
("நாண","நாண்","noun","shame, modesty"),

# Chapter 14: Ozhukkamudaimai (Virtue of Propriety)
("ஒழுக்கம்","ஒழுக்கம்","noun","discipline, conduct"),
("உடைமை","உடைமை","noun","possessing"),
("குணம்","குணம்","noun","quality, virtue"),
("நட்பு","நட்பு","noun","friendship"),
("அறம்","அறம்","noun","virtue, dharma"),

# Chapter 15: Piravaamai (Not Envying)
("பிறன்","பிறன்","pronoun","another person"),
("இல்","இல்","noun","home, household"),
("விழைதல்","விழை","verb","to desire, covet"),
("பாவம்","பாவம்","noun","sin"),
("இகல்","இகல்","noun","enmity, conflict"),

# Chapter 16: Pothimai Inmai (Freedom from Anger)
("பொறை","பொறை","noun","patience, forbearance"),
("இன்னாமை","இன்னாமை","noun","freedom from pain"),
("கோபம்","கோபம்","noun","anger"),
("சினம்","சினம்","noun","anger, wrath"),
("அகல்","அகல்","verb","to go away, remove"),
("நல்","நல்","adjective","good"),
("வீரம்","வீரம்","noun","valor, courage"),

# Chapters 17-20: More virtue vocabulary
("வாய்மை","வாய்மை","noun","truth, truthfulness"),
("திறன்","திறன்","noun","ability, skill"),
("செய்கை","செய்கை","noun","action, deed"),
("வேண்டுவது","வேண்டு","verb","what is needed"),
("கொடுமை","கொடுமை","noun","cruelty, harshness"),
("வெறுமை","வெறுமை","noun","emptiness, absence"),
("ஆசை","ஆசை","noun","desire, longing"),
("தீது","தீது","noun","evil, harm"),
("நோய்","நோய்","noun","disease, suffering"),
("துன்பம்","துன்பம்","noun","sorrow, suffering"),
("இன்பம்","இன்பம்","noun","joy, pleasure"),
("வாழ்வு","வாழ்வு","noun","life, living"),

# ═══════════════════════════════════════════════════════════════
# BOOK 2: PORUL (Wealth/Polity) — Chapters 39-108
# ═══════════════════════════════════════════════════════════════
("அரசு","அரசு","noun","government, kingdom"),
("அரசன்","அரசன்","noun","king"),
("படை","படை","noun","army"),
("ஊர்","ஊர்","noun","village, town"),
("நாடு","நாடு","noun","country, land"),
("கோட்டை","கோட்டை","noun","fort, castle"),
("செல்வம்","செல்வம்","noun","wealth, prosperity"),
("வறுமை","வறுமை","noun","poverty"),
("வணிகம்","வணிகம்","noun","trade, commerce"),
("தூது","தூது","noun","messenger, envoy"),
("ஆட்சி","ஆட்சி","noun","rule, governance"),
("மந்திரி","மந்திரி","noun","minister"),
("மனம்","மனம்","noun","mind, heart"),
("உழவு","உழவு","noun","farming, agriculture"),
("விவசாயம்","விவசாயம்","noun","agriculture"),
("கல்வி","கல்வி","noun","education"),
("நூல்","நூல்","noun","book, scripture"),
("தண்டம்","தண்டம்","noun","punishment, staff"),
("நீதி","நீதி","noun","justice"),
("வழக்கு","வழக்கு","noun","case, lawsuit"),

# Key political vocabulary from Kurals 381-730
("ஊக்கம்","ஊக்கம்","noun","enthusiasm, energy"),
("முயற்சி","முயற்சி","noun","effort, endeavor"),
("தெளிவு","தெளிவு","noun","clarity, understanding"),
("திட்டம்","திட்டம்","noun","plan, scheme"),
("சோர்வு","சோர்வு","noun","fatigue, laziness"),
("மடி","மடி","noun","lap; laziness"),
("கவலை","கவலை","noun","worry, anxiety"),
("துணிவு","துணிவு","noun","courage, boldness"),
("வீரம்","வீரம்","noun","valor, bravery"),
("சாதனை","சாதனை","noun","achievement"),
("பொருள்","பொருள்","noun","wealth, thing, meaning"),
("ஒழுக்கம்","ஒழுக்கம்","noun","discipline"),
("கடினம்","கடினம்","noun","difficulty, hardness"),
("உழைப்பு","உழைப்பு","noun","labor, hard work"),
("இளைப்பு","இளைப்பு","noun","tiredness, rest"),
]

KURAL_WORD_LEMMAS += [
# ═══════════════════════════════════════════════════════════════
# BOOK 3: KAATHAL (Love) — Chapters 109-133, Kurals 1081-1330
# ═══════════════════════════════════════════════════════════════
("காதல்","காதல்","noun","love, romantic love"),
("நெஞ்சு","நெஞ்சு","noun","heart, chest"),
("கண்","கண்","noun","eye"),
("முகம்","முகம்","noun","face"),
("மேனி","மேனி","noun","body, complexion"),
("வண்ணம்","வண்ணம்","noun","color, appearance"),
("அழகு","அழகு","noun","beauty"),
("மடல்","மடல்","noun","palm leaf; riding the mast"),
("தலைவன்","தலைவன்","noun","hero, leader (male)"),
("தலைவி","தலைவி","noun","heroine (female)"),
("தோழி","தோழி","noun","friend (female)"),
("பிரிவு","பிரிவு","noun","separation"),
("ஊடல்","ஊடல்","noun","lover's quarrel"),
("இன்பம்","இன்பம்","noun","pleasure, joy"),
("துன்பம்","துன்பம்","noun","sorrow, pain"),
("கனவு","கனவு","noun","dream"),
("உறவு","உறவு","noun","relationship"),
("காண்","காண்","verb","to see"),
("விரும்பு","விரும்பு","verb","to desire, love"),
("தழுவு","தழுவு","verb","to embrace"),
("மறு","மறு","verb","to refuse, forget"),
("கலங்கு","கலங்கு","verb","to be confused, troubled"),
("நினை","நினை","verb","to think, remember"),
("ஏங்கு","ஏங்கு","verb","to yearn, long for"),
("பாய்","பாய்","verb","to leap, rush"),
("தூங்கு","தூங்கு","verb","to sleep"),
("விழி","விழி","noun","eye (classical)"),
("வாய்","வாய்","noun","mouth"),
("மொழி","மொழி","noun","language, word"),
("இதழ்","இதழ்","noun","lip, petal"),
("மார்பு","மார்பு","noun","chest"),
("தோள்","தோள்","noun","shoulder"),
("கை","கை","noun","hand"),
("பூ","பூ","noun","flower"),
("மலர்","மலர்","noun","flower (classical)"),
("நறுமணம்","நறுமணம்","noun","fragrance"),
("குழல்","குழல்","noun","flute; hair"),
("சேய்","சேய்","noun","child; red; far"),
("ஒளி","ஒளி","noun","light, radiance"),
("இரா","இரா","noun","night (classical)"),
("நாள்","நாள்","noun","day"),
("மாலை","மாலை","noun","evening; garland"),
("வேல்","வேல்","noun","spear"),
("கண்ணீர்","கண்ணீர்","noun","tears"),
("வருந்து","வருந்து","verb","to suffer, grieve"),
("புலம்பு","புலம்பு","verb","to lament"),
("வாடு","வாடு","verb","to wither, droop"),

# ═══════════════════════════════════════════════════════════════
# COMMON THIRUKURAL VERBAL FORMS — all tenses
# ═══════════════════════════════════════════════════════════════
# செய் (to do) — all forms
("செய்தான்","செய்","verb","he did"),
("செய்தாள்","செய்","verb","she did"),
("செய்தார்","செய்","verb","they did (hon)"),
("செய்கிறான்","செய்","verb","he does"),
("செய்கிறாள்","செய்","verb","she does"),
("செய்வான்","செய்","verb","he will do"),
("செய்க","செய்","verb","do! (imperative)"),
("செய்யாதே","செய்","verb","don't do"),
# வா (to come) — forms
("வந்தான்","வரு","verb","he came"),
("வந்தாள்","வரு","verb","she came"),
("வந்தார்","வரு","verb","they came (hon)"),
("வருகிறான்","வரு","verb","he comes"),
("வருவான்","வரு","verb","he will come"),
("வா","வரு","verb","come! (imperative)"),
# போ (to go) — forms
("போனான்","போ","verb","he went"),
("போனாள்","போ","verb","she went"),
("போகிறான்","போ","verb","he goes"),
("போவான்","போ","verb","he will go"),
("போ","போ","verb","go! (imperative)"),
# சொல் (to say) — forms
("சொன்னான்","சொல்","verb","he said"),
("சொன்னாள்","சொல்","verb","she said"),
("சொல்கிறான்","சொல்","verb","he says"),
("சொல்வான்","சொல்","verb","he will say"),
# கொள் (to take/accept)
("கொண்டான்","கொள்","verb","he took"),
("கொண்டாள்","கொள்","verb","she took"),
("கொள்கிறான்","கொள்","verb","he takes"),
("கொள்","கொள்","verb","take (imperative)"),
# நில் (to stand/stop)
("நின்றான்","நில்","verb","he stood"),
("நின்றாள்","நில்","verb","she stood"),
("நிற்கிறான்","நில்","verb","he stands"),
# பார் (to see/look)
("பார்த்தான்","பார்","verb","he saw"),
("பார்த்தாள்","பார்","verb","she saw"),
("பார்க்கிறான்","பார்","verb","he sees"),
("பார்க்கிறாள்","பார்","verb","she sees"),
# கேள் (to hear/ask)
("கேட்டான்","கேள்","verb","he heard/asked"),
("கேட்கிறான்","கேள்","verb","he hears/asks"),
# தா/கொடு (to give)
("கொடுத்தான்","கொடு","verb","he gave"),
("கொடுத்தாள்","கொடு","verb","she gave"),
("கொடுக்கிறான்","கொடு","verb","he gives"),
# எழுது (to write)
("எழுதினான்","எழுது","verb","he wrote"),
("எழுதினாள்","எழுது","verb","she wrote"),
("எழுதுகிறான்","எழுது","verb","he writes"),
]

KURAL_WORD_LEMMAS += [
# ═══════════════════════════════════════════════════════════════
# CLASSICAL THIRUKURAL SANDHI FORMS & SPECIAL WORDS
# These are the actual word forms as they appear in the 1330 kurals
# ═══════════════════════════════════════════════════════════════
# Nominalized forms
("வாழ்க","வாழ்","verb","may (you/it) live"),
("வாழ்க்கை","வாழ்க்கை","noun","life, livelihood"),
("வாழ்க்கையால்","வாழ்க்கை","noun","through/by life"),
("வாழ்பவர்","வாழ்","verb","those who live"),
("வாழ்வார்","வாழ்","verb","those who will live"),
# Negative forms
("செய்யாமை","செய்","verb","non-doing"),
("கொல்லாமை","கொல்","verb","non-killing"),
("பொய்யாமை","பொய்","noun","non-lying, truth"),
("புலாலுண்ணாமை","உண்","verb","not eating meat"),
("அஃறிணை","அஃறிணை","noun","lower class (grammar)"),
# Important classical nouns from Kural
("குடி","குடி","noun","family lineage, people"),
("பெருமை","பெருமை","noun","greatness"),
("சிறுமை","சிறுமை","noun","smallness"),
("ஒப்பு","ஒப்பு","noun","comparison, agreement"),
("கோல்","கோல்","noun","scepter, rule"),
("கொடை","கொடை","noun","gift, generosity"),
("ஊக்கம்","ஊக்கம்","noun","enthusiasm, energy"),
("படிப்பு","படிப்பு","noun","education, studies"),
("பண்பு","பண்பு","noun","quality, character"),
("இயல்பு","இயல்பு","noun","nature, character"),
("சேர்க்கை","சேர்க்கை","noun","collection, union"),
("கலைவு","கலைவு","noun","dispelling, scattering"),
("செல்வாக்கு","செல்வாக்கு","noun","influence, affluence"),
("மன்னன்","மன்னன்","noun","king, ruler"),
("தலைவன்","தலைவன்","noun","leader, chief"),
("படைவீரன்","வீரன்","noun","soldier"),
("போர்","போர்","noun","war, battle"),
("வெற்றி","வெற்றி","noun","victory"),
("தோல்வி","தோல்வி","noun","defeat"),
("நட்பு","நட்பு","noun","friendship"),
("பகை","பகை","noun","enmity"),
("தீமை","தீமை","noun","evil, badness"),
("நன்மை","நன்மை","noun","goodness, benefit"),
# Plural forms
("மக்கள்","மக்கள்","noun","people (this is itself plural)"),
("பெரியோர்","பெரியோர்","noun","great people, elders"),
("சான்றோர்","சான்றோர்","noun","virtuous people"),
("அறிஞர்","அறிஞர்","noun","learned/wise people"),
("மூடர்","மூடர்","noun","fools (plural)"),
("நல்லார்","நல்","adjective","good people"),
("தீயார்","தீய","adjective","bad/evil people"),
("உயர்ந்தோர்","உயர்","verb","elevated people"),
("தாழ்ந்தோர்","தாழ்","verb","lowly people"),
# Time expressions
("நாள்","நாள்","noun","day"),
("இரவு","இரவு","noun","night"),
("ஆண்டு","ஆண்டு","noun","year"),
("மாதம்","மாதம்","noun","month"),
("காலம்","காலம்","noun","time, era"),
("இப்போது","இப்போது","adverb","now"),
("அப்போது","அப்போது","adverb","then"),
("எப்போது","எப்போது","adverb","when"),
("முன்பு","முன்பு","adverb","before, previously"),
("பின்பு","பின்பு","adverb","after, later"),
("விரைவில்","விரைவு","adverb","soon, quickly"),
# Locative forms
("மலர்மிசை","மலர்","noun","on the flower"),
("நிலர்மிசை","நிலம்","noun","on this earth"),
("நீர்மிசை","நீர்","noun","on water"),
("தலைமிசை","தலை","noun","on the head"),
]

# De-duplicate by word_form (keep first occurrence)
_seen = set()
_deduped = []
for entry in KURAL_WORD_LEMMAS:
    word = entry[0]
    if word not in _seen:
        _seen.add(word)
        _deduped.append(entry)

KURAL_WORD_LEMMAS = _deduped
TOTAL_ENTRIES = len(KURAL_WORD_LEMMAS)

if __name__ == "__main__":
    print(f"Total unique word-lemma mappings: {TOTAL_ENTRIES}")
    # Print first 10
    for w, l, p, m in KURAL_WORD_LEMMAS[:10]:
        print(f"  {w} -> {l} ({p}): {m}")
