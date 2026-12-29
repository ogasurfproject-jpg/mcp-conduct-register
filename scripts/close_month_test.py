#!/usr/bin/env python3
"""Break this repository's rings in a copy, one thing at a time, and see that close_month.py says so. Offline."""
import json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = []


def run(root, mode, today):
    p = subprocess.run([sys.executable, os.path.join(root, "scripts", "close_month.py"), mode, "--root", root, "--today", today],
                       capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def copy():
    d = os.path.join(tempfile.mkdtemp(), "r")
    os.makedirs(d)
    for n in ("history", "rings", "witness", "scripts"):
        shutil.copytree(os.path.join(ROOT, n), os.path.join(d, n))
    # The tests stand still in time: only the months up to 2026-11 are kept, whatever this repository holds by now.
    for base, _, files in os.walk(os.path.join(d, "rings")):
        for f in files:
            if f[:4].isdigit() and f[:7] > "2026-11":
                os.remove(os.path.join(base, f))
    return d


def case(name, ok, detail=""):
    R.append(bool(ok))
    print("%s  %s%s" % ("ok  " if ok else "NG  ", name, "" if ok else "\n      " + detail.strip()[-600:]))


def edit(path, f):
    with open(path, "rb") as h:
        b = h.read()
    with open(path, "wb") as h:
        h.write(f(b))


DAY = "2026-12-29"
RING = "rings/gate-horizonshield-dev-mcp/2026-10.json"
d = copy()
rc, out = run(d, "--check", DAY)
case("the repository as it stands rebuilds every ring", rc == 0 and "RED" not in out, out)

d = copy(); os.remove(os.path.join(d, "rings/gate-horizonshield-dev-mcp/2026-11.json"))
rc, out = run(d, "--check", DAY)
case("a missing ring of a closed month is red", rc == 1 and "gate-horizonshield-dev-mcp has no ring for 2026-11" in out, out)
rc, out = run(d, "--build", DAY)
case("and the build makes the same bytes again", rc == 0 and open(os.path.join(d, "rings/gate-horizonshield-dev-mcp/2026-11.json"), "rb").read()
     == open(os.path.join(ROOT, "rings/gate-horizonshield-dev-mcp/2026-11.json"), "rb").read(), out)

d = copy(); edit(os.path.join(d, RING), lambda b: b.replace(b'"instants_reached": 19', b'"instants_reached": 25'))
rc, out = run(d, "--check", DAY)
case("a ring with a better number does not rebuild", rc == 1 and "2026-10 does not rebuild" in out, out)
before = open(os.path.join(d, RING), "rb").read(); os.remove(os.path.join(d, "rings/2026-10.sha256"))
rc, out = run(d, "--build", DAY)
case("the build does not write over a ring that is there", rc != 0 and open(os.path.join(d, RING), "rb").read() == before, out)


def drop_entry(b):
    j = json.loads(b); k = [i for i, e in enumerate(j["entries"]) if e["at"].startswith("2026-10-28")][0]
    del j["entries"][k]
    return json.dumps(j).encode()


d = copy(); edit(os.path.join(d, "history/gate-horizonshield-dev-mcp.json"), drop_entry)
rc, out = run(d, "--check", DAY)
case("a day taken out of the history is red twice: the ring, and the inputs file", rc == 1 and "2026-10 does not rebuild" in out
     and "the history records are not the ones" in out, out)

inp = json.load(open(os.path.join(ROOT, "rings/2026-10.inputs.json")))
d = copy(); os.remove(os.path.join(d, "witness/records", inp["witness"]["records"][0]))
rc, out = run(d, "--check", DAY)
case("a witness record that is gone stops the check", rc == 1 and "would hide a witness" in out, out)
d = copy(); edit(os.path.join(d, "witness/records", inp["witness"]["records"][0]), lambda b: b + b" ")
rc, out = run(d, "--check", DAY)
case("a witness record with one byte more stops the check", rc == 1 and "does not hash to its own name" in out, out)

late = json.dumps({"schema": "jidec-path-v1", "purpose": "a2a-conduct-walk-v1: https://gate.horizonshield.dev/mcp", "walked_at": "2026-10-30T00:00:00Z",
                   "base": "https://gate.horizonshield.dev", "nodes": [{"n": 0, "request": {"url": "https://gate.horizonshield.dev/mcp"}}],
                   "verdict": {"ok": False}, "witness": {"name": "late", "vantage": ""}}).encode()
import hashlib
h = hashlib.sha256(late).hexdigest()
d = copy(); open(os.path.join(d, "witness/records", h), "wb").write(late)
open(os.path.join(d, "witness/batches/999999.json"), "w").write(json.dumps({"schema": "nenrin-witness-batch-v1", "count": 1, "records": [
    {"sha": h, "purpose": "x", "witness_name": "late", "vantage": "", "signed": False}]}))
rc, out = run(d, "--check", DAY)
case("a walk of October that is filed after the ring was made does not change the ring", rc == 0, out)

d = copy(); edit(os.path.join(d, "rings/2026-10.sha256"), lambda b: b.split(b"\n", 1)[1])
rc, out = run(d, "--check", DAY)
case("a list that leaves out a ring is red", rc == 1 and "rings/2026-10.sha256 does not list" in out, out)
d = copy(); os.remove(os.path.join(d, "rings/2026-10.inputs.json"))
rc, out = run(d, "--check", DAY)
case("a month without its inputs file is red", rc != 0, out)

d = copy()
for f in ("rings/2026-11.sha256", "rings/2026-11.inputs.json"):
    os.remove(os.path.join(d, f))
os.remove(os.path.join(d, "rings/gate-horizonshield-dev-mcp/2026-11.json"))
edit(os.path.join(d, "witness/copy.json"), lambda b: json.dumps(dict(json.loads(b), mirrored_at="2026-12-01T03:17:00Z")).encode())
rc, out = run(d, "--build", DAY)
case("a month is not closed on a copy of the ledger that may miss its last day", rc == 1 and "not yet, the copy of the ledger" in out
     and not os.path.exists(os.path.join(d, "rings/2026-11.sha256")), out)

d = copy(); os.remove(os.path.join(d, "rings/2026-11.sha256.ots"))
case("a list without its proof of time is red from the sixth on", run(d, "--check", "2026-12-05")[0] == 0
     and "rings/2026-11.sha256 has no proof of time" in run(d, "--check", "2026-12-06")[1])
d = copy(); shutil.copy(os.path.join(d, "rings/2026-10.sha256.ots"), os.path.join(d, "rings/2026-11.sha256.ots"))
rc, out = run(d, "--check", DAY)
case("a proof of time about another list is red", rc == 1 and "rings/2026-11.sha256.ots is not about this list" in out, out)

# The first month under the columns of conduct-v1 section 11.8 is December, built here from what the history holds so far.
d = copy()


def fetched(b):
    j = json.loads(b)
    j["archive"]["last_fetch_at"] = "2027-01-02T18:45:00Z"
    return json.dumps(j).encode()


for f in sorted(os.listdir(os.path.join(d, "history"))):
    edit(os.path.join(d, "history", f), fetched)
edit(os.path.join(d, "witness/copy.json"), lambda b: json.dumps(dict(json.loads(b), mirrored_at="2027-01-02T03:17:00Z")).encode())
rc, out = run(d, "--build", "2027-01-03")
p = os.path.join(d, "rings/gate-horizonshield-dev-mcp/2026-12.json")
j = json.load(open(p)) if os.path.exists(p) else {}
case("December is the first month under the columns of section 11.8", rc == 0 and "witnesses_signed" in j and "wait for a second" not in j["limits"]
     and json.load(open(os.path.join(d, "rings/2026-12.inputs.json")))["columns"] == "v1.1"
     and "witnesses_signed" not in json.load(open(p.replace("2026-12", "2026-11"))), out)

# second_builder.py: the other implementation is played by this one's own output, and then spoiled.
sb = lambda ours, theirs: subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "second_builder.py"), "--root", d, "--ours", ours,
                                          "--theirs", theirs], capture_output=True, text=True)
