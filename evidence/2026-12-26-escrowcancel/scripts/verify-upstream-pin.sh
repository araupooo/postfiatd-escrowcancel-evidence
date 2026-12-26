#!/usr/bin/env bash
# Anchors-only check: this script verifies that the pinned upstream commit
# exists and that the source anchors cited in REPORT.md are present at that
# commit. It does not build or execute upstream code and does not verify
# behaviour beyond the presence of those anchors.
set -euo pipefail

PIN="0085a1ff885d6a446369cf73a4430f75af22be55"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

git init -q "$WORK/repo"
git -C "$WORK/repo" remote add origin https://github.com/postfiatorg/postfiatd.git
git -C "$WORK/repo" fetch -q --depth 1 origin "$PIN"
git -C "$WORK/repo" checkout -q FETCH_HEAD

HEAD="$(git -C "$WORK/repo" rev-parse HEAD)"
if [ "$HEAD" != "$PIN" ]; then
  echo "PIN MISMATCH: HEAD=$HEAD expected=$PIN" >&2
  exit 1
fi
echo "PIN VERIFIED: $PIN"

cd "$WORK/repo"
grep -n "EscrowCancel::getFlagsMask" src/xrpld/app/tx/detail/Escrow.cpp
grep -n "EscrowCancel::preflight" src/xrpld/app/tx/detail/Escrow.cpp
grep -n "EscrowCancel::preclaim" src/xrpld/app/tx/detail/Escrow.cpp
grep -n "EscrowCancel::doApply" src/xrpld/app/tx/detail/Escrow.cpp
grep -n "escrowCancelPreclaimHelper" src/xrpld/app/tx/detail/Escrow.cpp
grep -n "escrowUnlockApplyHelper" src/xrpld/app/tx/detail/Escrow.cpp
grep -n "tecNO_TARGET" src/xrpld/app/tx/detail/Escrow.cpp
grep -n "tecNO_PERMISSION" src/xrpld/app/tx/detail/Escrow.cpp
grep -n "featureTokenEscrow" src/xrpld/app/tx/detail/Escrow.cpp
grep -n "fix1571" src/xrpld/app/tx/detail/Escrow.cpp
grep -n "fix1543" src/xrpld/app/tx/detail/Escrow.cpp
grep -n "ttESCROW_CANCEL, 4" include/xrpl/protocol/detail/transactions.macro
grep -n "sfOwner, soeREQUIRED" include/xrpl/protocol/detail/transactions.macro
grep -n "sfOfferSequence, soeREQUIRED" include/xrpl/protocol/detail/transactions.macro
grep -n "class EscrowCancel" src/xrpld/app/tx/detail/Escrow.h
grep -n "ltESCROW, 0x0075" include/xrpl/protocol/detail/ledger_entries.macro
grep -n "sfOwner,                    ACCOUNT,    2" include/xrpl/protocol/detail/sfields.macro
grep -n "sfOfferSequence,            UINT32,    25" include/xrpl/protocol/detail/sfields.macro
grep -n "keylet::escrow" src/xrpld/app/tx/detail/Escrow.cpp
grep -n "adjustOwnerCount(ctx_.view(), sle, -1" src/xrpld/app/tx/detail/Escrow.cpp
grep -n "getTxFeature" src/libxrpl/protocol/Permissions.cpp

echo "UPSTREAM PIN CHECK PASS"
