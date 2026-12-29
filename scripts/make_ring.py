#!/usr/bin/env python3
"""
nenrin-ring-v1: one ring per endpoint per calendar month, from the gate's /history.

Layer 3 of NENRIN_SPEC_v1.md (sha256 9ccba2e325fd2a555fcdb2dec519b8c6bf7a669064674846aea98ecfff824e3d):

    { "schema": "nenrin-ring-v1", "ring": "2026-09", "endpoint": "https://.../mcp",
      "witnesses": 3, "instants_sampled": 87, "instants_reached": 84,
      "manifest_hashes_observed": ["..."], "surface_changes": [], "discrepancies": [],
      "prev_ring_sha256": "...", "limits": "..." }

Rings carry counts with denominators, never rates, never scores, never rankings. Each ring
includes the hash of the previous ring, forming the chain that makes the metaphor literal.

Usage
    python3 make_ring.py --endpoint https://mcp.horizonshield.dev/mcp --month 2026-08 \
        --history history.json [--prev rings/<slug>/2026-07.json] [--witness w1.json ...] \
        --out rings/

    python3 make_ring.py --verify rings/<slug>/2026-08.json --history history.json [--prev ...]

Witness records, two ways:
    --witness FILE (repeatable)  a record exactly as GET /witness/{sha} on the ledger returns it, or the plain form
    --witness-dir DIR            DIR/batches/<n>.json (the bytes of ledger entry n, a nenrin-witness-batch-v1) and
                                 DIR/records/<sha> (the record's own bytes). Every hash is checked, and every record of
                                 the month is read, so the caller cannot leave one out by not naming it.
    --batches-to N               read the batches up to ledger entry N; rings/<month>.inputs.json names N.

Deterministic: the same inputs produce the same bytes, so the sha256 is reproducible by anyone
holding the same /history export. The ring never contains a rate or a score; if you find one,
that is a bug in this file, not a feature.
"""

import argparse, hashlib, io, json, os, re, sys

SCHEMA = "nenrin-ring-v1"
GATE_WITNESS = {"name": "gate.horizonshield.dev", "vantage": "cloudflare-worker"}
# conduct-v1.1 (2026-09-07), section 11.8, adds columns for months from 2026-09. The same text says that a month is
# published under those columns only after a second implementation agrees byte for byte, and until then under the v1
# columns, saying so. On 2026-12-29 a second implementation agreed: make_ring_v2.js of babyblueviper1/invinoveritas gives
# the same bytes for the 26 rings of September to November under these columns. So the first month published under them
# is 2026-12. The three months before it were already made and stay as they are; --columns v1.1 builds their other form.
V11_FROM = "2026-09"
V11_AGREED_FROM = "2026-12"
V11_LIMIT_UNSIGNED = "unsigned witnesses are counted by the name they gave"
V11_LIMIT_COLUMNS = ("witnesses_signed and witnesses_unsigned count third parties only; the gate is the measurer, "
                     "counted once under witnesses as before")
V1_LIMIT_COLUMNS = ("this month is published under the v1 columns; the columns of conduct-v1 section 11.8 wait for a "
                    "second implementation that agrees byte for byte")

# Who is the operator of the gate and of the ledger. A witness run by the operator is counted by name like any other,
# and the ring says that it is not a third party. The names are the ones the operator's own clients have filed under.
# Somebody else who takes one of these names is only counted lower, never higher.
OPERATOR_DOMAINS = ("horizonshield.dev", "the-horizons-innovation.com", "ogasurfproject-jpg.github.io")
OPERATOR_NAMES = ("horizon shield", "toshikatsu oga", "gate.horizonshield.dev", "gate-az.horizonshield.dev")
WALK_PURPOSE = "a2a-conduct-walk-v1: "


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256_hex(b):
    return hashlib.sha256(b).hexdigest()


def slug(endpoint):
    return re.sub(r"[^a-z0-9]+", "-", endpoint.replace("https://", "").lower()).strip("-")


def in_month(at, month):
    return isinstance(at, str) and at[:7] == month


def load_history(path):
    d = json.load(io.open(path, encoding="utf-8"))
    entries = d.get("entries") if isinstance(d, dict) else d
    if not isinstance(entries, list):
        raise SystemExit("history has no entries list")
    return d.get("endpoint") if isinstance(d, dict) else None, entries


