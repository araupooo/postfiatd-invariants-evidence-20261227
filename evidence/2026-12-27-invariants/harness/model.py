#!/usr/bin/env python3
"""Synthetic decision model of postfiatd transaction invariant checks.

Stdlib only. This model does NOT execute postfiatd: ledger entries,
transaction results and fees are synthetic inputs, and each function
re-expresses one finalize/consequence rule read from the pinned upstream
text cited in ../REPORT.md. Output is deterministic: one line per case,
the pass count, and the full SHA-256 digest of the canonical results.
Usage: model.py [output.json]
"""
import hashlib
import json
import sys

INITIAL_XRP = 100_000_000_000_000_000  # drops; SystemParameters.h:44-45


def fee_check(fee, authorized):
    # InvariantCheck.cpp:137-173 TransactionFeeCheck::finalize
    if fee < 0:
        return False
    if fee >= INITIAL_XRP:
        return False
    if fee > authorized:
        return False
    return True


def xrp_not_created(net_drops, fee):
    # InvariantCheck.cpp:232-261 XRPNotCreated::finalize
    if net_drops > 0:
        return False
    return -net_drops == fee


def balance_check(native, drops):
    # InvariantCheck.cpp:265-312 XRPBalanceChecks (isBad lambda)
    if not native:
        return False
    return 0 <= drops <= INITIAL_XRP


def offer_check(pays_native, pays, gets_native, gets):
    # InvariantCheck.cpp:315-356 NoBadOffers (isBad lambda)
    if pays < 0 or gets < 0:
        return False
    return not (pays_native and gets_native)


def escrow_xrp_check(amount):
    # InvariantCheck.cpp:359-449 NoZeroEscrow, native branch
    return 0 < amount < INITIAL_XRP


def account_roots_not_deleted(privilege, result, deleted):
    # InvariantCheck.cpp:462-501 AccountRootsNotDeleted::finalize
    # privilege: "must" (mustDeleteAcct), "may" (mayDeleteAcct), "none"
    if privilege == "must" and result == "tesSUCCESS":
        return deleted == 1
    if privilege == "may" and result == "tesSUCCESS" and deleted == 1:
        return True
    return deleted == 0


def types_match(before_type, after_type, after_valid=True):
    # InvariantCheck.cpp:626-680 LedgerEntryTypesMatch
    if before_type is not None and after_type is not None \
            and before_type != after_type:
        return False
    if after_type is not None and not after_valid:
        return False
    return True


def no_xrp_trust_lines(entries):
    # InvariantCheck.cpp:683-714 NoXRPTrustLines::visitEntry assigns
    # xrpTrustLine_ with '=' (not '|='), so the last visited trust line
    # determines the flag. entries: list of bool is-xrp-issue per entry.
    flag = False
    for is_xrp in entries:
        flag = is_xrp
    return not flag


def no_deep_freeze(entries):
    # InvariantCheck.cpp:717-752: same '=' assignment pattern.
    # entries: list of (low_deep, low_freeze, high_deep, high_freeze)
    flag = False
    for low_deep, low_freeze, high_deep, high_freeze in entries:
        flag = (low_deep and not low_freeze) or \
            (high_deep and not high_freeze)
    return not flag


def fail_invariant_check(result):
    # ApplyContext.cpp:83-93 failInvariantCheck
    if result in ("tecINVARIANT_FAILED", "tefINVARIANT_FAILED"):
        return "tefINVARIANT_FAILED"
    return "tecINVARIANT_FAILED"


def check_invariants(result, finalizers, exception=False):
    # ApplyContext.cpp:97-161 checkInvariantsHelper/checkInvariants.
    # Every finalizer runs (no short-circuit, lines 115-122); any False
    # or an exception maps through fail_invariant_check.
    # Returns (result, finalizers_run).
    run = 0
    try:
        outcomes = []
        for ok in finalizers:
            run += 1
            outcomes.append(ok)
        if exception:
            raise RuntimeError("synthetic invariant exception")
        if not all(outcomes):
            return fail_invariant_check(result), run
    except RuntimeError:
        return fail_invariant_check(result), run
    return result, run


