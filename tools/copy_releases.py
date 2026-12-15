"""Copy releases (and their files) from the old repos into this one, tags prefixed by brand.
Runs on GitHub (Actions -> Migrate releases). Safe to re-run: a release already copied only gets the files that are
new or changed (same name, different size) in the source; nothing is deleted from the source.

SOURCES (optional): "repo=prefix repo=prefix", default the two code repos. ONLY_TAGS (optional): source tags to copy.
Public source repos are read with this repo's own token; a private one (lifeofp-videos) needs MIGRATION_READ_TOKEN."""
import json, os, sys, urllib.request, urllib.parse
DST = os.environ["GITHUB_REPOSITORY"]
DST_TOKEN = os.environ["GITHUB_TOKEN"]
SRC_TOKEN = os.environ.get("MIGRATION_READ_TOKEN") or DST_TOKEN
SOURCES = dict(s.split("=", 1) for s in (os.environ.get("SOURCES") or "lifeofp-videos=lop curiousminds-puzzles.=cm").split())
ONLY = set((os.environ.get("ONLY_TAGS") or "").split())

def call(url, token, method="GET", data=None, ctype="application/json", accept="application/vnd.github+json", raw=False):
    req = urllib.request.Request(url, data=data, method=method, headers={"Authorization": f"Bearer {token}", "Accept": accept, "Content-Type": ctype})
    with urllib.request.urlopen(req) as r:
        b = r.read()
        return b if raw else (json.loads(b) if b else None)

def releases(repo, token):
    out, page = [], 1
    while True:
        batch = call(f"https://api.github.com/repos/{repo}/releases?per_page=100&page={page}", token)
        out += batch
        if len(batch) < 100: return out
        page += 1

have = {r["tag_name"]: r for r in releases(DST, DST_TOKEN)}
fails = copied = 0
for repo, prefix in SOURCES.items():
    seen = {}
    try:
        src = releases(f"varunssit-sudo/{urllib.parse.quote(repo)}", SRC_TOKEN)
    except Exception as e:
        print(f"FAIL cannot read {repo}: {e} (private repo: add MIGRATION_READ_TOKEN)"); fails += 1; continue
    for rel in src:  # same order as the 8 Dec copy, so duplicate (draft) tags keep their -2 suffix
        t = rel["tag_name"]; seen[t] = seen.get(t, 0) + 1
        if ONLY and t not in ONLY: continue
        nt = f"{prefix}-{t}" + (f"-{seen[t]}" if seen[t] > 1 else "")
        new = have.get(nt)
        if not new:
            new = call(f"https://api.github.com/repos/{DST}/releases", DST_TOKEN, "POST", json.dumps({
                "tag_name": nt, "target_commitish": "main", "name": rel["name"] or t, "prerelease": rel["prerelease"],
                "body": f"Copied from {repo} release {t}.\n\n{rel.get('body') or ''}"}).encode())
            new["assets"] = []
        old = {a["name"]: a for a in new.get("assets", [])}
        for a in rel["assets"]:
            o = old.get(a["name"])
            if o and o["size"] == a["size"]: continue
            try:
                blob = call(a["url"], SRC_TOKEN, accept="application/octet-stream", raw=True)
                if o: call(f"https://api.github.com/repos/{DST}/releases/assets/{o['id']}", DST_TOKEN, "DELETE")
                call(f"https://uploads.github.com/repos/{DST}/releases/{new['id']}/assets?name={urllib.parse.quote(a['name'])}",
                     DST_TOKEN, "POST", blob, ctype=a["content_type"] or "application/octet-stream", raw=True)
                copied += 1; print("  up", nt, a["name"], "(replaced)" if o else "")
            except Exception as e:
                fails += 1; print("FAIL", nt, a["name"], e)
        print("ok", nt)
print(f"copied {copied} files, {fails} failures")
sys.exit(1 if fails else 0)
