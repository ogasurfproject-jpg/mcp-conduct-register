#!/usr/bin/env python3
"""Adversary for nenrin-ring-v1. Offline, deterministic. Run: python3 ring_redteam.py"""

import copy, json, hashlib, re
from make_ring import build_ring, ring_bytes, canonical, sha256_hex, dedupe

R = []
def case(kind, name, ok, detail=""):
    R.append((kind, name, bool(ok), str(detail)))

EP = "https://target.test/mcp"
def ent(day, status="verified", reachable=True, mh="aaaa", consent="well_known", det_measured=True, sha=None):
    return {
        "at": "2026-08-%02dT18:00:00.000Z" % day, "status": status, "reachable": reachable,
        "record_sha256": sha or hashlib.sha256(("r%d%s" % (day, status)).encode()).hexdigest(),
        "consent_source": consent,
        "conditions": {"determinism": {"pass": det_measured, "measured": det_measured, "transport": False, "reason": "x"}},
        "surface": {"manifest_hash": mh, "names_hash": "n", "canonicalization": "rfc8785-jcs"} if mh else None,
    }

H = [ent(1), ent(8), ent(15, status="pending", reachable=False, mh=None), ent(22, mh="bbbb"), ent(29, mh="bbbb")]
ring = build_ring(EP, "2026-08", H)

# --- control ------------------------------------------------------------------
case("control", "counts are what the history says",
     ring["instants_sampled"] == 5 and ring["instants_reached"] == 4, json.dumps(ring["instants_by_status"]))
case("control", "surface change is dated and names both hashes",
     ring["surface_changes"] == [{"at": H[3]["at"], "from": "aaaa", "to": "bbbb"}], str(ring["surface_changes"]))
case("control", "distinct manifest hashes, in order of first sight", ring["manifest_hashes_observed"] == ["aaaa", "bbbb"])
case("control", "same history in any order gives byte-identical ring",
     ring_bytes(build_ring(EP, "2026-08", list(reversed(H)))) == ring_bytes(ring), "")

# --- attack: inflate ----------------------------------------------------------
dup = H + [copy.deepcopy(H[0])]
case("attack", "the same measurement pasted twice counts once",
     build_ring(EP, "2026-08", dup)["instants_sampled"] == 5, "")
wrong_month = H + [ent(3)]; wrong_month[-1]["at"] = "2026-09-03T18:00:00.000Z"
case("attack", "an instant from another month is excluded, not pulled in to pad the count",
     build_ring(EP, "2026-08", wrong_month)["instants_sampled"] == 5, "")
no_reach = [ent(d, reachable=None) for d in range(1, 6)]
case("attack", "reachable null (instrument failure) is not counted as reached",
     build_ring(EP, "2026-08", no_reach)["instants_reached"] == 0, "")

# --- attack: hide -------------------------------------------------------------
case("attack", "an instant with no surface cannot smuggle a fake hash in",
     "None" not in json.dumps(ring["manifest_hashes_observed"]) and len(ring["manifest_hashes_observed"]) == 2, "")
r2 = build_ring(EP, "2026-08", [ent(1, det_measured=False), ent(8, det_measured=False)])
case("attack", "unmeasured determinism is named in limits, never folded into a pass",
     "not measured on 2 of 2" in r2["limits"], r2["limits"][:80])

# --- attack: score creep ------------------------------------------------------
txt = canonical(ring)
case("attack", "no rate, score, ratio, percent or rank appears anywhere in the ring",
     not re.search(r'"(rate|score|ratio|percent|pct|rank|uptime)"', txt) and "%" not in txt, "")

# --- attack: chain ------------------------------------------------------------
prev = build_ring(EP, "2026-07", [ent(20)]); prev_sha = sha256_hex(ring_bytes(prev))
chained = build_ring(EP, "2026-08", H, prev_ring=prev)
case("control", "prev_ring_sha256 equals sha256 of the previous ring FILE (the anchored hash), not of some other serialisation",
     chained["prev_ring_sha256"] == prev_sha and prev_sha != sha256_hex(canonical(prev).encode()), "")
