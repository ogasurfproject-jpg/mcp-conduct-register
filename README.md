# MCP Conduct Register

> Part of **[Awesome HORIZON SHIELD](https://github.com/ogasurfproject-jpg/awesome-horizon-shield)** — the checkable index of every dataset, MCP server and ledger we run.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.21970931.svg)](https://doi.org/10.5281/zenodo.21970931)
[![Rebuilt daily from a public API](https://img.shields.io/badge/rebuilt-daily%20from%20a%20public%20API-2f6feb)](https://gate.horizonshield.dev/register)
[![Rows chosen by](https://img.shields.io/badge/rows%20chosen%20by-nobody-6e7681)](https://github.com/ogasurfproject-jpg/mcp-conduct-register/blob/main/scripts/build_register.py)
[![Atom feed](https://img.shields.io/badge/feed-atom-e36209)](https://raw.githubusercontent.com/ogasurfproject-jpg/mcp-conduct-register/main/feed.xml)
[![License MIT](https://img.shields.io/badge/license-MIT-2ea043)](https://opensource.org/licenses/MIT)

**MCP Conduct Register is a machine generated public record of how Model Context Protocol servers
behaved when they were measured.** It is not a curated list of good servers. Nobody selects the rows,
placement cannot be bought, and records that embarrass the operator are retained because the code
contains no route for removing them.

**This is not a curated list of good servers. It is a record of what was measured.**

Nobody chose these rows. They are generated from a public API once a day by a script in this
repository, and the script has no opinion. A row appears because an endpoint is on the
measurement schedule, not because anyone liked it. A green row means the conditions that were
measured passed on that date. It does not mean the numbers a server returns are correct, or
that the business behind it is any good.

Absence is not a negative verdict. An endpoint that is not here has simply never been measured here.

## Why this exists

An agent choosing between tens of thousands of MCP servers can only read what each vendor wrote
about itself. This register adds the missing layer: records of conduct that the vendor did not
author and cannot delete.

Every verdict carries a `record_sha256` that anyone can recompute from the published bytes.
The measurement code, the gate that runs it, and this generator are all public.

<!-- REGISTER:START -->
Generated from <https://gate.horizonshield.dev/register> at 2026-12-29 02:03 UTC.

**43 rows.** Nobody chose them. This table is written by a script, not a person.

| Server | Endpoint | Latest verdict | Measured | Public measurements | record_sha256 | History |
|---|---|---|---|---|---|---|
| KIRA fair price audit (the flagship MCP server)<br><sub>KIRA適正診断</sub> | `https://mcp.horizonshield.dev/mcp` | verified | 2026-12-28 | 140 | `e266dbe17c9e` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fmcp.horizonshield.dev%2Fmcp) |
| YAKUMO verified contractor directory<br><sub>YAKUMO加盟店ディレクトリ</sub> | `https://hearing.horizonshield.dev/mcp` | verified | 2026-12-28 | 140 | `4b1824c7d2ab` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fhearing.horizonshield.dev%2Fmcp) |
| KIRA intake desk for renovation questions<br><sub>KIRA相談窓口</sub> | `https://web.horizonshield.dev/mcp` | verified | 2026-12-28 | 140 | `d34d6b0c1af5` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fweb.horizonshield.dev%2Fmcp) |
| JIDEC, the Bitcoin anchored public ledger<br><sub>JIDEC 公開検証台帳</sub> | `https://jidec.horizonshield.dev/mcp` | pending | 2026-12-28 | 138 | `0b42b81c5ee5` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fjidec.horizonshield.dev%2Fmcp) |
| Reform Shokunin Co., Ltd. (member No.001, Aichi)<br><sub>リフォーム職人株式会社（加盟No.001）</sub> | `https://p001.horizonshield.dev/mcp` | verified | 2026-12-28 | 140 | `72d79e6f0b5b` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fp001.horizonshield.dev%2Fmcp) |
| Mineo Toyo Juki Co., Ltd. (member No.002)<br><sub>ミネオトーヨー住器株式会社（加盟No.002）</sub> | `https://p002.horizonshield.dev/mcp` | verified | 2026-12-28 | 140 | `b62c1d0598dc` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fp002.horizonshield.dev%2Fmcp) |
| The verification gate, measuring itself<br><sub>検証ゲート（この検査機自身）</sub> | `https://gate.horizonshield.dev/mcp` | verified | 2026-12-28 | 140 | `afa1a5010b71` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fgate.horizonshield.dev%2Fmcp) |
| Femtech source registry (verify sources, never diagnose)<br><sub>フェム情報源レジストリ</sub> | `https://femtech.horizonshield.dev/mcp` | verified | 2026-12-28 | 118 | `fbf580a4c70d` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Ffemtech.horizonshield.dev%2Fmcp) |
| Construction cost data (JCCDB for Japan, USCCDB for the United States)<br><sub>建設費データ(JCCDB・USCCDB)</sub> | `https://ccdb.horizonshield.dev/mcp` | pending | 2026-12-28 | 78 | `174639b5ed50` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fccdb.horizonshield.dev%2Fmcp) |
| https://intel.twzrd.xyz/mcp | `https://intel.twzrd.xyz/mcp` | pending | 2026-12-25 | 17 | `50c8c5f4da24` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fintel.twzrd.xyz%2Fmcp) |
| https://integrated-system-gzyu.onrender.com/mcp | `https://integrated-system-gzyu.onrender.com/mcp` | held | 2026-12-28 | 13 | `c1eaf02edbee` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fintegrated-system-gzyu.onrender.com%2Fmcp) |
| https://x402broker.com/mcp | `https://x402broker.com/mcp` | held | 2026-12-28 | 11 | `ba340b72bea0` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fx402broker.com%2Fmcp) |
| https://agentdiet.dev/mcp | `https://agentdiet.dev/mcp` | verified | 2026-12-24 | 12 | `76e3a8cac384` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fagentdiet.dev%2Fmcp) |
| https://assay.agentdiet.dev/mcp | `https://assay.agentdiet.dev/mcp` | held | 2026-12-28 | 11 | `abe758aa9919` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fassay.agentdiet.dev%2Fmcp) |
| https://workflows.agentdiet.dev/mcp | `https://workflows.agentdiet.dev/mcp` | verified | 2026-12-25 | 11 | `de98900d7eab` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fworkflows.agentdiet.dev%2Fmcp) |
| https://preflight.agentdiet.dev/mcp | `https://preflight.agentdiet.dev/mcp` | verified | 2026-12-24 | 10 | `009819de7a6d` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fpreflight.agentdiet.dev%2Fmcp) |
| https://mesh.agentdiet.dev/mcp | `https://mesh.agentdiet.dev/mcp` | verified | 2026-12-25 | 11 | `abd5c913cbc6` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fmesh.agentdiet.dev%2Fmcp) |
| https://mcp-security.agentdiet.dev/mcp | `https://mcp-security.agentdiet.dev/mcp` | verified | 2026-12-25 | 12 | `844c2959b8f7` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fmcp-security.agentdiet.dev%2Fmcp) |
| https://mcp-gateway.agentdiet.dev/mcp | `https://mcp-gateway.agentdiet.dev/mcp` | held | 2026-12-28 | 11 | `0925beed58ca` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fmcp-gateway.agentdiet.dev%2Fmcp) |
| https://rag-diet.agentdiet.dev/mcp | `https://rag-diet.agentdiet.dev/mcp` | verified | 2026-12-27 | 12 | `168a3ec9313c` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Frag-diet.agentdiet.dev%2Fmcp) |
| https://prompt-guard.agentdiet.dev/mcp | `https://prompt-guard.agentdiet.dev/mcp` | verified | 2026-12-24 | 11 | `14386bca28b1` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fprompt-guard.agentdiet.dev%2Fmcp) |
| https://json-repair.agentdiet.dev/mcp | `https://json-repair.agentdiet.dev/mcp` | verified | 2026-12-17 | 11 | `11b1c328b3c3` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fjson-repair.agentdiet.dev%2Fmcp) |
| https://serp-extract.agentdiet.dev/mcp | `https://serp-extract.agentdiet.dev/mcp` | held | 2026-12-28 | 11 | `783674fd6242` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fserp-extract.agentdiet.dev%2Fmcp) |
| https://llms-generator.agentdiet.dev/mcp | `https://llms-generator.agentdiet.dev/mcp` | verified | 2026-12-25 | 11 | `821857dc1c4b` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fllms-generator.agentdiet.dev%2Fmcp) |
| https://github-audit.agentdiet.dev/mcp | `https://github-audit.agentdiet.dev/mcp` | verified | 2026-12-24 | 10 | `487be9d53d56` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fgithub-audit.agentdiet.dev%2Fmcp) |
| https://company-enrich.agentdiet.dev/mcp | `https://company-enrich.agentdiet.dev/mcp` | verified | 2026-12-20 | 9 | `3615bafce474` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fcompany-enrich.agentdiet.dev%2Fmcp) |
| https://sec-intel.agentdiet.dev/mcp | `https://sec-intel.agentdiet.dev/mcp` | verified | 2026-12-19 | 10 | `501c9ec782de` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fsec-intel.agentdiet.dev%2Fmcp) |
| https://domain-osint.agentdiet.dev/mcp | `https://domain-osint.agentdiet.dev/mcp` | verified | 2026-12-20 | 10 | `5c84ec000358` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fdomain-osint.agentdiet.dev%2Fmcp) |
| https://email-verify.agentdiet.dev/mcp | `https://email-verify.agentdiet.dev/mcp` | verified | 2026-12-26 | 13 | `f5149d17a63d` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Femail-verify.agentdiet.dev%2Fmcp) |
| https://arxiv-digest.agentdiet.dev/mcp | `https://arxiv-digest.agentdiet.dev/mcp` | verified | 2026-12-24 | 11 | `46201e0dd014` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Farxiv-digest.agentdiet.dev%2Fmcp) |
| https://shopify-spy.agentdiet.dev/mcp | `https://shopify-spy.agentdiet.dev/mcp` | verified | 2026-12-18 | 9 | `df703241fb68` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fshopify-spy.agentdiet.dev%2Fmcp) |
| https://x402-audit.agentdiet.dev/mcp | `https://x402-audit.agentdiet.dev/mcp` | verified | 2026-12-22 | 9 | `88ece6601ed2` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fx402-audit.agentdiet.dev%2Fmcp) |
| https://onchain-risk.agentdiet.dev/mcp | `https://onchain-risk.agentdiet.dev/mcp` | verified | 2026-12-21 | 11 | `43815d111d39` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fonchain-risk.agentdiet.dev%2Fmcp) |
| https://token-intel.agentdiet.dev/mcp | `https://token-intel.agentdiet.dev/mcp` | verified | 2026-12-26 | 11 | `1d91256f9c76` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Ftoken-intel.agentdiet.dev%2Fmcp) |
| https://polymarket-odds.agentdiet.dev/mcp | `https://polymarket-odds.agentdiet.dev/mcp` | verified | 2026-12-25 | 11 | `78e64298053b` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fpolymarket-odds.agentdiet.dev%2Fmcp) |
| https://defi-yield.agentdiet.dev/mcp | `https://defi-yield.agentdiet.dev/mcp` | verified | 2026-12-24 | 11 | `b57d54dbafaf` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fdefi-yield.agentdiet.dev%2Fmcp) |
| https://hn-pulse.agentdiet.dev/mcp | `https://hn-pulse.agentdiet.dev/mcp` | verified | 2026-12-24 | 11 | `bbde970f5d2a` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fhn-pulse.agentdiet.dev%2Fmcp) |
| https://shopify-intel.agentdiet.dev/mcp | `https://shopify-intel.agentdiet.dev/mcp` | verified | 2026-12-24 | 11 | `db4bea527f99` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fshopify-intel.agentdiet.dev%2Fmcp) |
| https://whale-momentum.agentdiet.dev/mcp | `https://whale-momentum.agentdiet.dev/mcp` | verified | 2026-12-27 | 10 | `674dd5508e26` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fwhale-momentum.agentdiet.dev%2Fmcp) |
| https://alpha-stream.agentdiet.dev/mcp | `https://alpha-stream.agentdiet.dev/mcp` | verified | 2026-12-27 | 12 | `9bd4f05e2c51` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Falpha-stream.agentdiet.dev%2Fmcp) |
| https://mcp-compiler.agentdiet.dev/mcp | `https://mcp-compiler.agentdiet.dev/mcp` | held | 2026-12-28 | 11 | `bc203b59cb9a` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fmcp-compiler.agentdiet.dev%2Fmcp) |
| https://cve-intel.agentdiet.dev/mcp | `https://cve-intel.agentdiet.dev/mcp` | verified | 2026-12-27 | 10 | `8debeeb0a524` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Fcve-intel.agentdiet.dev%2Fmcp) |
| https://lampy.taila7a335.ts.net/mcp | `https://lampy.taila7a335.ts.net/mcp` | pending | 2026-12-20 | 6 | `54dd6ce81632` | [history](https://gate.horizonshield.dev/history?endpoint=https%3A%2F%2Flampy.taila7a335.ts.net%2Fmcp) |

