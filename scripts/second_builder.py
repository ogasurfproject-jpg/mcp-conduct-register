#!/usr/bin/env python3
"""
Hold the rings of a second implementation against the published ones and against make_ring.py. Reads files, runs nothing.

    python3 scripts/second_builder.py --ours DIR --theirs DIR

DIR holds v1/<slug>/<month>.json and v1.1/<slug>/<month>.json: every published ring, built again under each set of columns
(--ours by close_month.py --out, --theirs by the other program). Three things have to hold for every published ring:
  - the two implementations give the same bytes under the v1 columns;
  - the same under the columns of conduct-v1 section 11.8 (from 2026-09);
  - the published file is one of the two, the one that rings/<month>.inputs.json names.
"""
import argparse, io, json, os, sys


def read(p):
    if not os.path.exists(p):
        return None
    with io.open(p, "rb") as f:
        return f.read()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    p.add_argument("--ours", required=True)
    p.add_argument("--theirs", required=True)
    a = p.parse_args()
    bad, n, m = [], 0, 0
    rings = os.path.join(a.root, "rings")
    for slug in sorted(d for d in os.listdir(rings) if os.path.isdir(os.path.join(rings, d))):
        for f in sorted(os.listdir(os.path.join(rings, slug))):
            if len(f) != 12 or not f.endswith(".json"):
                continue                                                   # the signed envelopes beside the rings of 2026-08
            month = f[:7]
            inp = read(os.path.join(rings, month + ".inputs.json"))
            cols = json.loads(inp.decode("utf-8"))["columns"] if inp else "v1"
            for c in ("v1", "v1.1") if month >= "2026-09" else ("v1",):
                mine, other = (read(os.path.join(d, c, slug, f)) for d in (a.ours, a.theirs))
                m += 1
                if other is None:
                    bad.append("%s %s (%s): the second implementation did not build it" % (slug, month, c))
                elif mine is None or mine != other:
                    bad.append("%s %s (%s): the two implementations differ" % (slug, month, c))
                if c == cols and other != read(os.path.join(rings, slug, f)):
                    bad.append("%s %s (%s): the second implementation does not give the published bytes" % (slug, month, c))
            n += 1
    print("%d published rings, %d comparisons under both sets of columns" % (n, m))
    for b in bad:
        print("RED  " + b)
    if n and not bad:
        print("two implementations give the same bytes for every published ring")
    return 1 if bad or not n else 0


if __name__ == "__main__":
    sys.exit(main())