def dedupe(entries):
    """Two entries with the same record_sha256 are one measurement. Counting it twice is a lie."""
    seen, out = set(), []
    for e in entries:
        k = e.get("record_sha256") or ("noid:" + str(e.get("at")))
        if k in seen:
            continue
        seen.add(k)
        out.append(e)
    return out


def normalise_witness(w):
    """Accept two shapes. (a) the plain form {at, witness:{name,vantage}, endpoint?, discrepancy_sha256?}.
    (b) the ledger's stored form from GET /witness/{sha} or a nenrin-witness-batch entry:
    {sha, witness_name, vantage, submitted_at, record_canonical} where record_canonical is a
    jidec-path-v1 walk carrying walked_at, base, nodes[].request.url, verdict and witness{name,vantage}.
    Returns the plain form, or None if the record names no witness."""
    if not isinstance(w, dict):
        return None
    if isinstance(w.get("record"), dict) and "record_canonical" not in w:
        # What GET /witness/{sha} answers for an anchored record since 2026-09-30: the stored record sits one level
        # down. Before 2026-12-29 this builder looked only at the top level, so such a record was dropped in silence.
        w = dict(w["record"], sha=w["record"].get("sha") or w.get("sha"))
    if isinstance(w.get("witness"), dict) and w.get("at"):
        return w
    walk = w.get("record_canonical")
    if isinstance(walk, str):
        try:
            walk = json.loads(walk)
        except ValueError:
            walk = None
    walk = walk if isinstance(walk, dict) else {}
    ident = walk.get("witness") if isinstance(walk.get("witness"), dict) else None
    if not ident:
        if not w.get("witness_name"):
            return None
        ident = {"name": w.get("witness_name"), "vantage": w.get("vantage") or ""}
    urls = [walk.get("base") or ""]
    for nd in walk.get("nodes") or []:
        req = nd.get("request") if isinstance(nd, dict) and isinstance(nd.get("request"), dict) else None
        if req and req.get("url"):
            urls.append(req["url"])
    out = {
        "at": walk.get("walked_at") or w.get("submitted_at") or w.get("at"),
        "witness": {"name": ident.get("name"), "vantage": ident.get("vantage") or ""},
        "urls": [u for u in urls if u],
        "walk": bool(walk.get("nodes")),
        "purpose": walk.get("purpose") or w.get("purpose") or "",
        "ledger_form": True,
        "sha": w.get("sha"),
        # v1.1 columns; absent on v1 records, which is what the month rule expects.
        "signed_domain": w.get("signed_domain") or None,
        "mode": w.get("mode") or walk.get("mode") or "full",
        "counted": w.get("counted") is not False,
    }
    if w.get("discrepancy_sha256"):
        out["discrepancy_sha256"] = w["discrepancy_sha256"]
    else:
        v = walk.get("verdict") if isinstance(walk.get("verdict"), dict) else {}
        if v.get("ok") is False or v.get("result") is False:
            out["discrepancy_sha256"] = w.get("sha") or sha256_hex(canonical(walk).encode("utf-8"))
    return out


def witness_covers(w, endpoint):
    """A walk counts for an endpoint only if it touched that endpoint (base or any fetched url),
    or the plain form names it. A walk of somebody else's service is not a witness of this one."""
    if w.get("endpoint"):
        return w["endpoint"] == endpoint
    if w.get("ledger_form") and not w.get("walk"):
        # A commitment shows no request. It is about this endpoint only when it is a commitment to a walk of it. The
        # gate also files salts, and other domains file answers to a day record, in the same form: those are no walks.
        return w.get("purpose") == WALK_PURPOSE + endpoint
    urls = w.get("urls")
    if not urls:
        return True   # plain form with no endpoint stated: the caller chose the file for this ring
    origin = endpoint.split("/mcp")[0]
    return any(u == endpoint or u.startswith(endpoint) or u.rstrip("/") == origin for u in urls)


def is_operator(w):
    """The operator of the gate and the ledger, by the domain that signed or by the name given."""
    dom = str(w.get("signed_domain") or "").lower()
    if dom:
        return any(dom == d or dom.endswith("." + d) for d in OPERATOR_DOMAINS)
    name = str((w.get("witness") or {}).get("name") or "").strip().lower()
    return any(name.startswith(n) for n in OPERATOR_NAMES)


