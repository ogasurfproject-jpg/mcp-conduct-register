#!/usr/bin/env python3
"""
Make the rings of every month that has closed, and say so in red when one is missing.

    python3 scripts/close_month.py --build     make what is missing (never rewrites a ring), then check everything
    python3 scripts/close_month.py --check     check only
    python3 scripts/close_month.py --out DIR   build every published ring under both sets of columns into DIR/v1 and
                                               DIR/v1.1, to hold against another implementation (second_builder.py)

Why this exists: the rings of September, October and November 2026 were not made in the first days of the next month,
because making them was a step that a person had to remember. The daily job of this repository runs this file now.

For every endpoint in rings/endpoints.txt and every closed month since its first one:
  - the ring exists, and this repository's own bytes rebuild it, byte for byte, chained to the month before;
  - rings/<month>.inputs.json names what went in: the history records by one hash, the witness records and the ledger
    batches that carried them, and the last ledger entry that was read;
  - rings/<month>.sha256 lists the ring files (and, from 2026-09, the inputs file). That list is what gets anchored;
  - rings/<month>.sha256.ots is an OpenTimestamps proof that starts from the hash of that list (from 2026-09; the proof of
    2026-08 is on the ledger, entry 32). Whether Bitcoin confirms it is for `ots verify`; that it is there, and is about
    these bytes, is checked here.
A month is closed three days after its last day, when the copy of the ledger and every history file reach past it.
"""
import argparse, datetime, hashlib, importlib.util, io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("make_ring", os.path.join(HERE, "make_ring.py"))
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
FIRST_WITH_INPUTS = "2026-09"      # Ring 001 (2026-08) was anchored before there was an inputs file
CLOSE_AFTER_DAYS = 3
RED_AFTER_DAYS = 6
OTS_HEAD = b"\x00OpenTimestamps\x00\x00Proof\x00\xbf\x89\xe2\xe8\x84\xe8\x92\x94\x01\x08"    # version 1, SHA-256 of a file


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read(path):
    with io.open(path, "rb") as f:
        return f.read()


def next_month(m):
    y, k = int(m[:4]), int(m[5:])
    return "%04d-%02d" % ((y + 1, 1) if k == 12 else (y, k + 1))


def first_day_after(m):
    n = next_month(m)
    return datetime.date(int(n[:4]), int(n[5:]), 1)


def months(first, today, days):
    m = first
    while (today - first_day_after(m)).days >= days - 1:
        yield m
        m = next_month(m)


