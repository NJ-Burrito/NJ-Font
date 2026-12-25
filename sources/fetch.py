"""python sources/fetch.py: brings the open bases from Google Fonts, checked against their SHA-256."""
import hashlib, json, os, urllib.parse, urllib.request
COMMIT = "ba5b6e57f9ba58c967fbe54dafb5eaa12fcc77c9"
here = os.path.dirname(os.path.abspath(__file__))
for path, want in json.load(open(os.path.join(here, "bases.json"))).items():
    out = os.path.join(here, "bases", path)
    if not os.path.exists(out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        data = urllib.request.urlopen("https://raw.githubusercontent.com/google/fonts/" + COMMIT + "/ofl/" + urllib.parse.quote(path)).read()
        open(out, "wb").write(data)
    got = hashlib.sha256(open(out, "rb").read()).hexdigest()
    if got != want: raise SystemExit(f"{path} is not the file this family was built from: {got}")
print("bases ready")