forged = copy.deepcopy(prev); forged["instants_sampled"] = 999
case("attack", "editing last month's ring breaks this month's chain link",
     build_ring(EP, "2026-08", H, prev_ring=forged)["prev_ring_sha256"] != prev_sha, "")
import os, tempfile
from make_ring import load_prev
tmpd = tempfile.mkdtemp(); pp = os.path.join(tmpd, "prev.json")
open(pp, "wb").write(ring_bytes(prev)); load_prev(pp)
open(pp, "w").write(json.dumps(prev))
try:
    load_prev(pp); refused = False
except SystemExit:
    refused = True
case("attack", "a reformatted previous ring (same content, different bytes) is refused as --prev, so file sha and chain sha cannot silently diverge", refused)
case("control", "the first ring has no predecessor and says so", ring["prev_ring_sha256"] is None and ring["prev_ring"] is None)

# --- witnesses ----------------------------------------------------------------
case("control", "with the gate alone, witnesses is 1 and limits says no discrepancy was possible",
     ring["witnesses"] == 1 and "one witness only" in ring["limits"], "")
w = {"at": "2026-08-10T00:00:00Z", "witness": {"name": "peer.example", "vantage": "eu-west"}, "discrepancy_sha256": "d1"}
r3 = build_ring(EP, "2026-08", H, witness_records=[w, w])
case("control", "a second witness is counted once, its discrepancy is listed once",
     r3["witnesses"] == 2 and r3["discrepancies"] == ["d1"] and "one witness only" not in r3["limits"], "")
wbad = {"at": "2026-08-10T00:00:00Z", "witness": {"vantage": "nowhere"}}
case("attack", "a witness record without a name is not a witness", build_ring(EP, "2026-08", H, witness_records=[wbad])["witnesses"] == 1)
wold = dict(w); wold["at"] = "2026-07-10T00:00:00Z"
case("attack", "a witness record from another month does not count this month",
     build_ring(EP, "2026-08", H, witness_records=[wold])["witnesses"] == 1)

# ledger-shaped records (what GET /witness/{sha} and a nenrin-witness-batch entry actually hold)
def walk(base, ok=True, name="peer.example", at="2026-08-12T00:00:00Z"):
    return {"schema": "jidec-path-v1", "purpose": "monthly walk", "walked_at": at, "base": base,
            "nodes": [{"kind": "fetch", "n": 0, "request": {"method": "POST", "url": base + "/mcp"}, "response": {"status": 200}}],
            "assertions": [{"claim": "tools/list answers", "result": ok}], "verdict": {"ok": ok},
            "witness": {"name": name, "vantage": "eu-west"}}
def stored(wk, sha="s1"):
    return {"sha": sha, "witness_name": wk["witness"]["name"], "vantage": "eu-west", "signed": False,
            "submitted_at": "2026-08-12T00:05:00Z", "record_canonical": json.dumps(wk)}
r4 = build_ring(EP, "2026-08", H, witness_records=[stored(walk("https://target.test"))])
case("control", "a ledger-shaped witness record (jidec-path-v1 walk) is counted, by walked_at and witness.name",
     r4["witnesses"] == 2 and r4["discrepancies"] == [], json.dumps(r4["witness_identities"]))
r5 = build_ring(EP, "2026-08", H, witness_records=[stored(walk("https://somebody-else.test"))])
case("attack", "a walk of somebody else's service does not count as a witness of this endpoint",
     r5["witnesses"] == 1, "")
r6 = build_ring(EP, "2026-08", H, witness_records=[stored(walk("https://target.test", ok=False), sha="d9")])
case("control", "a walk whose verdict is not ok is a discrepancy, listed by the record's sha",
     r6["witnesses"] == 2 and r6["discrepancies"] == ["d9"], json.dumps(r6["discrepancies"]))
