"""Get list of files in thamizhi-morph and apertium-tam repos."""
import urllib.request, json

def get_tree(owner, repo, branch="master"):
    url = f"https://api.github.com/repos/{owner}/{repo}/git/trees/{branch}?recursive=1"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            data = json.loads(r.read())
        return [x["path"] for x in data.get("tree", []) if x["type"] == "blob"]
    except Exception as e:
        return [f"ERROR: {e}"]

print("=== sarves/thamizhi-morph ===")
files = get_tree("sarves", "thamizhi-morph")
for f in sorted(files):
    print(f"  {f}")

print("\n=== apertium/apertium-tam ===")
files2 = get_tree("apertium", "apertium-tam")
for f in sorted(files2):
    print(f"  {f}")