Measured by gate commit `c00c45c08e13`. The commit that produced each verdict is inside the hashed record.

> The public register. Rows are scheduled measurements, not endorsements. An endpoint that is absent has simply never been measured here; absence is NOT a negative verdict. Webhooks are never published. Every stored verdict carries a record_sha256 you can recompute yourself. The operator_label field is a display name assigned by the operator, not a measurement.
<!-- REGISTER:END -->

## Verify any row yourself

```
curl -s "https://gate.horizonshield.dev/history?endpoint=<the endpoint>"
```

Recompute the hash of any record and compare it with the `record_sha256` in the response. If they
disagree, that disagreement is itself worth publishing, and the ledger below will accept it.

## Get listed

Two ways, both free, neither changes the verdict.

**One command:**

```
curl -s -X POST https://gate.horizonshield.dev/watch \
  -H 'content-type: application/json' \
  -d '{"endpoint":"https://your-server/mcp"}'
```

**Or open a pull request** against `requests/` in this repository with a file named after your
server. See CONTRIBUTING.md. A maintainer adds the endpoint to the measurement schedule. Nothing
else about the listing is negotiable, including the verdict.

## Point your agent card at your row (A2A Conduct Extension v1)

An A2A agent can carry its own conduct pointers in its card, under `capabilities.extensions[]`,
with the URI `https://gate.horizonshield.dev/ext/conduct/v1`. The `params` state who pays the
agent (the same `compensation` shape condition 3 has always read, now in the place A2A 1.0
reserves for extension data), which endpoint is measured, where its record on this register
lives, and where a connecting client can file its own walk as a witness
(`POST https://ledger.horizonshield.dev/witness`). The gate reads the declaration from either
place from version 0.3.2; when a card carries both, they must agree.

