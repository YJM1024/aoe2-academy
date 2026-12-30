#!/usr/bin/env python3
"""Build results/evidence-manifest.json for the w5-r14-hudnext work dir.

Walks this work directory; excludes Chrome/tour temp profiles and the manifest itself.
Output schema: aoe-w5-r14-hudnext-evidence-manifest/1 -> {schema, generatedAt, workDir, excluded, files:{rel:{sha256,bytes}}}
"""
import datetime
import hashlib
import json
import os
import sys

WORK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(WORK, "results", "evidence-manifest.json")
EXCLUDED_PREFIXES = ("tmp/", "tmp-chrome/", "scripts/__pycache__/")
EXCLUDED = [
    "tmp/ (Chrome profiles, tour archives, run29 scratch)",
    "tmp-chrome/ (perf/capture/alias-probe Chrome profiles)",
    "scripts/__pycache__/",
    "results/evidence-manifest.json (self)",
]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    files = {}
    for root, dirs, names in os.walk(WORK):
        dirs.sort()
        rel_root = os.path.relpath(root, WORK)
        rel_root = "" if rel_root == "." else rel_root.replace(os.sep, "/") + "/"
        for d in list(dirs):
            if rel_root + d + "/" in EXCLUDED_PREFIXES or rel_root + d + "/" in ("tmp/", "tmp-chrome/"):
                dirs.remove(d)
        for n in sorted(names):
            rel = rel_root + n
            if rel == "results/evidence-manifest.json":
                continue
            if any(rel.startswith(p) for p in EXCLUDED_PREFIXES):
                continue
            full = os.path.join(root, n)
            if not os.path.isfile(full):
                continue
            files[rel] = {"sha256": sha256(full), "bytes": os.path.getsize(full)}
    doc = {
        "schema": "aoe-w5-r14-hudnext-evidence-manifest/1",
        "generatedAt": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "workDir": WORK,
        "excluded": EXCLUDED,
        "fileCount": len(files),
        "totalBytes": sum(v["bytes"] for v in files.values()),
        "files": files,
    }
    with open(OUT, "w") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"wrote {OUT}: {len(files)} files, {doc['totalBytes']} bytes")


if __name__ == "__main__":
    sys.exit(main() or 0)
