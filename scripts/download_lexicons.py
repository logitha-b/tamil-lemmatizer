"""Download Tamil lexicon files from thamizhi-morph and apertium-tam repos."""
import urllib.request, os, sys

BASE = "https://raw.githubusercontent.com"
OUT = "/tmp/lexicons"
os.makedirs(OUT, exist_ok=True)

FILES = [
    # ThamizhiMorph unique word lists (clean root forms)
    ("sarves/thamizhi-morph/master/Lexicons/Unique-word-list/Unique-nouns",    f"{OUT}/tm_unique_nouns.txt"),
    ("sarves/thamizhi-morph/master/Lexicons/Unique-word-list/Unique-verbs",    f"{OUT}/tm_unique_verbs.txt"),
    # ThamizhiMorph other noun lists
    ("sarves/thamizhi-morph/master/Lexicons/Nouns-AUKBC",                       f"{OUT}/tm_nouns_aukbc.txt"),
    ("sarves/thamizhi-morph/master/Lexicons/Nouns-Open-Tamil-by Muthu Annamalai",f"{OUT}/tm_nouns_opentamil.txt"),
    ("sarves/thamizhi-morph/master/Lexicons/Nouns-animals",                    f"{OUT}/tm_nouns_animals.txt"),
    ("sarves/thamizhi-morph/master/Lexicons/Nouns-birds",                      f"{OUT}/tm_nouns_birds.txt"),
    ("sarves/thamizhi-morph/master/Lexicons/Nouns-flowers",                    f"{OUT}/tm_nouns_flowers.txt"),
    ("sarves/thamizhi-morph/master/Lexicons/Nouns-trees",                      f"{OUT}/tm_nouns_trees.txt"),
    # Apertium Tamil lexc file
    ("apertium/apertium-tam/master/apertium-tam.tam.lexc",                     f"{OUT}/apertium_tam.lexc"),
]

for path, dest in FILES:
    url = f"{BASE}/{path}"
    print(f"Downloading {os.path.basename(dest)}...", end=" ", flush=True)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            data = r.read()
        with open(dest, "wb") as f:
            f.write(data)
        lines = data.decode("utf-8", errors="replace").count("\n")
        print(f"OK — {len(data)} bytes, ~{lines} lines")
    except Exception as e:
        print(f"FAILED: {e}")

print("\n=== Downloaded files ===")
for _, dest in FILES:
    if os.path.exists(dest):
        size = os.path.getsize(dest)
        with open(dest, "r", encoding="utf-8", errors="replace") as f:
            lines = sum(1 for _ in f)
        print(f"  {os.path.basename(dest)}: {size} bytes, {lines} lines")