def endpoints(root):
    out = []
    for line in io.open(os.path.join(root, "rings", "endpoints.txt"), encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#"):
            ep, first = line.split()
            out.append((ep, R.slug(ep), first))
    return out


def as_json(o):
    return (json.dumps(o, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


def history(root, slug, month):
    doc = json.loads(read(os.path.join(root, "history", slug + ".json")).decode("utf-8"))
    ents = R.dedupe([e for e in doc["entries"] if R.in_month(e.get("at"), month)])
    ids = sorted(str(e.get("record_sha256")) for e in ents)
    return doc, {"records": len(ids), "records_sha256": sha(("\n".join(ids) + "\n").encode("ascii"))}


def list_bytes(root, month):
    """The bytes of rings/<month>.sha256, in the form Ring 001 was anchored in."""
    rows = []
    for d in sorted(os.listdir(os.path.join(root, "rings"))):
        rel = "rings/%s/%s.json" % (d, month)
        if os.path.exists(os.path.join(root, rel)):
            rows.append("%s  %s\n" % (sha(read(os.path.join(root, rel))), rel))
    rel = "rings/%s.inputs.json" % month
    if month >= FIRST_WITH_INPUTS:
        rows.append("%s  %s\n" % (sha(read(os.path.join(root, rel))), rel))
    return "".join(rows).encode("ascii")


def ready(root, eps, month):
    """Nothing is closed on inputs that may still grow. Returns the reason, or None."""
    after = first_day_after(month).isoformat()
    copy = json.loads(read(os.path.join(root, "witness", "copy.json")).decode("utf-8"))
    # The ledger takes a day's walks in at 00:30 UTC of the next day; the copy is made after that.
    if copy["mirrored_at"][:10] < (first_day_after(month) + datetime.timedelta(days=1)).isoformat():
        return "the copy of the ledger is from %s" % copy["mirrored_at"]
    for ep, slug, first in eps:
        if first <= month:
            got = (history(root, slug, month)[0].get("archive") or {}).get("last_fetch_at") or ""
            if got[:10] < after:
                return "history/%s.json was last extended at %s" % (slug, got or "an unknown time")
    return None


def build(root, eps, month):
    why = ready(root, eps, month)
    if why:
        print("%s: not yet, %s" % (month, why))
        return
    ipath = os.path.join(root, "rings", month + ".inputs.json")
    wdir = os.path.join(root, "witness")
    if os.path.exists(ipath):
        last = json.loads(read(ipath).decode("utf-8"))["witness"]["batches_to"]
    else:
        last = max(int(f[:-5]) for f in os.listdir(os.path.join(wdir, "batches")) if f.endswith(".json"))
    recs, batches = R.load_witness_dir(wdir, month, last)
    todo, hist = [], {}
    for ep, slug, first in eps:
        if first > month:
            continue
        doc, hist[slug] = history(root, slug, month)
        prev = None
        if month > first:
            y = [m for m in all_between(first, month)][-1]
            prev = R.load_prev(os.path.join(root, "rings", slug, y + ".json"))
        ring = R.ring_bytes(R.build_ring(ep, month, doc["entries"], prev, recs))
        todo.append((os.path.join(root, "rings", slug, month + ".json"), ring))
    todo.append((ipath, as_json({
        "schema": "nenrin-ring-inputs-v1", "month": month, "columns": R.published_columns(month),
        "make_ring_sha256": sha(read(os.path.join(HERE, "make_ring.py"))),
        "history": hist,
        "witness": {"batches_to": last, "batches": [{"n": n, "claim_sha256": h} for n, h in batches],
                    "records": sorted(r["sha"] for r in recs)}})))
    for path, data in todo:
        if os.path.exists(path):
            if path != ipath and read(path) != data:
                raise SystemExit("%s exists and is not what its inputs give; a ring is written once" % path)
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with io.open(path, "wb") as f:
            f.write(data)
        print("made %s" % os.path.relpath(path, root))
    lpath = os.path.join(root, "rings", month + ".sha256")
    if not os.path.exists(lpath):
        with io.open(lpath, "wb") as f:
            f.write(list_bytes(root, month))
        print("made rings/%s.sha256  %s" % (month, sha(read(lpath))))


def all_between(first, month):
    m = first
    while m < month:
        yield m
        m = next_month(m)


def write_both(root, eps, out):
    """Every published ring, rebuilt here under both sets of columns. The chain runs over the published files."""
    n = 0
    for ep, slug, first in eps:
        prev_path = None
        for month in all_between(first, "9999-12"):
            path = os.path.join(root, "rings", slug, month + ".json")
            if not os.path.exists(path):
                break
            doc, _ = history(root, slug, month)
            recs = []
            if month >= FIRST_WITH_INPUTS:
                inp = json.loads(read(os.path.join(root, "rings", month + ".inputs.json")).decode("utf-8"))
                recs, _ = R.load_witness_dir(os.path.join(root, "witness"), month, inp["witness"]["batches_to"])
            prev = R.load_prev(prev_path) if prev_path else None
            for cols in ("v1", "v1.1"):
                if cols == "v1.1" and month < R.V11_FROM:
                    continue
                p = os.path.join(out, cols, slug, month + ".json")
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with io.open(p, "wb") as f:
                    f.write(R.ring_bytes(R.build_ring(ep, month, doc["entries"], prev, recs, cols)))
                n += 1
            prev_path = path
    print("%d rings written to %s" % (n, out))
    return 0 if n else 1


def check(root, eps, today):
    bad, n = [], 0
    closed = {ep: list(months(first, today, RED_AFTER_DAYS)) for ep, slug, first in eps}
    seen = {}
    for ep, slug, first in eps:
        prev_path = None
        for month in all_between(first, "9999-12"):
            path = os.path.join(root, "rings", slug, month + ".json")
            if not os.path.exists(path):
                if month in closed[ep]:
                    bad.append("%s has no ring for %s, which closed" % (slug, month))
                    prev_path = None
                    continue
                if datetime.date(int(month[:4]), int(month[5:]), 1) > today:
                    break
                continue
            seen.setdefault(month, []).append(slug)
            recs = []
            if month >= FIRST_WITH_INPUTS:
                ip = os.path.join(root, "rings", month + ".inputs.json")
                if not os.path.exists(ip):
                    bad.append("%s has no inputs file" % month)
                    continue
                inp = json.loads(read(ip).decode("utf-8"))
                recs, batches = R.load_witness_dir(os.path.join(root, "witness"), month, inp["witness"]["batches_to"])
                if sorted(r["sha"] for r in recs) != inp["witness"]["records"] or \
                        [{"n": a, "claim_sha256": b} for a, b in batches] != inp["witness"]["batches"]:
                    bad.append("%s: the witness records are not the ones the inputs file names" % month)
                if inp["history"].get(slug) != history(root, slug, month)[1]:
                    bad.append("%s %s: the history records are not the ones the inputs file names" % (slug, month))
            doc, _ = history(root, slug, month)
            claimed = read(path)
            ring = json.loads(claimed.decode("utf-8"))
            prev = R.load_prev(prev_path) if prev_path else None
            cols = "v1.1" if "witnesses_signed" in ring else "v1"
            if R.ring_bytes(R.build_ring(ep, month, doc["entries"], prev, recs, cols)) != claimed:
                bad.append("%s %s does not rebuild from this repository" % (slug, month))
            prev_path = path
            n += 1
    for month in sorted(seen):
        lp = os.path.join(root, "rings", month + ".sha256")
        if not os.path.exists(lp) or read(lp) != list_bytes(root, month):
            bad.append("rings/%s.sha256 does not list the files of that month" % month)
        elif month >= FIRST_WITH_INPUTS:
            if not os.path.exists(lp + ".ots"):
                if (today - first_day_after(month)).days >= RED_AFTER_DAYS - 1:
                    bad.append("rings/%s.sha256 has no proof of time (.ots)" % month)
            elif not read(lp + ".ots").startswith(OTS_HEAD + hashlib.sha256(read(lp)).digest()):
                bad.append("rings/%s.sha256.ots is not about this list" % month)
    print("%d rings rebuilt over %d months: %s" % (n, len(seen), ", ".join("%s (%d)" % (m, len(seen[m])) for m in sorted(seen))))
    for b in bad:
        print("RED  " + b)
    return 1 if bad or not n else 0


def main():
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--build", action="store_true")
    g.add_argument("--check", action="store_true")
    g.add_argument("--out", metavar="DIR")
    p.add_argument("--root", default=os.path.dirname(HERE))
    p.add_argument("--today", help="YYYY-MM-DD, for tests; default is the UTC day")
    a = p.parse_args()
    today = datetime.date.fromisoformat(a.today) if a.today else datetime.datetime.now(datetime.timezone.utc).date()
    eps = endpoints(a.root)
    if a.out:
        return write_both(a.root, eps, a.out)
    if a.build:
        for month in months(min(f for _, _, f in eps), today, CLOSE_AFTER_DAYS):
            if any(first <= month and not os.path.exists(os.path.join(a.root, "rings", slug, month + ".json"))
                   for _, slug, first in eps) or not os.path.exists(os.path.join(a.root, "rings", month + ".sha256")):
                build(a.root, eps, month)
    return check(a.root, eps, today)


if __name__ == "__main__":
    sys.exit(main())
