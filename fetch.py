#!/usr/bin/env python3
"""Fetch CelesTrak GP element sets for the groups the app uses and write them
to site/gp/<group>.json, plus site/index.json with fetch times. One request
per group per run, every two hours, which is well inside CelesTrak's policy.
"""
import json, os, sys, time, urllib.request

GROUPS = ["stations", "visual", "starlink", "active"]
BASE = "https://celestrak.org/NORAD/elements/gp.php?FORMAT=json&GROUP="
SUP = {"starlink-sup": "https://celestrak.org/NORAD/elements/supplemental/sup-gp.php?FILE=starlink&FORMAT=json"}
OUT = "site/gp"
os.makedirs(OUT, exist_ok=True)
index = {"generated": int(time.time()), "groups": {}}

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "stratosight-data-cache"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8")

ok = True
for name, url in list((g, BASE + g) for g in GROUPS) + list(SUP.items()):
    try:
        text = fetch(url)
        data = json.loads(text)
        if not isinstance(data, list) or not data:
            raise ValueError("empty or not a list")
        with open(f"{OUT}/{name}.json", "w") as f:
            json.dump(data, f, separators=(",", ":"))
        index["groups"][name] = {"count": len(data), "fetched": int(time.time())}
        print(f"{name}: {len(data)} records")
    except Exception as e:
        # Keep the previous file if the fetch failed; say so in the index.
        print(f"{name}: FAILED {e}", file=sys.stderr)
        index["groups"][name] = {"error": str(e), "fetched": None}
        ok = ok and os.path.exists(f"{OUT}/{name}.json")

# Upcoming launches from Launch Library 2 (The Space Devs), free tier: one request per run.
try:
    text = fetch("https://ll.thespacedevs.com/2.2.0/launch/upcoming/?limit=60&mode=normal&format=json")
    data = json.loads(text)
    if "results" not in data: raise ValueError("no results")
    with open(f"{OUT}/launches.json", "w") as f:
        json.dump(data, f, separators=(",", ":"))
    index["groups"]["launches"] = {"count": len(data["results"]), "fetched": int(time.time())}
    print(f"launches: {len(data['results'])} records")
except Exception as e:
    print(f"launches: FAILED {e}", file=sys.stderr)
    index["groups"]["launches"] = {"error": str(e), "fetched": None}

# Static pages (methodology) ship alongside the data.
import shutil
if os.path.isdir("static"):
    for name in os.listdir("static"):
        shutil.copy(os.path.join("static", name), os.path.join("site", name))

with open("site/index.json", "w") as f:
    json.dump(index, f)
sys.exit(0 if ok else 1)