Declaring the extension changes no verdict. It makes the row findable from the card, and it
makes every client that reads the card a potential second witness in the endpoint's monthly
ring. The specification is served at the URI; a reference walk client is
`workers/hs-ledger/nenrin/a2a-conduct-walk/a2a_conduct_walk.py` in the horizon-shield repository.

## The ledger behind this

Measurements accumulate into monthly rings anchored to Bitcoin through OpenTimestamps. Anyone can
submit an observation of any endpoint as a witness, under their own name and vantage. The operator
holds no veto in code.

- Witness intake, GET returns a self description: <https://ledger.horizonshield.dev/witness>
- The ledger: <https://ledger.horizonshield.dev/ledger>
- Specification, anchored at Bitcoin block 962507: [NENRIN_SPEC_v1](https://github.com/ogasurfproject-jpg/horizon-shield/blob/main/workers/hs-ledger/nenrin/NENRIN_SPEC_v1.md)
- The founding discrepancy record, two witnesses disagreeing about the operator's own server, both correct, anchored at block 962511: [NENRIN_DISCREPANCY_0001](https://github.com/ogasurfproject-jpg/horizon-shield/blob/main/workers/hs-ledger/nenrin/NENRIN_DISCREPANCY_0001.md)

## What this register does not do

It does not rank. It does not score. It does not accept payment for placement, and there is no
placement to buy: the order of the table is the order the API returns. It will not remove an
unflattering record, including about the operator's own servers. The operator is the first test
subject under these rules and the failing records are still here.

## How to cite this register

Archived on Zenodo with a permanent identifier, so a citation survives this repository moving or
disappearing.

```
Oga, Toshikatsu (2026). MCP Conduct Register: a machine generated register of measured MCP server
conduct. Zenodo. https://doi.org/10.5281/zenodo.21970931
```

BibTeX and APA forms are generated by the "Cite this repository" button on GitHub, which reads
`CITATION.cff`. The author is identified by ORCID 0009-0000-9180-903X, so this register sits in the
same record as the open dataset and the preprints it was built from.

When citing a single row rather than the register, cite the endpoint's history URL and the
`record_sha256` of the verdict you are relying on. That pair is enough for a reader to recompute the
record and confirm you quoted it correctly.

## Questions people actually ask

**How is this different from an awesome list?**
An awesome list is a human recommending things. This is a script reporting measurements. No human
chose any row here, and the generator is in this repository so you can check that claim.

**Can I pay to be listed, or to be listed higher?**
No, and there is nothing to buy. The order of the table is the order the API returns. There is no
ranking and no score.

**What does a green row prove?**
That the conditions which were measured passed on that date, from the vantage that measured them.
It does not prove the numbers a server returns are correct, or that the business behind it is
competent, or that it is safe to use.

**What if your own server fails?**
It has, and the record is still published. The gate measures its own endpoint under the same rules.
The founding record of the ledger behind this register is a disagreement between two witnesses about
the operator's own server, in which both witnesses turned out to be correct.

**Can I dispute a verdict?**
Yes, and that is the point. Measure the endpoint yourself and submit your observation to the public
ledger under your own name and vantage. If your report conflicts with this register, the conflict
becomes a permanent citable record. The operator has no veto in code.

**Who runs this?**
Toshikatsu Oga, The HORIZONs Co., Ltd., Hiratsuka, Japan. A carpenter of thirty years.
ORCID [0009-0000-9180-903X](https://orcid.org/0009-0000-9180-903X).

**How do I cite this register?**
See CITATION.cff, or use the "Cite this repository" button on GitHub. A machine readable snapshot of
the current table is published as `register.json` in this repository.

## License

Code MIT. The measurement records are facts and are not claimed as property.

## Rings

Monthly rings (`nenrin-ring-v1`) live in `rings/`, one file per endpoint per month, built from `history/` by `scripts/make_ring.py`. A ring holds counts with denominators, never a rate, score or rank, and carries the sha256 of the previous ring's file. `history/` is an append-only archive of every endpoint's `/history` export, taken daily by `scripts/archive_history.py`; the gate itself keeps a bounded number of records per endpoint, this directory keeps all of them.

Ring 001 covers 2026-08 for eight endpoints. Its sha256 list `rings/2026-08.sha256` is JIDEC entry 32: <https://ledger.horizonshield.dev/ledger/32>.

Rebuild every ring from the files of this repository and compare bytes (Python 3 standard library, no network, a few seconds):

    python3 scripts/close_month.py --check

Or one ring. The rings from 2026-09 on also need the ring before them and the witness records; `<n>` is `batches_to` in `rings/<month>.inputs.json`:

    python3 scripts/make_ring.py --verify rings/<slug>/2026-08.json --history history/<slug>.json
    python3 scripts/make_ring.py --verify rings/<slug>/2026-10.json --history history/<slug>.json --prev rings/<slug>/2026-09.json --witness-dir witness --batches-to <n>

`witness/` holds the witness records as bytes: `batches/<n>.json` is ledger entry n, whose sha256 is the claim that was stamped to Bitcoin, and `records/<sha>` is each record it names. `rings/<month>.sha256` lists the month's files.

### Rings 002 to 004 (2026-09, 2026-10, 2026-11): made late, on 2026-12-29

The paper on Ring 001 ([SSRN 7419998](https://ssrn.com/abstract=7419998), section 8) said that the September ring would be made in the first days of October. It was not. Making a month was a step that a person had to remember, and nobody did for three months. `scripts/close_month.py` now runs every day: it makes the rings of a closed month, and the job turns red on the sixth of the month if one is missing.

Being late did not give anybody a choice of numbers. The history files were committed here day by day, and the ledger entries that carry the witness records were stamped to Bitcoin day by day. Each list has its own proof of time beside it, `rings/<month>.sha256.ots` (OpenTimestamps), made on the day the list was made: it shows when the list existed, which is late.

The lists of these three months are on the ledger since the same day: `rings/2026-09.sha256` is JIDEC entry 608 (<https://ledger.horizonshield.dev/ledger/608>), `rings/2026-10.sha256` is entry 609 (<https://ledger.horizonshield.dev/ledger/609>) and `rings/2026-11.sha256` is entry 610 (<https://ledger.horizonshield.dev/ledger/610>). An entry holds the list byte for byte, and its title says that it was made late.

The September ring was meant to test two paths for the first time, the chain and the witnesses. The chain held. The witness path had faults, all in the builder, all found and fixed before these rings were published:

1. A witness record in the form in which the ledger serves it was dropped without a word, and the ring would have said that there was only one witness.
2. A witness was counted once per name and machine. The specification counts names, so somebody who updated a computer became two.
3. The operator's own clients were counted without saying that they are no third party. The rings now say it.
4. Every instant on which determinism was not measured was put down to a missing consent, also when the gate's own relay had failed. In October 2026 that would have been wrong for 41 instants. The August ring of the gate carries that sentence for 4 instants that had the other reason; it is anchored, so it stays as it is, and this line corrects it.

`scripts/ring_redteam.py` holds a test for each. These three months are published under the v1 columns, as conduct-v1 section 11 asks: the columns of its section 11.8 waited for a second implementation that agrees byte for byte, and on the day they were made there was none. `--columns v1.1` builds the other form, to compare with.

A second implementation agreed later the same day (Node.js, by Federico Blanco Sánchez-Llanos, see the record below). So the first month under the columns of section 11.8 is December 2026. The three months before it were already made, and a ring is made once.

What the months hold: 239 instants in September, 223 in October (182 reached; on the other 41 the gate's own instrument failed) and 275 in November, over eight and then nine endpoints. Third parties walked two of the endpoints, the gate and the KIRA server. The seven other endpoints have no outside witness, and their rings say so. The two discrepancies of September were filed by the operator's own client against the operator's own gate.

A ring counts witnesses by the name or domain they gave. It cannot see that two names belong to one person. So here is who the outside witnesses were, as far as we know:

| Month | The gate | The KIRA server |
|---|---|---|
| 2026-09 | two parties. The ring counts 2 domains and 2 names: babyblueviper1 (Federico Blanco Sánchez-Llanos) walked under one domain and under one more name without a signature, and pipavlo82 signed one walk and left two unsigned | one party, babyblueviper1 |
| 2026-10 | three parties: babyblueviper1, kuangmi-bit, pipavlo82 | one party, kuangmi-bit |
| 2026-11 | one party, kuangmi-bit | one party, kuangmi-bit |

The September line was pointed out by Federico Blanco Sánchez-Llanos himself, about his own four names.

Each August ring also carries an in-toto Statement v1 in a DSSE envelope beside it (`rings/<slug>/2026-08.intoto.dsse.json`): subject = the ring file's sha256, predicateType = `https://gate.horizonshield.dev/ext/conduct/v1`, predicate = the ring's counts copied, never recomputed. Signed ES256 with the same key that signs the agent cards (kid `hs-2026-09`, public key in `rings/jwks.json` and at every worker's `/.well-known/jwks.json`). Verify without the private key: `python3 ring_to_intoto.py --verify rings/<slug>/2026-08.intoto.dsse.json --jwk rings/jwks.json` (the tool lives in horizon-shield, `workers/hs-ledger/nenrin/ring-v1/`). The envelope adds a second door into the same bytes; the ring file stays the unit of record.

### Independent recompute (record)

- 2026-09-05: a second party (Federico Blanco Sánchez-Llanos) cloned this repository and ran `scripts/make_ring.py --verify` against all eight August rings using the committed `history/` exports. Result: 8 of 8 match, including the gate's own ring. This tests that the repository is internally consistent and reproducible. A from-scratch reimplementation in another language producing the same bytes is a separate test and has not yet been done.
- 2026-09-05 (update): the same second party then did the harder test. From Layer 3 of NENRIN_SPEC_v1.md alone (whose sha256 9ccba2e3... he checked against what make_ring.py cites, before trusting it), and without ever seeing this repository's source, he wrote a from-scratch reimplementation in Node.js (github.com/babyblueviper1/invinoveritas, scripts/nenrin_ring_reimpl/make_ring.js). Run against all eight published August history exports, it reproduces all eight rings byte for byte (femtech 7a310f5d, gate e473f717, hearing ceb47d33, jidec 3a215b6c, mcp 9ca61125, p001 00155986, p002 1f8d4f45, web 06d1f77b). Two independent implementations, Python and Node, now produce identical bytes from the same history. The earlier sentence "a from-scratch reimplementation ... has not yet been done" is therefore superseded.
- 2026-09-06 (correction to the 2026-09-05 update above; that line stays as written): two phrases in it claim more than the record supports and are narrowed here, with the reimplementer's agreement. "From Layer 3 of NENRIN_SPEC_v1.md alone": the specification's Layer 3 sketch names 11 of a ring's 20 fields and does not state the canonical form at all; the remaining fields and the byte rules were taken from the published ring files in this repository, read before the reimplementation was written. "Without ever seeing this repository's source": in the recompute recorded two lines above, the reimplementer had cloned this repository, executed `scripts/make_ring.py --verify` as a black box, and read its docstring header for the specification hash it cites; the body of `make_ring.py`, the logic that turns history entries into ring fields, was not read before or during the reimplementation. What was blind was the byte comparison: the rebuilt bytes were not checked against the eight published rings until the verify run reported match or mismatch. The full account, written by the reimplementer, is Section 4.2 of papers/nenrin-reproducibility/manuscript_v0.1.md in github.com/ogasurfproject-jpg/horizon-shield. Ledger entry 34 stays as anchored, including its field `implementation_2_source_seen`; a correction record that cites it is appended to the same ledger.
- 2026-12-29: Federico Blanco Sánchez-Llanos wrote a second builder in Node.js, `make_ring_v2.js` (github.com/babyblueviper1/invinoveritas, `scripts/nenrin_ring_reimpl/`, commit f4d9a428), that also covers the chain, the witness records and the columns of conduct-v1 section 11.8. All 34 published rings, August to November, come out with identical bytes, and so do the 26 rings of September to November under the columns of section 11.8. His own words on what this does not show: it was written while reading `make_ring.py`, "so it is a second implementation but not a clean-room one. If the original misreads the specification, this repeats it"; and he is a witness in the September ring of the gate himself, so he is not a disinterested party for that month. The two builders are now held against each other every day by `.github/workflows/rings.yml`, with his file pinned by commit and by sha256 (e507bbdb...).
- 2026-12-30: Federico Blanco Sánchez-Llanos changed `make_ring_v2.js` before the first month under the columns of section 11.8 closes (commit 2225f8c4). Run without options, it compared every month under the v1 columns, so the rings of December would have shown as different; now it reads the columns from each published ring. The daily job now uses the new version, and also runs it without options and asks for a match on every published ring.
