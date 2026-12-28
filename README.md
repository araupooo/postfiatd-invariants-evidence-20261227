# postfiatd transaction invariant checks: registry, rules, consequences

Technical record of the transaction invariant checks in postfiatd,
pinned to `postfiatorg/postfiatd` commit
`0085a1ff885d6a446369cf73a4430f75af22be55`: the 24-checker registry and
visit/finalize interface, run-all-finalizers aggregation, fee and XRP
conservation rules, balance/offer/escrow/account-deletion/entry-type/
trust-line/deep-freeze rules, and the tec/tef consequence path with its
fee-only retry. Every claim cites the pinned upstream text by file and
line; no upstream code is included in this repository.

## Contents

- `evidence/2026-12-27-invariants/REPORT.md` — the analysis, claim by
  claim with pinned `path:line` anchors.
- `evidence/2026-12-27-invariants/INDEX.md` — one row per harness case.
- `evidence/2026-12-27-invariants/harness/model.py` — stdlib-Python
  synthetic decision model, 54 cases. It does not execute
  postfiatd; ledger entries, results and fees are inputs (see
  REPORT.md).
- `evidence/2026-12-27-invariants/logs/harness.json`,
  `logs/harness.log` — unedited output of the recorded run, including
  the full SHA-256 digest.
- `evidence/2026-12-27-invariants/scripts/verify-upstream-pin.sh` —
  checks a read-only upstream checkout against the pin by file digest
  and anchor line; reads text only, executes no upstream code.
- `evidence/2026-12-27-invariants/clean-clone-transcript.txt` —
  clean-clone rerun record with byte-identical harness output.
- `evidence/2026-12-27-invariants/MANIFEST.sha256` — digests of the
  seven evidence files above.
- `ci-evidence.md` — local verification record and hosted CI status.

## How to run

```sh
python3 evidence/2026-12-27-invariants/harness/model.py /tmp/harness.json
diff evidence/2026-12-27-invariants/logs/harness.json /tmp/harness.json
cd evidence/2026-12-27-invariants && sha256sum -c MANIFEST.sha256
evidence/2026-12-27-invariants/scripts/verify-upstream-pin.sh /path/to/postfiatd-checkout
```

The harness prints one line per case, the pass count, and the full
SHA-256 digest of the canonical case results, and exits non-zero on any
failure.