def published_columns(month):
    return "v1.1" if V11_AGREED_FROM and month >= V11_AGREED_FROM else "v1"


# Why determinism was not measured, in this order. The first rule that fits decides.
UNMEASURED = (("instrument", "because the gate's own instrument failed"),
              ("consent", "without the owner's consent to call a tool"),
              ("other", "for the reason the record gives"))


def unmeasured_reason(e):
    reason = str(((e.get("conditions") or {}).get("determinism") or {}).get("reason") or "")
    if e.get("reachable") is None or "the gate's relay path was unavailable" in reason:
        return "instrument"
    if "does not call tools on a server without the owner" in reason:
        return "consent"
    return "other"


def count_word(n, one, many):
    return "%d %s" % (n, one if n == 1 else many)


def build_ring(endpoint, month, entries, prev_ring=None, witness_records=None, columns=None):
    columns = columns or published_columns(month)
    if columns not in ("v1", "v1.1"):
        raise SystemExit("columns are v1 or v1.1, not %r" % (columns,))
    if columns == "v1.1" and month < V11_FROM:
        raise SystemExit("the v1.1 columns start with %s" % V11_FROM)
    ents = [e for e in entries if in_month(e.get("at"), month)]
    ents = dedupe(ents)
    ents.sort(key=lambda e: (e.get("at") or "", e.get("record_sha256") or ""))

    reached = sum(1 for e in ents if e.get("reachable") is True)
    by_status = {}
    for e in ents:
        s = str(e.get("status") or "unknown")
        by_status[s] = by_status.get(s, 0) + 1
    by_consent = {}
    for e in ents:
        s = str(e.get("consent_source") or "none")
        by_consent[s] = by_consent.get(s, 0) + 1

    hashes, changes, last = [], [], None
    for e in ents:
        surf = e.get("surface") if isinstance(e.get("surface"), dict) else None
        h = surf.get("manifest_hash") if surf else None
        if not h:
            continue
        if h not in hashes:
            hashes.append(h)
        if last is not None and h != last:
            changes.append({"at": e.get("at"), "from": last, "to": h})
        last = h

    # Witnesses: the gate itself, plus any third-party walks submitted to /witness for this
    # endpoint in this month. With one witness there can be no discrepancy, and the ring says so.
    disc = []
    v11 = columns == "v1.1"
    # v1.1 columns. Identities: the serving domain for a domain-signed record, else the given name.
    signed_ids, unsigned_ids = [], []
    disc_signed, disc_unsigned = [], []
    commitments = 0
    walked_as_witness = 0
    this_host = None
    try:
        from urllib.parse import urlsplit
        this_host = urlsplit(endpoint).hostname
    except Exception:
        pass
    covering = []
    for raw in (witness_records or []):
        w = normalise_witness(raw)
        if not w or not in_month(w.get("at"), month):
            continue
        # walked_as_witness counts this endpoint's operator as a witness of anything, covered or not.
        if v11 and this_host and w.get("signed_domain") == this_host and w.get("counted") and w.get("walk"):
            walked_as_witness += 1
        ident = w.get("witness") if isinstance(w.get("witness"), dict) else None
        if not ident or not ident.get("name") or not witness_covers(w, endpoint):
            continue
        covering.append(w)
    # The order in which the files were named must not matter: everything below goes by time, then by hash.
    covering.sort(key=lambda w: (str(w.get("at") or ""), str(w.get("sha") or ""), str(w["witness"]["name"])))

    wit = {GATE_WITNESS["name"]: GATE_WITNESS}     # one per name; the vantage is the first one given that month
    operator_names, third_unsigned, third_domains = set(), set(), set()
    disc_third = set()
    disc_seen = set()          # (identity, UTC day): one counted discrepancy per witness per day
    for w in covering:
        ident = w["witness"]
        name = ident["name"]
        if name not in wit:
            wit[name] = {"name": name, "vantage": ident.get("vantage") or ""}
        dom = w.get("signed_domain")
        own = is_operator(w)
        if own:
            operator_names.add(name)
        elif dom:
            third_domains.add(dom)
        else:
            third_unsigned.add(name)
        if w.get("discrepancy_sha256"):
            disc.append(w["discrepancy_sha256"])
            if not own:
                disc_third.add(w["discrepancy_sha256"])
        if not v11 or not w.get("counted"):
            continue
        if w.get("mode") == "commitment":
            commitments += 1
            continue
        if own:
            continue               # "third parties only"
        identity = ("domain:" + dom) if dom else ("name:" + name)
        bucket = signed_ids if dom else unsigned_ids
        if identity not in bucket:
            bucket.append(identity)
        if w.get("discrepancy_sha256"):
            key = (identity, (w.get("at") or "")[:10])
            if key not in disc_seen:
                disc_seen.add(key)
                (disc_signed if dom else disc_unsigned).append(w["discrepancy_sha256"])
    operator_names.discard(GATE_WITNESS["name"])

    limits = []
    if len(wit) == 1:
        limits.append("one witness only, so no discrepancy could have been recorded this month; "
                      "a single witness can be wrong and nobody was positioned to say so")
    elif month >= V11_FROM and not third_domains and not third_unsigned:
        limits.append("no third party measured this endpoint this month: besides the gate, every witness counted here "
                      "is a client run by the gate's own operator, so no outside discrepancy could have been recorded")
    elif month >= V11_FROM:
        limits.append("witnesses are counted by the name they gave; the third parties among them are %s and %s" % (
            count_word(len(third_domains), "domain that signed", "domains that signed"),
            count_word(len(third_unsigned), "name that did not", "names that did not")))
        if operator_names:
            limits.append("%s run by the gate's own operator and no third party" % (
                count_word(len(operator_names), "of the witnesses is", "of the witnesses are")))
    if month >= V11_FROM and disc:
        limits.append("%s filed by a third party" % (
            count_word(len(disc_third), "of the discrepancies was", "of the discrepancies were")))
    if v11:
        limits.append(V11_LIMIT_COLUMNS)
        if unsigned_ids:
            limits.append(V11_LIMIT_UNSIGNED)
    elif month >= V11_FROM:
        limits.append(V1_LIMIT_COLUMNS)
    if not ents:
        limits.append("no measurement this month; a ring with zero instants is a recorded gap, not an absence of a ring")
    unmeasured = [e for e in ents if (e.get("conditions") or {}).get("determinism", {}).get("measured") is False]
    unmeasured_det = len(unmeasured)
    if month >= V11_FROM:
        # Before 2026-09 the sentence below named one reason for all of them. In October 2026 most of them had another
        # one: the gate's own relay had failed. A ring that blames the owner for that says something false.
        own_failure = sum(1 for e in ents if e.get("reachable") is None)
        if own_failure:
            limits.append("on %d of %d instants the gate's own instrument failed; they are sampled and not reached, and "
                          "they say nothing about the endpoint" % (own_failure, len(ents)))
        if unmeasured_det:
            why = [unmeasured_reason(e) for e in unmeasured]
            parts = ["%d %s" % (why.count(k), text) for k, text in UNMEASURED if why.count(k)]
            limits.append("determinism was not measured on %d of %d instants (%s); unmeasured is not failed" % (
                unmeasured_det, len(ents), ", ".join(parts)))
    elif unmeasured_det:
        limits.append("determinism was not measured on %d of %d instants (no owner consent to call a tool); "
                      "unmeasured is not failed" % (unmeasured_det, len(ents)))
    limits.append("counts only; the ring never states a rate, a score or a rank, and any reader who "
                  "computes one has left the record")

    ring = {
        "schema": SCHEMA,
        "ring": month,
        "endpoint": endpoint,
        "witnesses": len(wit),
        "witness_identities": sorted(wit.values(), key=lambda w: w["name"]),
        "instants_sampled": len(ents),
        "instants_reached": reached,
        "instants_by_status": dict(sorted(by_status.items())),
        "instants_by_consent_source": dict(sorted(by_consent.items())),
        "manifest_hashes_observed": hashes,
        "surface_changes": changes,
        "discrepancies": sorted(set(disc)),
        "first_instant": ents[0].get("at") if ents else None,
        "last_instant": ents[-1].get("at") if ents else None,
        "record_sha256_first": ents[0].get("record_sha256") if ents else None,
        "record_sha256_last": ents[-1].get("record_sha256") if ents else None,
        "prev_ring_sha256": sha256_hex(ring_bytes(prev_ring)) if prev_ring else None,
        "prev_ring": (prev_ring or {}).get("ring") if prev_ring else None,
        "limits": "; ".join(limits),
        "recompute": ("python3 make_ring.py --verify <this file> --history <the /history export> "
                      + ("[--prev <previous ring>]" if month < V11_FROM else
                         "[--prev <previous ring>] --witness-dir <the ledger's witness bytes> --batches-to <n>")
                      + ". Same bytes in, same sha256 out. Anyone can."),
    }
    if v11:
        derived = legacy = noblock = 0
        for e in ents:
            cd = e.get("coordinate_derivation")
            if isinstance(cd, dict) and cd.get("derived") is True:
                derived += 1
            elif isinstance(cd, dict) and cd.get("derived") is False:
                legacy += 1
            else:
                noblock += 1
        ring.update({
            "witnesses_signed": len(signed_ids),
            "witnesses_unsigned": len(unsigned_ids),
            "discrepancies_signed": sorted(set(disc_signed)),
            "discrepancies_unsigned": sorted(set(disc_unsigned)),
            "commitments_unrevealed": commitments,
            "walked_as_witness": walked_as_witness,
            "instants_derived": derived,
            "instants_legacy": legacy,
            "instants_no_coordinate_block": noblock,
        })
    return ring


