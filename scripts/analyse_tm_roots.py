"""
Analyse ThamizhiMorph tm_unique_nouns + tm_unique_verbs.
Report:
  1. How many entries pass a strict root filter vs fail it
  2. What specific check catches inflected forms
  3. Whether the files can be partially salvaged
"""
import sys, os, re, unicodedata
sys.path.insert(0, '/app')

FILES = [
    ("/tmp/lexicons/tm_unique_nouns.txt", "noun"),
    ("/tmp/lexicons/tm_unique_verbs.txt", "verb"),
]

# ── The actual validation checks ────────────────────────────────
# Each check has a name, a test function, and a description.

def nfc(w): return unicodedata.normalize("NFC", w)

def is_tamil(w): return any('\u0b80' <= c <= '\u0bff' for c in w)

def too_short(w): return len(w) < 2

def too_long(w): return len(w) > 20   # roots rarely exceed 20 unicode chars

def has_space(w): return ' ' in w or '\t' in w

def has_punctuation(w):
    return any(c in w for c in ".,;:!?()[]{}\"'`@#$%^&*+=|\\/<>~")

# Inflectional suffixes that mean the word is NOT a root
CASE_SUFFIXES = [
    "கள்","கள","யை","ஐ","க்கு","உக்கு","வுக்கு",
    "தில்","யில்","இல்","ட்டில்",
    "லிருந்து","திலிருந்து","யிலிருந்து","இலிருந்து",
    "யினால்","இனால்","தினால்","தால்","யால்","ஆல்",
    "தின்","யின்","உடன்","யோடு","ஓடு",
    "க்காக","யாக","திற்கு","யிற்கு",
]
TENSE_SUFFIXES = [
    "கிறான்","கிறாள்","கிறார்","கிறேன்","கிறோம்","கிறது","கிறார்கள்",
    "கின்றான்","கின்றாள்","கின்றார்","கின்றது",
    "த்தான்","த்தாள்","த்தார்","த்தேன்","த்தோம்","த்தது","த்தனர்",
    "ட்டான்","ட்டாள்","ட்டார்","ட்டேன்","ட்டோம்",
    "ந்தான்","ந்தாள்","ந்தார்","ந்தேன்","ந்தோம்","ந்தது",
    "ினான்","ினாள்","ினார்","ினேன்","ினோம்",
    "வான்","வாள்","வார்","வேன்","வோம்",
    "ப்பான்","ப்பாள்","ப்பார்",
    "வில்லை","மாட்டான்","மாட்டாள்","மாட்டார்",
]
DERIV_SUFFIXES = [
    "தவர்கள்","ந்தவர்கள்","யவர்கள்","ட்டவர்கள்",
    "வது","பது","தல்","கை","தற்கு",
    "ஆமை","ஆமல்","ஆத","என்று","என்றால்","என்றாலும்",
    "கொண்டிருக்கிறான்","கொண்டிருந்தான்","விட்டான்","விட்டால்",
    "யிருக்கிறான்","யிருந்தான்","காவிட்டால்",
]
ALL_INFLECTION = CASE_SUFFIXES + TENSE_SUFFIXES + DERIV_SUFFIXES

def has_inflection_suffix(w):
    """Returns the matched suffix if word ends in an inflectional suffix, else None."""
    for suf in ALL_INFLECTION:
        if w.endswith(suf) and len(w) > len(suf) + 1:
            return suf
    return None

def check_word(raw_word):
    """
    Returns (status, reason) where status is 'pass' or 'reject'.
    """
    word = raw_word.strip()
    if not word:
        return 'reject', 'empty'
    word = nfc(word)
    if not is_tamil(word):
        return 'reject', 'not_tamil'
    if too_short(word):
        return 'reject', 'too_short'
    if too_long(word):
        return 'reject', 'too_long'
    if has_space(word):
        return 'reject', 'has_space'
    if has_punctuation(word):
        return 'reject', 'has_punctuation'
    suf = has_inflection_suffix(word)
    if suf:
        return 'reject', f'inflection:{suf}'
    return 'pass', None

# ── Run analysis ─────────────────────────────────────────────────
total_lines = 0
total_pass = 0
total_reject = 0
reject_reasons = {}
sample_pass = []
sample_reject_by_type = {}

for filepath, pos in FILES:
    if not os.path.exists(filepath):
        print(f"MISSING: {filepath}")
        continue
    
    with open(filepath, encoding='utf-8', errors='replace') as f:
        lines = [l.strip() for l in f if l.strip() and not l.startswith('#')]
    
    file_pass = file_reject = 0
    for word in lines:
        total_lines += 1
        status, reason = check_word(word)
        if status == 'pass':
            file_pass += 1
            total_pass += 1
            if len(sample_pass) < 30:
                sample_pass.append((word, pos))
        else:
            file_reject += 1
            total_reject += 1
            # Group by reason category
            cat = reason.split(':')[0]
            reject_reasons[reason] = reject_reasons.get(reason, 0) + 1
            if cat not in sample_reject_by_type:
                sample_reject_by_type[cat] = []
            if len(sample_reject_by_type[cat]) < 5:
                sample_reject_by_type[cat].append(word)
    
    print(f"\n{os.path.basename(filepath)} ({pos}):")
    print(f"  Total lines: {len(lines)}")
    print(f"  PASS (potential roots): {file_pass} ({100*file_pass//len(lines)}%)")
    print(f"  REJECT (inflected/invalid): {file_reject} ({100*file_reject//len(lines)}%)")

print(f"\n{'='*60}")
print(f"COMBINED TOTALS")
print(f"{'='*60}")
print(f"Total entries analysed: {total_lines}")
print(f"PASS (salvageable roots): {total_pass} ({100*total_pass//total_lines}%)")
print(f"REJECT: {total_reject} ({100*total_reject//total_lines}%)")

print(f"\nREJECTION REASONS (top causes):")
sorted_reasons = sorted(reject_reasons.items(), key=lambda x: -x[1])
for reason, count in sorted_reasons[:20]:
    pct = 100 * count // total_lines
    print(f"  {reason:40} {count:6}  ({pct}%)")

print(f"\nSAMPLE REJECTED entries by type:")
for rtype, samples in list(sample_reject_by_type.items())[:8]:
    print(f"  [{rtype}]: {', '.join(samples[:5])}")

print(f"\nSAMPLE PASSED entries (first 30 potential roots):")
for w, pos in sample_pass[:30]:
    print(f"  {w} ({pos})")

# Write passed entries to file
out = "/tmp/tm_salvageable.txt"
with open(out, "w", encoding="utf-8") as f:
    for filepath, pos in FILES:
        if not os.path.exists(filepath):
            continue
        with open(filepath, encoding='utf-8', errors='replace') as inf:
            for line in inf:
                word = line.strip()
                if not word or word.startswith('#'):
                    continue
                status, _ = check_word(word)
                if status == 'pass':
                    f.write(f"{nfc(word)}\t{pos}\n")

print(f"\nSalvageable roots written to {out}")
import subprocess
r = subprocess.run(['wc', '-l', out], capture_output=True, text=True)
print(f"Line count: {r.stdout.strip()}")
