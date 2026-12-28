# postfiatd transaction invariant checks: registry, rules, consequences

Pinned upstream: `postfiatorg/postfiatd` commit
`0085a1ff885d6a446369cf73a4430f75af22be55`. All citations are
`path:line` in that tree, verified by `grep -n` / line reads on a local
read-only checkout and by `scripts/verify-upstream-pin.sh` (six file
SHA-256 digests, seventeen anchor lines). No upstream code was executed.

## Method and limitations

`harness/model.py` is a stdlib-Python synthetic decision model: 54 cases
re-expressing finalize/consequence rules read from the pinned text.
Ledger entries, transaction results and fees are inputs; the model does
not execute postfiatd, does not build a ledger view, and covers a
subset of checkers in full (fee, XRP conservation, balances, offers,
escrow, account deletion, entry types, trust lines, deep freeze) plus
the aggregation and consequence machinery that applies to all of them.
The remaining checkers are inventoried from the registry and header
briefs only; their internal finalize logic is not modelled. Result:
passed 54/54, digest (SHA-256, full) `fb81744b377b8a9eee620391b74eb75cfa5a41251b391d848560fe7c22b2028d`; unedited
output in `logs/harness.log` and `logs/harness.json`.

## 1. Registry and interface

- The checker interface is documented as a prototype that exists in
  documentation only: `visitEntry(isDelete, before, after)` per modified
  ledger entry, then `finalize(tx, tec, fee, view, journal)` returning
  pass/fail (`src/xrpld/app/tx/detail/InvariantCheck.h:50-88`).
- The active set is a fixed tuple of 24 checkers,
  `using InvariantChecks = std::tuple<...>`
  (`InvariantCheck.h:930-954`), instantiated fresh per check by
  `getInvariantChecks()` (`InvariantCheck.h:964-968`): TransactionFeeCheck,
  AccountRootsNotDeleted, AccountRootsDeletedClean, LedgerEntryTypesMatch,
  XRPBalanceChecks, XRPNotCreated, NoXRPTrustLines,
  NoDeepFreezeTrustLinesWithoutFreeze, TransfersNotFrozen, NoBadOffers,
  NoZeroEscrow, ValidNewAccountRoot, ValidNFTokenPage,
  NFTokenCountTracking, ValidClawback, ValidMPTIssuance,
  ValidPermissionedDomain, ValidPermissionedDEX, ValidAMM,
  NoModifiedUnmodifiableFields, ValidPseudoAccounts, ValidLoanBroker,
  ValidLoan, ValidVault.
- Header briefs state each invariant in one place, e.g. fee
  (`InvariantCheck.h:91-96`), XRP not created (`:115-122`), account roots
  not deleted (`:145-152`), deleted-clean (`:173-182`), balances
  (`:210-216`), entry types (`:237-240`), XRP trust lines (`:262-267`),
  deep freeze (`:288-294`), frozen transfers (`:315-320`), offers
  (`:396-402`), escrow (`:423-426`), new account root (`:447-451`),
  NFToken page/count (`:475-485`, `:512-524`), clawback (`:548-555`),
  permissioned domain (`:604-613`), pseudo-accounts (`:639-646`),
  unmodifiable fields (`:752-758`), loan broker/loan (`:780-787`,
  `:832-837`), vault (`:860-878`).

## 2. Aggregation: every finalizer runs

`ApplyContext::checkInvariantsHelper`
(`src/xrpld/app/tx/detail/ApplyContext.cpp:97-148`) first calls every
checker's `visitEntry` for every modified entry (`:107-113`), then
evaluates all finalizers into an array (`:120-122`). The comment at
`:115-119` forbids a short-circuiting fold: every failed invariant
should log, not just the first. If any finalizer is false, it logs at
fatal level with the transaction JSON and returns
`failInvariantCheck(result)` (`:124-135`); an exception anywhere in the
try block takes the same path (`:137-145`). `checkInvariants` itself
asserts the incoming result is `tesSUCCESS` or a tec claim
(`ApplyContext.cpp:151-161`). Model cases AGG01-AGG04 pin the
run-all-finalizers count, the tec mapping, and the exception path.

## 3. Modelled checker rules