r7 = build_ring(EP, "2026-08", H, witness_records=[stored(walk("https://target.test", at="2026-07-30T00:00:00Z"))])
case("attack", "walked_at decides the month, not submitted_at; a July walk submitted in August stays in July",
     r7["witnesses"] == 1, "")

# --- conduct-v1.1 columns (2026-09-07): September on; August bytes untouched -----
def ent9(day, derived=None, **kw):
    e = ent(day, **kw); e["at"] = "2026-09-%02dT18:00:00.000Z" % day
    if derived is not None:
        e["coordinate_derivation"] = {"derived": derived, "reason_code": None if derived else "tips_unavailable"}
    return e
H9 = [ent9(1, derived=False), ent9(2, derived=True), ent9(3, derived=True), ent9(4)]
def walk9(base, ok=True, name="peer.example", at="2026-09-12T00:00:00Z", mode=None):
    w = walk(base, ok=ok, name=name, at=at)
    if mode:
        w["mode"] = mode; w["establishes"] = ["x"]; w["does_not_establish"] = ["y"]
        if mode == "commitment":
            w.pop("nodes"); w.pop("assertions"); w.pop("verdict"); w["commitment"] = "c" * 64
            w["purpose"] = "a2a-conduct-walk-v1: " + base + "/mcp"
    return w
def stored9(wk, sha, signed_domain=None, counted=True, mode=None):
    s = stored(wk, sha=sha); s["submitted_at"] = wk["walked_at"]
    if signed_domain: s["signed_domain"] = signed_domain; s["signed"] = True
    if mode: s["mode"] = mode
    if not counted: s["counted"] = False
    return s
aug = build_ring(EP, "2026-08", H, witness_records=[stored(walk("https://target.test"))])
case("control", "an August ring carries no v1.1 key: anchored rings still verify byte for byte",
     all(k not in aug for k in ("witnesses_signed", "witnesses_unsigned", "instants_derived", "walked_as_witness")), json.dumps(sorted(aug.keys()))[:80])
sep = build_ring(EP, "2026-09", H9, columns="v1.1", witness_records=[
    stored9(walk9("https://target.test", name="Signed Peer"), "s1", signed_domain="peer.example"),
    stored9(walk9("https://target.test", name="Unsigned Peer"), "u1"),
])
case("control", "a September ring has the two witness columns and the coordinate counts",
     sep["witnesses"] == 3 and sep["witnesses_signed"] == 1 and sep["witnesses_unsigned"] == 1
     and sep["instants_derived"] == 2 and sep["instants_legacy"] == 1 and sep["instants_no_coordinate_block"] == 1,
     json.dumps({k: sep[k] for k in ("witnesses", "witnesses_signed", "witnesses_unsigned", "instants_derived", "instants_legacy", "instants_no_coordinate_block")}))
case("control", "the September ring says the columns count third parties and that unsigned witnesses are counted by name",
     "third parties only" in sep["limits"] and "counted by the name they gave" in sep["limits"], sep["limits"][-120:])
flood = [stored9(walk9("https://target.test", ok=False, name="Sock " + str(i), at="2026-09-12T00:00:%02dZ" % i), "f%d" % i) for i in range(20)]
fl = build_ring(EP, "2026-09", H9, columns="v1.1", witness_records=flood)
case("attack", "twenty unsigned sock names on one day: v1 discrepancies keep every sha, the unsigned column stays unsigned, the signed column stays empty",
     len(fl["discrepancies"]) == 20 and fl["witnesses_unsigned"] == 20 and fl["witnesses_signed"] == 0 and fl["discrepancies_signed"] == [] and len(fl["discrepancies_unsigned"]) == 20,
     json.dumps({"disc": len(fl["discrepancies"]), "unsigned": fl["witnesses_unsigned"], "signed": fl["witnesses_signed"]}))
