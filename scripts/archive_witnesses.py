#!/usr/bin/env python3
"""
Copy the witness records of the ledger into witness/, as bytes, append only.

    python3 scripts/archive_witnesses.py --kept <horizon-shield>/workers/hs-ledger/nenrin/survive-v0/kept --out witness

kept/ is the daily copy of the whole ledger. For every ledger entry that is a nenrin-witness-batch-v1 this writes
    witness/batches/<n>.json    the bytes of the entry; their sha256 is the entry's claim_sha256, stamped to Bitcoin
    witness/records/<sha>       the bytes of each record the batch names; their sha256 is the name
A ring needs both: the batch says who signed, the record says what was done. Nothing is chosen here. Records that do
not count, records of other services and records unflattering to the operator are copied like the rest.
An existing file with other bytes stops the run: the archive is never rewritten. Only witness/copy.json changes: it
says how far the copy of the ledger reaches and when it was made.
"""
import argparse, hashlib, io, json, os, re, sys


def put(path, data):
    if os.path.exists(path):
        if io.open(path, "rb").read() != data:
            raise SystemExit("%s exists with other bytes; nothing was changed" % path)
        return 0
    with io.open(path + ".part", "wb") as f:
        f.write(data)
    os.replace(path + ".part", path)
    return 1


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--kept", required=True)
    p.add_argument("--out", default="witness")
    a = p.parse_args()
    led, obj = os.path.join(a.kept, "ledger"), os.path.join(a.kept, "objects")
    ns = sorted(int(f[:-5]) for f in os.listdir(led) if re.match(r"^[0-9]+\.json$", f))
    if not ns:
        raise SystemExit("no ledger entry under %s" % led)
    man = json.load(io.open(os.path.join(a.kept, "manifest.json"), encoding="utf-8"))
    if ns != list(range(1, ns[-1] + 1)) or man.get("ledger_count_reported") != ns[-1]:
        raise SystemExit("the copy holds %d entries up to %d and its manifest says %r" % (len(ns), ns[-1], man.get("ledger_count_reported")))
    old = os.path.join(a.out, "copy.json")
    if os.path.exists(old) and json.load(io.open(old, encoding="utf-8"))["entries_to"] > ns[-1]:
        raise SystemExit("this copy of the ledger ends before the one that was read last")
    todo, batches, records = [], 0, 0
    for n in ns:
        e = json.load(io.open(os.path.join(led, "%d.json" % n), encoding="utf-8"))
        rc = e.get("record_canonical")
        try:
            r = json.loads(rc) if isinstance(rc, str) else None
        except ValueError:
            r = None
        if not isinstance(r, dict) or r.get("schema") != "nenrin-witness-batch-v1":
            continue
        raw = io.open(os.path.join(led, "%d.raw" % n), "rb").read()
        if hashlib.sha256(raw).hexdigest() != e.get("claim_sha256") or raw != rc.encode("utf-8"):
            raise SystemExit("entry %d: the bytes do not hash to claim_sha256" % n)
        todo.append((os.path.join(a.out, "batches", "%d.json" % n), raw))
        batches += 1
        for row in r["records"]:
            src = os.path.join(obj, row["sha"])
            if not os.path.exists(src):
                raise SystemExit("entry %d names record %s and the copy does not hold it" % (n, row["sha"]))
            b = io.open(src, "rb").read()
            if hashlib.sha256(b).hexdigest() != row["sha"]:
                raise SystemExit("record %s does not hash to its own name" % row["sha"])
            todo.append((os.path.join(a.out, "records", row["sha"]), b))
            records += 1
    # Everything is checked before the first byte is written.
    for d in ("batches", "records"):
        os.makedirs(os.path.join(a.out, d), exist_ok=True)
    new = sum(put(path, data) for path, data in todo)
    with io.open(old, "w", encoding="utf-8") as f:
        f.write(json.dumps({"schema": "nenrin-witness-copy-v1", "entries_to": ns[-1], "mirrored_at": man["mirrored_at"],
                            "batches": batches, "records": records}, sort_keys=True, indent=2) + "\n")
    print("%d batches, %d records in the copy of the ledger (entries to %d); %d new files" % (batches, records, ns[-1], new))


if __name__ == "__main__":
    main()