- **TransactionFeeCheck** (`InvariantCheck.cpp:137-173`): fails on a
  negative fee, on `fee >= INITIAL_XRP`, or on a fee above the amount
  the transaction authorizes; charging less is allowed. `INITIAL_XRP`
  is 100 billion XRP in drops, `100'000'000'000'000'000`
  (`include/xrpl/protocol/SystemParameters.h:44-45`). Cases FEE01-FEE06.
- **XRPNotCreated** (`InvariantCheck.cpp:176-261`): `visitEntry` nets
  XRP over account roots, payment channels (`amount - balance`) and XRP
  escrows, ignoring paychan/escrow after-images on deletion; the
  accumulator is 128-bit (`InvariantCheck.h:122-127`) so a total that
  would wrap 64 bits is still seen. `finalize` fails if the net is
  positive (creation) or if net destruction differs from the fee
  charged. Cases XNC01-XNC05.
- **XRPBalanceChecks** (`InvariantCheck.cpp:265-312`): any touched
  account root, before or after, with a non-native balance, a balance
  above `INITIAL_XRP`, or a negative balance fails; zero is allowed.
  Cases BAL01-BAL05.
- **NoBadOffers** (`InvariantCheck.cpp:315-356`): negative taker-pays
  or taker-gets, or an XRP-to-XRP offer, before or after, fails.
  Cases OFF01-OFF05.
- **NoZeroEscrow** (`InvariantCheck.cpp:359-449`): native escrow amount
  must satisfy `0 < amount < INITIAL_XRP`; IOU/MPT branches and MPT
  outstanding/locked bounds are in the same function but not modelled.
  Cases ESC01-ESC04.
- **AccountRootsNotDeleted** (`InvariantCheck.cpp:452-501`): a
  must-delete transaction (successful AccountDelete/AMMDelete) must
  delete exactly one account root; a may-delete transaction
  (AMMWithdraw/AMMClawback) may delete one on success; any other
  deletion, or a deletion under a non-success result, fails.
  Cases DEL01-DEL07.
- **LedgerEntryTypesMatch** (`InvariantCheck.cpp:626-680`): an entry
  whose type changes in place, or an added entry of an unlisted type,
  fails. Cases TYP01-TYP03.
- **NoXRPTrustLines** (`InvariantCheck.cpp:683-714`) and
  **NoDeepFreezeTrustLinesWithoutFreeze**
  (`InvariantCheck.cpp:717-752`): both assign their flag with `=` per
  visited trust line rather than OR-ing it, so the last visited trust
  line determines the outcome; an offending line visited before a clean
  one does not fail the check in the text as pinned. Cases TRU01-TRU04
  and DEP01-DEP03 record this visit-order behaviour as modelled, not as
  a judgement about intent.

## 4. Consequences of failure

- `failInvariantCheck` (`ApplyContext.cpp:83-93`) maps a first failure
  to `tecINVARIANT_FAILED` (value 147, `include/xrpl/protocol/TER.h:313`)
  and a failure that already carries `tecINVARIANT_FAILED` or
  `tefINVARIANT_FAILED` (`TER.h:183`) to `tefINVARIANT_FAILED`, which
  the comment states does not get included in a ledger.
- The caller runs invariants only when the transaction applied
  (tesSUCCESS or tec claim): `result = ctx_.checkInvariants(result, fee)`
  at `src/xrpld/app/tx/detail/Transactor.cpp:1375-1379`. On
  `tecINVARIANT_FAILED` it resets the context to claim only the fee and
  re-checks (`Transactor.cpp:1381-1395`); a successful reset leaves the
  result as `tecINVARIANT_FAILED`, so a second failure escalates to
  `tefINVARIANT_FAILED` via the mapping above, while a passing re-check
  leaves the tec result standing with the fee claimed. After that, a
  result that is neither tes nor tec sets `applied = false`
  (`Transactor.cpp:1397-1401`), so nothing is written.
- Cases CON01-CON08 pin the mapping, the fee-only retry outcomes, and
  the not-applied terminal state.

## 5. Enforcement gating noted in the text

Some checkers log and detect before they enforce: TransfersNotFrozen
checks regardless of deep-freeze amendment status, with `enforce` tied
to `featureDeepFreeze` (`InvariantCheck.cpp:785-828`), and
AccountRootsDeletedClean only fails when one of three features is
enabled (`InvariantCheck.cpp:514-540`). These gates are recorded from
the text; the model does not simulate amendment state.
