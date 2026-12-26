"""python sources/fetch.py: brings the open bases from Google Fonts, checked against their SHA-256."""
import hashlib, json, os, time, urllib.error, urllib.parse, urllib.request
COMMIT = "ba5b6e57f9ba58c967fbe54dafb5eaa12fcc77c9"
here = os.path.dirname(os.path.abspath(__file__))
for path, want in json.load(open(os.path.join(here, "bases.json"))).items():
    out = os.path.join(here, "bases", path)
    if not os.path.exists(out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        for wait in (5, 20, 60, 0):  # the server is busy now and then
            try: data = urllib.request.urlopen("https://raw.githubusercontent.com/google/fonts/" + COMMIT + "/ofl/" + urllib.parse.quote(path)).read(); break
            except urllib.error.URLError:
                if not wait: raise
                time.sleep(wait)
        open(out, "wb").write(data)
    got = hashlib.sha256(open(out, "rb").read()).hexdigest()
    if got != want: raise SystemExit(f"{path} is not the file this family was built from: {got}")
print("bases ready")