def ring_bytes(ring):
    # Pretty for humans, deterministic for machines: sorted keys, fixed indent, trailing newline.
    # A ring file is exactly these bytes, so sha256(file) is the hash the ledger anchors AND the
    # hash the next ring carries as prev_ring_sha256. One hash, one meaning.
    return (json.dumps(ring, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


def load_prev(path):
    """Read a previous ring and refuse one whose bytes are not canonical: its file sha256 would
    not equal the chain hash, and a reader comparing the two would be told a lie by the format."""
    raw = io.open(path, "rb").read()
    prev = json.loads(raw.decode("utf-8"))
    if raw != ring_bytes(prev):
        raise SystemExit("%s is not in canonical ring form (reformatted?); sha256(file) would not match prev_ring_sha256" % path)
    return prev


def load_witness_dir(path, month=None, batches_to=None):
    """Every witness record of a directory of ledger bytes: batches/<n>.json and records/<sha>.
    The batch says who signed and whether the record is counted; the record says what was done. Both are read as bytes
    and hashed, a record the batch names and the directory lacks stops the build, and so does a record under two
    batches. batches_to is the last ledger entry that was there when the ring was made: a walk of that month which was
    filed later does not change a ring that already exists.
    Returns (records in the ledger's stored form, [(n, claim_sha256)])."""
    out, batches, seen = [], [], {}
    bdir, rdir = os.path.join(path, "batches"), os.path.join(path, "records")
    names = [f for f in os.listdir(bdir) if re.match(r"^[0-9]+\.json$", f)] if os.path.isdir(bdir) else []
    if not names:
        raise SystemExit("%s holds no batch" % bdir)
    for f in sorted(names, key=lambda x: int(x[:-5])):
        if batches_to is not None and int(f[:-5]) > batches_to:
            continue
        raw = io.open(os.path.join(bdir, f), "rb").read()
        batch = json.loads(raw.decode("utf-8"))
        if batch.get("schema") != "nenrin-witness-batch-v1" or not isinstance(batch.get("records"), list):
            raise SystemExit("%s is not a witness batch" % f)
        if batch.get("count") != len(batch["records"]):
            raise SystemExit("%s says %r records and lists %d" % (f, batch.get("count"), len(batch["records"])))
        used = False
        for row in batch["records"]:
            sha = str(row.get("sha") or "")
            if not re.match(r"^[0-9a-f]{64}$", sha):
                raise SystemExit("%s names a record without a sha256" % f)
            if sha in seen:
                raise SystemExit("record %s is in batch %s and in %s" % (sha, seen[sha], f))
            seen[sha] = f
            p = os.path.join(rdir, sha)
            if not os.path.exists(p):
                raise SystemExit("record %s of batch %s is missing: a ring built without it would hide a witness" % (sha, f))
            rec = io.open(p, "rb").read()
            if sha256_hex(rec) != sha:
                raise SystemExit("record %s does not hash to its own name" % sha)
            w = dict(row, record_canonical=rec.decode("utf-8"))
            if month is None or in_month((normalise_witness(w) or {}).get("at"), month):
                out.append(w)
                used = True
        if used:
            batches.append((int(f[:-5]), sha256_hex(raw)))
    return out, batches


def witness_args(a, month):
    wit = []
    for p in (a.witness or []):
        w = json.load(io.open(p, encoding="utf-8"))
        if normalise_witness(w) is None:
            raise SystemExit("%s names no witness this builder can read; leaving it out would hide it" % p)
        wit.append(w)
    if a.witness_dir:
        wit += load_witness_dir(a.witness_dir, month, a.batches_to)[0]
    return wit


def cmd_make(a):
    ep_hist, entries = load_history(a.history)
    endpoint = a.endpoint or ep_hist
    if not endpoint:
        raise SystemExit("--endpoint required (history file carries no endpoint)")
    prev = load_prev(a.prev) if a.prev else None
    if prev and prev.get("endpoint") != endpoint:
        raise SystemExit("prev ring is for a different endpoint: %s" % prev.get("endpoint"))
    if prev and prev.get("ring") and prev.get("ring") >= a.month:
        raise SystemExit("prev ring %s is not before %s; chains only run forward" % (prev.get("ring"), a.month))
    ring = build_ring(endpoint, a.month, entries, prev, witness_args(a, a.month), a.columns)
    b = ring_bytes(ring)
    outdir = os.path.join(a.out, slug(endpoint))
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, a.month + ".json")
    if os.path.exists(path) and not a.force:
        raise SystemExit("%s exists; a ring is written once. Use --force only before it is anchored." % path)
    io.open(path, "wb").write(b)
    print(path)
    print("sha256", sha256_hex(b))
    print("instants %d sampled / %d reached / witnesses %d / hashes %d / changes %d" % (
        ring["instants_sampled"], ring["instants_reached"], ring["witnesses"],
        len(ring["manifest_hashes_observed"]), len(ring["surface_changes"])))


def cmd_verify(a):
    claimed = json.load(io.open(a.verify, encoding="utf-8"))
    _, entries = load_history(a.history)
    prev = load_prev(a.prev) if a.prev else None
    # The ring says itself which columns it was published under.
    columns = a.columns or ("v1.1" if "witnesses_signed" in claimed else "v1")
    if claimed.get("prev_ring_sha256") and not prev:
        raise SystemExit("this ring is chained to %s; give that ring with --prev" % claimed.get("prev_ring"))
    rebuilt = build_ring(claimed.get("endpoint"), claimed.get("ring"), entries, prev,
                         witness_args(a, claimed.get("ring")), columns)
    claimed_b = io.open(a.verify, "rb").read()
    rebuilt_b = ring_bytes(rebuilt)
    ok = claimed_b == rebuilt_b
    print("claimed  sha256", sha256_hex(claimed_b))
    print("rebuilt  sha256", sha256_hex(rebuilt_b))
    if ok:
        print("MATCH: this ring is exactly what this history produces")
        return 0
    print("MISMATCH: the ring and the history disagree. Fields that differ:")
    for k in sorted(set(claimed) | set(rebuilt)):
        if claimed.get(k) != rebuilt.get(k):
            print("   ", k, "| ring:", json.dumps(claimed.get(k), ensure_ascii=False)[:80],
                  "| history:", json.dumps(rebuilt.get(k), ensure_ascii=False)[:80])
    return 1


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--endpoint")
    p.add_argument("--month", help="YYYY-MM")
    p.add_argument("--history", required=True, help="JSON from GET /history?endpoint=...")
    p.add_argument("--prev", help="previous month's ring file for this endpoint")
    p.add_argument("--witness", action="append", help="third-party witness record(s), repeatable")
    p.add_argument("--witness-dir", help="directory with batches/<n>.json and records/<sha>, every hash checked")
    p.add_argument("--batches-to", type=int, help="last ledger entry to read from --witness-dir (rings/<month>.inputs.json names it)")
    p.add_argument("--columns", choices=["v1", "v1.1"], help="default: what the month is published under")
    p.add_argument("--out", default="rings")
    p.add_argument("--force", action="store_true")
    p.add_argument("--verify", help="ring file to verify against --history")
    a = p.parse_args()
    if a.verify:
        sys.exit(cmd_verify(a))
    if not a.month or not re.match(r"^\d{4}-\d{2}$", a.month):
        raise SystemExit("--month YYYY-MM required")
    cmd_make(a)


if __name__ == "__main__":
    main()