same = [stored9(walk9("https://target.test", ok=False, name="One Name", at="2026-09-12T00:00:%02dZ" % i), "o%d" % i, counted=(i == 0)) for i in range(20)]
sm = build_ring(EP, "2026-09", H9, columns="v1.1", witness_records=same)
case("attack", "twenty FAIL records from one name on one day: one witness, one counted discrepancy in the column, all twenty shas kept under v1 discrepancies",
     sm["witnesses_unsigned"] == 1 and len(sm["discrepancies_unsigned"]) == 1 and len(sm["discrepancies"]) == 20,
     json.dumps({"unsigned": sm["witnesses_unsigned"], "disc_unsigned": len(sm["discrepancies_unsigned"]), "disc_v1": len(sm["discrepancies"])}))
cmt = build_ring(EP, "2026-09", H9, columns="v1.1", witness_records=[stored9(walk9("https://target.test", mode="commitment"), "k1", mode="commitment")])
case("control", "a commitment record is counted as unrevealed and in neither witness column",
     cmt["commitments_unrevealed"] == 1 and cmt["witnesses_signed"] == 0 and cmt["witnesses_unsigned"] == 0 and cmt["witnesses"] == 2,
     json.dumps({"c": cmt["commitments_unrevealed"], "w": cmt["witnesses"]}))
waw = build_ring(EP, "2026-09", H9, columns="v1.1", witness_records=[
    stored9(walk9("https://somebody-else.test", name="target operator"), "w1", signed_domain="target.test"),
    stored9(walk9("https://another.test", name="target operator"), "w2", signed_domain="target.test"),
    stored9(walk9("https://third.test", name="target operator"), "w3", signed_domain="target.test", counted=False),
])
case("control", "walked_as_witness counts the counted walks this endpoint's domain filed about others, and none of them as witnesses of itself",
     waw["walked_as_witness"] == 2 and waw["witnesses"] == 1, json.dumps({"waw": waw["walked_as_witness"], "w": waw["witnesses"]}))
case("control", "same September inputs in any order give byte-identical bytes",
     ring_bytes(build_ring(EP, "2026-09", list(reversed(H9)), columns="v1.1", witness_records=list(reversed(flood)))) == ring_bytes(fl), "")

# --- the first months with outside witnesses (2026-12-29) -------------------------
# The September ring was built late, from real records, and four faults came out before it was published.
served = {"status": "anchored", "sha": "a" * 64, "ledger_entry": 9, "url": "https://ledger.test/ledger/9",
          "record": stored9(walk9("https://target.test", name="peer"), "a" * 64, signed_domain="peer.example"), "responses": []}
def v1(recs, month="2026-09", h=H9):
    return build_ring(EP, month, h, witness_records=recs)
case("attack", "a record exactly as GET /witness/{sha} answers for an anchored walk (one level down) is counted, not dropped in silence",
     v1([served])["witnesses"] == 2 and "one witness only" not in v1([served])["limits"], v1([served])["limits"][:90])
two = [stored9(walk9("https://target.test", name="peer"), "b1"), stored9(walk9("https://target.test", name="peer", at="2026-09-13T00:00:00Z"), "b2")]
w2 = json.loads(two[1]["record_canonical"]); w2["witness"]["vantage"] = "another machine"; two[1]["record_canonical"] = json.dumps(w2)
case("attack", "one name from two machines is one witness, with the vantage it gave first",
     v1(two)["witnesses"] == 2 and v1(two)["witness_identities"][1]["vantage"] == "eu-west"
     and ring_bytes(v1(two)) == ring_bytes(v1(list(reversed(two)))), json.dumps(v1(two)["witness_identities"]))
own = stored9(walk9("https://target.test", name="HORIZON SHIELD self-witness (github runner)"), "c1")
own2 = stored9(walk9("https://target.test", name="somebody"), "c2", signed_domain="gate.horizonshield.dev")
case("attack", "a month in which only the operator's own clients walked says that no third party did",
     "no third party measured" in v1([own, own2])["limits"] and v1([own, own2])["witnesses"] == 3, v1([own, own2])["limits"][:80])