ours, theirs = os.path.join(d, "ours"), os.path.join(d, "theirs")
subprocess.run([sys.executable, os.path.join(d, "scripts", "close_month.py"), "--out", ours, "--root", d], check=True, capture_output=True)
shutil.copytree(ours, theirs)
q = sb(ours, theirs)
case("a second builder with the same bytes is green, over both sets of columns", q.returncode == 0 and "every published ring" in q.stdout, q.stdout + q.stderr)
t = os.path.join(theirs, "v1.1/gate-horizonshield-dev-mcp/2026-12.json")
edit(t, lambda b: b.replace(b'"witnesses": ', b'"witnesses": 1'))
q = sb(ours, theirs)
case("one number that differs is red", q.returncode == 1 and "2026-12" in q.stdout, q.stdout + q.stderr)
os.remove(t); q = sb(ours, theirs)
case("a ring that the second builder left out is red", q.returncode == 1 and "did not build" in q.stdout, q.stdout + q.stderr)
shutil.rmtree(theirs); q = sb(ours, theirs)
case("a second builder that wrote nothing is red", q.returncode == 1, q.stdout + q.stderr)

d = copy()
case("on 5 January December is not red yet, on 6 January it is", run(d, "--check", "2027-01-05")[0] == 0
     and "no ring for 2026-12" in run(d, "--check", "2027-01-06")[1])

print("%d of %d" % (sum(R), len(R)))
sys.exit(0 if all(R) else 1)
