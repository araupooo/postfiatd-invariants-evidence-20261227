#!/bin/sh
# Verify a read-only upstream checkout matches the pinned commit
# 0085a1ff885d6a446369cf73a4430f75af22be55 (postfiatorg/postfiatd)
# by file digest and by the exact anchor lines cited in REPORT.md.
# Usage: verify-upstream-pin.sh [upstream-dir]   (or UPSTREAM_DIR env)
# This script only reads text files; it never executes upstream code
# and never runs git inside the upstream tree.
set -eu
UP="${1:-${UPSTREAM_DIR:-}}"
if [ -z "$UP" ] || [ ! -d "$UP" ]; then
  echo "FAIL upstream dir not given or missing: '$UP'" >&2
  exit 1
fi
fail=0
check_hash() {
  actual=$(sha256sum "$UP/$2" | awk '{print $1}')
  if [ "$actual" = "$1" ]; then
    echo "PASS sha256 $2 $actual"
  else
    echo "FAIL sha256 $2 expected $1 got $actual"
    fail=1
  fi
}
check_line() { # file line-number fixed-string
  text=$(sed -n "${2}p" "$UP/$1")
  case "$text" in
    *"$3"*) echo "PASS anchor $1:$2 $3" ;;
    *) echo "FAIL anchor $1:$2 expected containing '$3' got '$text'"; fail=1 ;;
  esac
}
check_hash b03d7aff792a396a61b9ffbb76446b92a841d2d1fe17d7670e4763c0ac9fcf59 src/xrpld/app/tx/detail/InvariantCheck.h
check_hash 90b313177b6c2e106bc00a4e7b6af7c8031861c0cb419ffa9a9255e11e0e3619 src/xrpld/app/tx/detail/InvariantCheck.cpp
check_hash c5042eea2eaeb4b0585759caf263dc9065cef8df2988f6df190cab7b6fde13cd src/xrpld/app/tx/detail/ApplyContext.cpp
check_hash f68aed0f1eb6e592100bfcf3a7e5ef4e28c1e77ddc5cdcdc4dc3a7502fd625f4 src/xrpld/app/tx/detail/Transactor.cpp
check_hash b527a4bf6bf20c0be7c0911d810a720da5025f8638989409f6e459219b904faf include/xrpl/protocol/TER.h
check_hash 1ddb7af3e76708103ed5a43320fbeceeaa9b95ed06a436020790a12c55226fcc include/xrpl/protocol/SystemParameters.h
check_line src/xrpld/app/tx/detail/InvariantCheck.h 930 "using InvariantChecks = std::tuple<"
check_line src/xrpld/app/tx/detail/InvariantCheck.h 964 "inline InvariantChecks"
check_line src/xrpld/app/tx/detail/InvariantCheck.cpp 137 "TransactionFeeCheck::finalize("
check_line src/xrpld/app/tx/detail/InvariantCheck.cpp 232 "XRPNotCreated::finalize("
check_line src/xrpld/app/tx/detail/InvariantCheck.cpp 462 "AccountRootsNotDeleted::finalize("
check_line src/xrpld/app/tx/detail/InvariantCheck.cpp 626 "LedgerEntryTypesMatch::visitEntry("
check_line src/xrpld/app/tx/detail/InvariantCheck.cpp 683 "NoXRPTrustLines::visitEntry("
check_line src/xrpld/app/tx/detail/InvariantCheck.cpp 717 "NoDeepFreezeTrustLinesWithoutFreeze::visitEntry("
check_line src/xrpld/app/tx/detail/ApplyContext.cpp 83 "ApplyContext::failInvariantCheck(TER const result)"
check_line src/xrpld/app/tx/detail/ApplyContext.cpp 97 "ApplyContext::checkInvariantsHelper("
check_line src/xrpld/app/tx/detail/ApplyContext.cpp 151 "ApplyContext::checkInvariants(TER const result, XRPAmount const fee)"
check_line src/xrpld/app/tx/detail/Transactor.cpp 1379 "result = ctx_.checkInvariants(result, fee);"
check_line src/xrpld/app/tx/detail/Transactor.cpp 1381 "if (result == tecINVARIANT_FAILED)"
check_line src/xrpld/app/tx/detail/Transactor.cpp 1394 "result = ctx_.checkInvariants(result, fee);"
check_line include/xrpl/protocol/TER.h 183 "tefINVARIANT_FAILED,"
check_line include/xrpl/protocol/TER.h 313 "tecINVARIANT_FAILED = 147,"
check_line include/xrpl/protocol/SystemParameters.h 44 "constexpr XRPAmount INITIAL_XRP"
if [ "$fail" -ne 0 ]; then
  echo "PIN VERIFICATION FAILED"
  exit 1
fi
echo "PIN VERIFICATION PASSED commit 0085a1ff885d6a446369cf73a4430f75af22be55"