mix = v1([own, served])["limits"]
case("control", "with an outside witness beside the operator's own, the ring says how many of each",
     "1 domain that signed and 0 names that did not" in mix and "1 of the witnesses is run by the gate's own operator" in mix, mix[:200])
five = [stored9(walk9("https://target.test", name="Name %d" % i), "e%d" % i, signed_domain="peer.example") for i in range(5)]
case("attack", "five names under one signing domain are five names and one domain, and the ring says so",
     v1(five)["witnesses"] == 6 and "1 domain that signed" in v1(five)["limits"], v1(five)["limits"][:120])
near = stored9(walk9("https://target.test", name="x"), "c3", signed_domain="nothorizonshield.dev")
case("control", "a domain that only ends in the same letters is a third party", "1 domain that signed" in v1([near])["limits"])
salt = walk9("https://target.test", mode="commitment", name="gate"); salt["purpose"] = "nenrin-instant-commitment-v1: w1"
case("attack", "a commitment to something else than a walk (a salt, an answer) makes nobody a witness",
     v1([stored9(salt, "s9", mode="commitment")])["witnesses"] == 1
     and build_ring(EP, "2026-09", H9, columns="v1.1", witness_records=[stored9(salt, "s9", mode="commitment")])["commitments_unrevealed"] == 0)
c11 = build_ring(EP, "2026-09", H9, columns="v1.1", witness_records=[own, own2, served])
case("attack", "the v1.1 columns count third parties only, so the operator's own clients are in neither",
     c11["witnesses_signed"] == 1 and c11["witnesses_unsigned"] == 0 and c11["witnesses"] == 4,
     json.dumps({k: c11[k] for k in ("witnesses", "witnesses_signed", "witnesses_unsigned")}))
case("control", "a month from 2026-09 is published under the v1 columns until a second implementation agrees, and says so",
     "witnesses_signed" not in v1([]) and "published under the v1 columns" in v1([])["limits"] and "v1 columns" not in ring["limits"])

def un9(day, reason, reachable=True):
    e = ent9(day); e["reachable"] = reachable; e["conditions"]["determinism"] = {"pass": False, "measured": False, "reason": reason}
    return e
NOCONSENT = "not measured: measuring determinism requires calling one of your tools, and this gate does not call tools on a server without the owner's consent."
RELAY = "not measured: the tool list could not be read because the gate's relay path was unavailable, so there was nothing to test determinism against"
ECHO = "not measured: every tool tried (3 of 9) answered empty arguments with an error, so there was no output to compare."
lim = v1([], h=[un9(1, RELAY, None), un9(2, RELAY, None), un9(3, NOCONSENT), un9(4, ECHO), ent9(5)])["limits"]
case("attack", "a failure of the gate's own instrument is not blamed on the owner's consent",
     "on 2 of 5 instants the gate's own instrument failed" in lim
     and "4 of 5 instants (2 because the gate's own instrument failed, 1 without the owner's consent to call a tool, 1 for the reason the record gives)" in lim, lim[-420:])
case("control", "the August wording stays as it was anchored",
     "not measured on 2 of 2 instants (no owner consent to call a tool)" in r2["limits"], r2["limits"][:200])
ownfail = stored9(walk9("https://target.test", ok=False, name="HORIZON SHIELD self-witness (github runner)"), "f1")
outfail = stored9(walk9("https://target.test", ok=False, name="peer"), "f2", signed_domain="peer.example")
case("control", "a discrepancy keeps its place whoever filed it, and the ring says how many came from a third party",
     v1([ownfail])["discrepancies"] == ["f1"] and "0 of the discrepancies were filed by a third party" in v1([ownfail])["limits"]
     and "1 of the discrepancies was filed by a third party" in v1([ownfail, outfail])["limits"], v1([ownfail, outfail])["limits"][:300])

import make_ring as M
def refused(f, *a):
    try:
        f(*a)
    except SystemExit as e:
        return str(e)
    return ""