def transactor_consequence(first_finalizers, second_finalizers=None,
                           reset_result="tesSUCCESS"):
    # Transactor.cpp:1375-1402: invariants run only when applied
    # (tesSUCCESS or tec claim). A first tecINVARIANT_FAILED resets the
    # context to claim only the fee and re-checks; a non-tes/non-tec
    # result after that is not applied. Returns (result, applied).
    result, _ = check_invariants("tesSUCCESS", first_finalizers)
    applied = True
    if result == "tecINVARIANT_FAILED":
        # reset() success leaves result == tecINVARIANT_FAILED
        # (Transactor.cpp:1385-1387); only a non-tes reset replaces it.
        if reset_result != "tesSUCCESS":
            result = reset_result
        if result == "tesSUCCESS" or result.startswith("tec"):
            result, _ = check_invariants(result, second_finalizers or [])
    if not (result == "tesSUCCESS" or result.startswith("tec")):
        applied = False
    return result, applied


CASES = []


def case(cid, stage, desc, observed, expected):
    CASES.append({
        "id": cid, "stage": stage, "case": desc,
        "expected": repr(expected), "observed": repr(observed),
        "result": "PASS" if observed == expected else "FAIL",
    })


def build():
    # TransactionFeeCheck
    case("FEE01", "fee", "fee below authorized", fee_check(10, 12), True)
    case("FEE02", "fee", "fee equals authorized", fee_check(12, 12), True)
    case("FEE03", "fee", "fee above authorized", fee_check(13, 12), False)
    case("FEE04", "fee", "negative fee", fee_check(-1, 12), False)
    case("FEE05", "fee", "fee equals INITIAL_XRP",
         fee_check(INITIAL_XRP, INITIAL_XRP), False)
    case("FEE06", "fee", "zero fee, zero authorized", fee_check(0, 0), True)
    # XRPNotCreated
    case("XNC01", "xrp-not-created", "net destruction equals fee",
         xrp_not_created(-10, 10), True)
    case("XNC02", "xrp-not-created", "net creation",
         xrp_not_created(1, 10), False)
    case("XNC03", "xrp-not-created", "destruction exceeds fee",
         xrp_not_created(-11, 10), False)
    case("XNC04", "xrp-not-created", "destruction below fee",
         xrp_not_created(-9, 10), False)
    case("XNC05", "xrp-not-created", "zero net, zero fee",
         xrp_not_created(0, 0), True)
    # XRPBalanceChecks
    case("BAL01", "balance", "ordinary native balance",
         balance_check(True, 1_000_000), True)
    case("BAL02", "balance", "zero balance allowed",
         balance_check(True, 0), True)
    case("BAL03", "balance", "negative balance",
         balance_check(True, -1), False)
    case("BAL04", "balance", "balance above INITIAL_XRP",
         balance_check(True, INITIAL_XRP + 1), False)
    case("BAL05", "balance", "non-native balance on account root",
         balance_check(False, 100), False)
    # NoBadOffers
    case("OFF01", "offer", "XRP for IOU", offer_check(True, 10, False, 5), True)
    case("OFF02", "offer", "IOU for XRP", offer_check(False, 5, True, 10), True)
    case("OFF03", "offer", "XRP for XRP", offer_check(True, 10, True, 9), False)
    case("OFF04", "offer", "negative taker pays",
         offer_check(False, -1, True, 10), False)
    case("OFF05", "offer", "negative taker gets",
         offer_check(True, 10, False, -1), False)
    # NoZeroEscrow (native branch)
    case("ESC01", "escrow", "positive XRP escrow", escrow_xrp_check(1), True)
    case("ESC02", "escrow", "zero XRP escrow", escrow_xrp_check(0), False)
    case("ESC03", "escrow", "negative XRP escrow", escrow_xrp_check(-5), False)
    case("ESC04", "escrow", "escrow at INITIAL_XRP",
         escrow_xrp_check(INITIAL_XRP), False)
    # AccountRootsNotDeleted
    case("DEL01", "account-delete", "no deletion, ordinary tx",
         account_roots_not_deleted("none", "tesSUCCESS", 0), True)
    case("DEL02", "account-delete", "deletion by ordinary tx",
         account_roots_not_deleted("none", "tesSUCCESS", 1), False)
    case("DEL03", "account-delete", "must-delete succeeds, one deleted",
         account_roots_not_deleted("must", "tesSUCCESS", 1), True)
    case("DEL04", "account-delete", "must-delete succeeds, none deleted",
         account_roots_not_deleted("must", "tesSUCCESS", 0), False)
    case("DEL05", "account-delete", "must-delete succeeds, two deleted",
         account_roots_not_deleted("must", "tesSUCCESS", 2), False)
    case("DEL06", "account-delete", "may-delete succeeds, one deleted",
         account_roots_not_deleted("may", "tesSUCCESS", 1), True)
    case("DEL07", "account-delete", "must-delete tec result, one deleted",
         account_roots_not_deleted("must", "tecNO_PERMISSION", 1), False)
    # LedgerEntryTypesMatch
    case("TYP01", "entry-type", "same type before and after",
         types_match("ltACCOUNT_ROOT", "ltACCOUNT_ROOT"), True)
    case("TYP02", "entry-type", "type changes in place",
         types_match("ltACCOUNT_ROOT", "ltOFFER"), False)
    case("TYP03", "entry-type", "invalid type added",
         types_match(None, "ltUNKNOWN", after_valid=False), False)
    # NoXRPTrustLines (assignment, last entry wins)
    case("TRU01", "trust-line", "single IOU trust line",
         no_xrp_trust_lines([False]), True)
    case("TRU02", "trust-line", "single XRP trust line",
         no_xrp_trust_lines([True]), False)
    case("TRU03", "trust-line", "XRP line visited before IOU line",
         no_xrp_trust_lines([True, False]), True)
    case("TRU04", "trust-line", "IOU line visited before XRP line",
         no_xrp_trust_lines([False, True]), False)
    # NoDeepFreezeTrustLinesWithoutFreeze
    case("DEP01", "deep-freeze", "deep freeze with freeze",
         no_deep_freeze([(True, True, False, False)]), True)
    case("DEP02", "deep-freeze", "low deep freeze without freeze",
         no_deep_freeze([(True, False, False, False)]), False)
    case("DEP03", "deep-freeze", "bad line visited before clean line",
         no_deep_freeze([(True, False, False, False),
                         (False, False, False, False)]), True)
    # Aggregation in checkInvariantsHelper
    case("AGG01", "aggregate", "all finalizers pass",
         check_invariants("tesSUCCESS", [True] * 24),
         ("tesSUCCESS", 24))
    case("AGG02", "aggregate", "first finalizer fails, rest still run",
         check_invariants("tesSUCCESS", [False] + [True] * 23),
         ("tecINVARIANT_FAILED", 24))
    case("AGG03", "aggregate", "tec claim result, one failure",
         check_invariants("tecPATH_DRY", [True, False]),
         ("tecINVARIANT_FAILED", 2))
    case("AGG04", "aggregate", "exception inside invariant check",
         check_invariants("tesSUCCESS", [True, True], exception=True),
         ("tecINVARIANT_FAILED", 2))
    # Consequences: failInvariantCheck + Transactor retry
    case("CON01", "consequence", "first failure from tesSUCCESS",
         fail_invariant_check("tesSUCCESS"), "tecINVARIANT_FAILED")
    case("CON02", "consequence", "failure on fee-only retry",
         fail_invariant_check("tecINVARIANT_FAILED"), "tefINVARIANT_FAILED")
    case("CON03", "consequence", "failure already tef",
         fail_invariant_check("tefINVARIANT_FAILED"), "tefINVARIANT_FAILED")
    case("CON04", "consequence", "clean first pass applies",
         transactor_consequence([True] * 24), ("tesSUCCESS", True))
    case("CON05", "consequence", "first fail, fee-only retry passes, tec stands",
         transactor_consequence([False] + [True] * 23, [True] * 24),
         ("tecINVARIANT_FAILED", True))
    case("CON06", "consequence", "first fail, fee-only retry fails",
         transactor_consequence([False], [False]),
         ("tefINVARIANT_FAILED", False))
    case("CON07", "consequence", "reset itself returns tec claim, recheck passes",
         transactor_consequence([False], [True],
                                reset_result="tecINVARIANT_FAILED"),
         ("tecINVARIANT_FAILED", True))
    case("CON08", "consequence", "reset returns tef, no recheck, not applied",
         transactor_consequence([False], [True],
                                reset_result="tefINTERNAL"),
         ("tefINTERNAL", False))


def main():
    build()
    passed = sum(1 for c in CASES if c["result"] == "PASS")
    canonical = json.dumps(CASES, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(canonical.encode()).hexdigest()
    for c in CASES:
        print(f"{c['id']} {c['stage']} {c['result']} "
              f"expected={c['expected']} observed={c['observed']}")
    print("model: synthetic, does not execute postfiatd")
    print(f"passed {passed}/{len(CASES)}")
    print(f"digest_sha256 {digest}")
    if len(sys.argv) > 1:
        payload = {
            "model": "synthetic; does not execute postfiatd",
            "passed": passed, "total": len(CASES),
            "digest_sha256": digest, "cases": CASES,
        }
        with open(sys.argv[1], "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2, sort_keys=True)
            fh.write("\n")
    return 0 if passed == len(CASES) else 1


if __name__ == "__main__":
    sys.exit(main())
