"""
Extract lexicon entries from tamilmorph (ThamizhiMorph) package.
Reports exact entry count and saves to /tmp/tamilmorph_lexicon.txt
"""
import sys, os, unicodedata

# Find the installed package location
import tamilmorph
pkg_dir = os.path.dirname(tamilmorph.__file__)
print(f"Package location: {pkg_dir}")
print(f"Files in package:")
for f in sorted(os.listdir(pkg_dir)):
    size = os.path.getsize(os.path.join(pkg_dir, f))
    print(f"  {f}  ({size} bytes)")

# Look for lexicon files (.lexc, .txt, .tsv, .csv, .dix)
lexicon_files = []
for root, dirs, files in os.walk(pkg_dir):
    for f in files:
        if any(f.endswith(ext) for ext in ['.lexc', '.txt', '.tsv', '.csv', '.dix', '.lex']):
            lexicon_files.append(os.path.join(root, f))

print(f"\nLexicon-like files found:")
for lf in lexicon_files:
    print(f"  {lf}  ({os.path.getsize(lf)} bytes)")

# Try using the tamilmorph API directly
print("\n--- Exploring tamilmorph API ---")
print(f"Module attributes: {[x for x in dir(tamilmorph) if not x.startswith('_')]}")

# Try to call analyze on a known word to understand output format
try:
    result = tamilmorph.analyze('மரங்கள்')
    print(f"analyze('மரங்கள்'): {result}")
except Exception as e:
    print(f"analyze error: {e}")

try:
    result = tamilmorph.analyse('மரங்கள்')
    print(f"analyse('மரங்கள்'): {result}")
except Exception as e:
    print(f"analyse error: {e}")

# Inspect all submodules
import importlib, pkgutil
for importer, modname, ispkg in pkgutil.iter_modules(tamilmorph.__path__):
    print(f"\nSubmodule: {modname}")
    try:
        mod = importlib.import_module(f"tamilmorph.{modname}")
        attrs = [x for x in dir(mod) if not x.startswith('_')]
        print(f"  Attributes: {attrs[:20]}")
    except Exception as e:
        print(f"  Error: {e}")

# Read lexicon files directly
entries = set()
for lf in lexicon_files:
    try:
        with open(lf, 'r', encoding='utf-8') as f:
            content = f.read()
        lines = content.splitlines()
        print(f"\n{lf}: {len(lines)} lines, first 10:")
        for line in lines[:10]:
            print(f"  {repr(line)}")
    except Exception as e:
        print(f"  Error reading {lf}: {e}")