def wdir(records, drop=None, spoil=None, count=None, twice=False):
    d = tempfile.mkdtemp(); os.makedirs(d + "/batches"); os.makedirs(d + "/records"); rows = []
    for i, wk in enumerate(records):
        b = json.dumps(wk).encode(); sha = sha256_hex(b); rows.append({"sha": sha, "purpose": wk["purpose"], "witness_name": wk["witness"]["name"], "vantage": "", "signed": False})
        if i != drop:
            open(d + "/records/" + sha, "wb").write(b + (b" " if i == spoil else b""))
    batch = {"schema": "nenrin-witness-batch-v1", "count": len(rows) if count is None else count, "records": rows}
    open(d + "/batches/7.json", "w").write(json.dumps(batch))
    if twice:
        open(d + "/batches/8.json", "w").write(json.dumps(batch))
    return d
W3 = [walk9("https://target.test", name="p%d" % i) for i in range(3)] + [walk9("https://target.test", name="late", at="2026-10-02T00:00:00Z")]
got, bat = M.load_witness_dir(wdir(W3), "2026-09")
case("control", "a directory of ledger bytes gives every record of the month, and the batch that carried them",
     len(got) == 3 and [n for n, _ in bat] == [7] and v1(got)["witnesses"] == 4)
case("attack", "a record that the batch names and the directory lacks stops the build", "missing" in refused(M.load_witness_dir, wdir(W3, drop=1), "2026-09"))
case("attack", "a record with one byte more stops the build", "does not hash" in refused(M.load_witness_dir, wdir(W3, spoil=2), "2026-09"))
case("attack", "a batch that states another count stops the build", "says 5 records" in refused(M.load_witness_dir, wdir(W3, count=5), "2026-09"))
case("attack", "the same record under two batches stops the build", "is in batch" in refused(M.load_witness_dir, wdir(W3, twice=True), "2026-09"))
case("attack", "a directory without a batch stops the build", "holds no batch" in refused(M.load_witness_dir, tempfile.mkdtemp(), "2026-09"))
pn = os.path.join(tmpd, "nameless.json"); open(pn, "w").write(json.dumps({"record": {"sha": "x"}}))
class A: witness = [pn]; witness_dir = None
case("attack", "a witness file that this builder cannot read stops it, so a witness is never lost without a word", "names no witness" in refused(M.witness_args, A, "2026-09"))

# --- misclass -----------------------------------------------------------------
empty = build_ring(EP, "2026-08", [])
case("misclass", "a month with nothing measured still produces a ring, and says it is a gap",
     empty["instants_sampled"] == 0 and "recorded gap" in empty["limits"], "")

# --- residual -----------------------------------------------------------------
case("residual", "a ring cannot tell a shim that answered every instant from an honest server",
     ring["instants_reached"] == 4, "conduct facts only. Quality is not measured and the spec never claimed it was.")
case("residual", "the ring trusts the history export; a tampered export makes a tampered ring",
     True, "which is why record_sha256_first and _last are carried, so the export can be checked against the gate")

# --- report -------------------------------------------------------------------
k = {}
for kind, _n, ok, _d in R:
    a, b = k.get(kind, (0, 0)); k[kind] = (a + (1 if ok else 0), b + 1)
print("--- 種別 ---")
for kind in ("attack", "control", "misclass", "residual"):
    if kind in k: print("  %-10s %d / %d" % (kind, k[kind][0], k[kind][1]))
print()
for kind, n, ok, d in R:
    if not ok: print("  NG  [%s] %s\n      %s" % (kind, n, d))
passed = sum(1 for _k, _n, ok, _d in R if ok)
print("=== %d / %d 合格 (nenrin-ring-v1) ===" % (passed, len(R)))
if passed == len(R): print("数えるだけ。率も点も順位も出さん。前の輪の hash を次の輪が持つ。")
raise SystemExit(0 if passed == len(R) else 1)
