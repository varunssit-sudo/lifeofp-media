"""Copy every release (and its files) from the old repos into this one, tags prefixed by brand.
Runs on GitHub (Actions → Migrate releases). Safe to re-run: releases already copied are skipped."""
import json, os, sys, urllib.request, urllib.parse
DST = os.environ["GITHUB_REPOSITORY"]
SRC_TOKEN, DST_TOKEN = os.environ["MIGRATION_READ_TOKEN"], os.environ["GITHUB_TOKEN"]
SOURCES = {"lifeofp-videos": "lop", "curiousminds-puzzles.": "cm", "lifeofp-media": "media", "lifeofp-worksheets": "ws"}

def call(url, token, method="GET", data=None, ctype="application/json", accept="application/vnd.github+json", raw=False):
    req = urllib.request.Request(url, data=data, method=method, headers={"Authorization": f"Bearer {token}", "Accept": accept, "Content-Type": ctype})
    with urllib.request.urlopen(req) as r:
        b = r.read()
        return b if raw else (json.loads(b) if b else None)

def releases(repo):
    out, page = [], 1
    while True:
        batch = call(f"https://api.github.com/repos/varunssit-sudo/{urllib.parse.quote(repo)}/releases?per_page=100&page={page}", SRC_TOKEN)
        out += batch
        if len(batch) < 100: return out
        page += 1

def dst_tags():
    tags, page = set(), 1
    while True:
        b = call(f"https://api.github.com/repos/{DST}/releases?per_page=100&page={page}", DST_TOKEN)
        tags |= {r["tag_name"] for r in b}
        if len(b) < 100: return tags
        page += 1

have = dst_tags(); fails = 0
for repo, prefix in SOURCES.items():
    seen = {}
    for rel in releases(repo):
        t = rel["tag_name"]; seen[t] = seen.get(t, 0) + 1
        nt = f"{prefix}-{t}" + (f"-{seen[t]}" if seen[t] > 1 else "")
        if nt in have: print("skip", nt); continue
        new = call(f"https://api.github.com/repos/{DST}/releases", DST_TOKEN, "POST", json.dumps({
            "tag_name": nt, "target_commitish": "main", "name": rel["name"] or t, "prerelease": rel["prerelease"],
            "body": f"Copied from {repo} release {t}.\n\n{rel.get('body') or ''}"}).encode())
        for a in rel["assets"]:
            try:
                blob = call(a["url"], SRC_TOKEN, accept="application/octet-stream", raw=True)
                call(f"https://uploads.github.com/repos/{DST}/releases/{new['id']}/assets?name={urllib.parse.quote(a['name'])}",
                     DST_TOKEN, "POST", blob, ctype=a["content_type"] or "application/octet-stream", raw=True)
                print("  up", nt, a["name"])
            except Exception as e:
                fails += 1; print("FAIL", nt, a["name"], e)
        print("ok", nt)
sys.exit(1 if fails else 0)
