#!/usr/bin/env python3
"""Synthetic branch model of EscrowCancel at a pinned commit.

This harness is synthetic: it does NOT execute postfiatd, does not build or
link any upstream code, and observes no ledger. It mirrors, in pure Python
(standard library only), the branch order read from the pinned source:
the absent feature gate and base extra-feature check in generic preflight,
the fix1543-dependent flag mask, the transactor's own (empty) preflight,
generic preclaim checks, the transactor's preclaim (featureTokenEscrow
gate, escrow lookup, token authorization helpers), and doApply (escrow
peek, fix1571 cancel-time gate, owner and destination directory removal,
XRP credit or the shared token unlock helper, issuer directory removal,
owner-count decrement, erase). Result strings are the TER names used by
that source; one label ("format_rejected") is a modelling label for a path
where the source produces no TER at all, and is marked as such in the
report. Amounts are plain integers; the transfer-rate fee arithmetic of
the unlock helper is modelled only at parity (full amount), as stated in
the report.
"""

import hashlib
import json
import sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"

TF_FULLY_CANONICAL_SIG = 0x80000000
TF_INNER_BATCH_TXN = 0x40000000
TF_UNIVERSAL = TF_FULLY_CANONICAL_SIG | TF_INNER_BATCH_TXN
UNIVERSAL_MASK = (~TF_UNIVERSAL) & 0xFFFFFFFF

UINT32_MAX = 0xFFFFFFFF

# (field, style): the two type-specific fields, then common fields.
TX_FIELDS = (
    ("sfOwner", "soeREQUIRED"),
    ("sfOfferSequence", "soeREQUIRED"),
    ("sfTransactionType", "soeREQUIRED"),
    ("sfFlags", "soeOPTIONAL"),
    ("sfSourceTag", "soeOPTIONAL"),
    ("sfAccount", "soeREQUIRED"),
    ("sfSequence", "soeREQUIRED"),
    ("sfPreviousTxnID", "soeOPTIONAL"),
    ("sfLastLedgerSequence", "soeOPTIONAL"),
    ("sfAccountTxnID", "soeOPTIONAL"),
    ("sfFee", "soeREQUIRED"),
    ("sfOperationLimit", "soeOPTIONAL"),
    ("sfMemos", "soeOPTIONAL"),
    ("sfSigningPubKey", "soeREQUIRED"),
    ("sfTicketSequence", "soeOPTIONAL"),
    ("sfTxnSignature", "soeOPTIONAL"),
    ("sfSigners", "soeOPTIONAL"),
    ("sfNetworkID", "soeOPTIONAL"),
    ("sfDelegate", "soeOPTIONAL"),
)

ALL_REQUIRED = frozenset(
    name for name, style in TX_FIELDS if style == "soeREQUIRED")


def format_check(present_fields):
    for name, style in TX_FIELDS:
        if style == "soeREQUIRED" and name not in present_fields:
            return "format_rejected"
    return "format_ok"


def gate(amendment=None, enabled=False):
    """invokePreflight feature gate. This type's amendment is uint256{},
    which getTxFeature maps to no feature, so no temDISABLED can fire
    here (the temDISABLED in doApply is a separate, later check)."""
    if amendment is not None and not enabled:
        return "temDISABLED"
    return "tesSUCCESS"


def check_extra_features():
    """No override in EscrowCancel: the base implementation is true.
    (EscrowFinish, in the same header, does override it.)"""
    return True


def flags_mask(fix1543=True):
    """EscrowCancel::getFlagsMask: tfUniversalMask with fix1543, else 0
    (0 means allow any flags)."""
    return UNIVERSAL_MASK if fix1543 else 0


def flag_check(flags, fix1543=True, feature_batch=True):
    if flags & flags_mask(fix1543):
        return "temINVALID_FLAG"
    if flags & TF_INNER_BATCH_TXN and not feature_batch:
        return "temINVALID_FLAG"
    return "tesSUCCESS"


def own_preflight(offer_sequence=5):
    """EscrowCancel::preflight reads nothing and always succeeds."""
    return "tesSUCCESS"


def preclaim(token_escrow=True, escrow_present=True, amount_kind="xrp",
             account="alice", issuer="issuer",
             require_auth_result="tesSUCCESS", issuance_exists=True):
    """EscrowCancel::preclaim in source order. With featureTokenEscrow
    disabled the whole body is skipped. account is the escrow entry's
    sfAccount; the helpers compare the amount issuer against it."""
    if not token_escrow:
        return "tesSUCCESS"
    if not escrow_present:
        return "tecNO_TARGET"
    if amount_kind == "xrp":
        return "tesSUCCESS"
    # escrowCancelPreclaimHelper<T> for Issue and MPTIssue.
    if issuer == account:
        return "tecINTERNAL"
    if amount_kind == "mpt" and not issuance_exists:
        return "tecOBJECT_NOT_FOUND"
    if require_auth_result != "tesSUCCESS":
        return require_auth_result
    return "tesSUCCESS"


def unlock_issue(account="alice", issuer="issuer", create_asset=True,
                 trustline_exists=True, reserve_ok=True,
                 trust_create_result="tesSUCCESS", line_limit=10000,
                 line_balance=0, amount=500,
                 ripple_credit_result="tesSUCCESS"):
    """escrowUnlockApplyHelper<Issue> as called from EscrowCancel:
    sender == receiver == account, lockedRate == parityRate.
    Returns (result, effects, credited)."""
    effects = []
    if issuer == account:  # senderIssuer; receiverIssuer is unreachable
        return ("tecINTERNAL", tuple(effects), 0)
    if not trustline_exists and create_asset:
        if not reserve_ok:
            return ("tecNO_LINE_INSUF_RESERVE", tuple(effects), 0)
        if trust_create_result != "tesSUCCESS":
            return (trust_create_result, tuple(effects), 0)
        effects.append("create_trust_line")
        trustline_exists = True
    if not trustline_exists:
        return ("tecNO_LINE", tuple(effects), 0)
    # lockedRate starts at parity; the fee branch needs lockedRate !=
    # parity, so at parity the full amount is credited. The harness
    # models only this parity case numerically.
    final_amount = amount
    if not create_asset and line_limit < line_balance + final_amount:
        return ("tecLIMIT_EXCEEDED", tuple(effects), 0)
    if ripple_credit_result != "tesSUCCESS":
        return (ripple_credit_result, tuple(effects), 0)
    effects.append("ripple_credit")
    return ("tesSUCCESS", tuple(effects), final_amount)


def unlock_mpt(account="alice", issuer="issuer", create_asset=True,
               mptoken_exists=True, reserve_ok=True,
               mpt_create_result="tesSUCCESS", amount=500,
               mpt_unlock_result="tesSUCCESS"):
    """escrowUnlockApplyHelper<MPTIssue> as called from EscrowCancel.
    Returns (result, effects, credited)."""
    effects = []
    if not mptoken_exists and create_asset and issuer != account:
        if not reserve_ok:
            return ("tecINSUFFICIENT_RESERVE", tuple(effects), 0)
        if mpt_create_result != "tesSUCCESS":
            return (mpt_create_result, tuple(effects), 0)
        effects.append("create_mptoken")
        # adjustOwnerCount(view, sleDest, +1): on the cancel path sleDest
        # is the escrow entry itself, not the account entry.
        effects.append("owner_count_plus_1_on_sledest")
        mptoken_exists = True
    if not mptoken_exists and issuer != account:
        return ("tecNO_PERMISSION", tuple(effects), 0)
    final_amount = amount  # parity, as in unlock_issue
    if mpt_unlock_result != "tesSUCCESS":
        return (mpt_unlock_result, tuple(effects), 0)
    effects.append("unlock_mpt")
    return ("tesSUCCESS", tuple(effects), final_amount)


def do_apply(escrow_present=True, token_escrow=True, fix1571=True,
             now=200, cancel_after=100, owner_dir_ok=True,
             destination_node=True, destination_dir_ok=True,
             amount_kind="xrp", amount=500, balance=1000, owner_count=3,
             account="alice", submitter="alice", issuer="issuer",
             issuer_node=True, issuer_dir_ok=True, **unlock_kwargs):
    """EscrowCancel::doApply in source order. Returns (result, effects,
    balance, owner_count, credited). balance/owner_count belong to the
    escrow entry's sfAccount entry, which the source dereferences."""
    effects = []
    if not escrow_present:
        if token_escrow:
            return ("tecINTERNAL", (), balance, owner_count, 0)
        return ("tecNO_TARGET", (), balance, owner_count, 0)
    if fix1571:
        if cancel_after is None:
            return ("tecNO_PERMISSION", (), balance, owner_count, 0)
        if not now > cancel_after:  # after(): strictly greater
            return ("tecNO_PERMISSION", (), balance, owner_count, 0)
    else:
        if cancel_after is None or now <= cancel_after:
            return ("tecNO_PERMISSION", (), balance, owner_count, 0)
    if not owner_dir_ok:
        return ("tefBAD_LEDGER", (), balance, owner_count, 0)
    effects.append("remove_owner_dir")
    if destination_node:
        if not destination_dir_ok:
            return ("tefBAD_LEDGER", tuple(effects), balance,
                    owner_count, 0)
        effects.append("remove_destination_dir")
    credited = 0
    if amount_kind == "xrp":
        balance += amount
        credited = amount
        effects.append("credit_xrp")
    else:
        if not token_escrow:
            return ("temDISABLED", tuple(effects), balance,
                    owner_count, 0)
        create_asset = account == submitter
        if amount_kind == "issue":
            result, sub_effects, credited = unlock_issue(
                account=account, issuer=issuer,
                create_asset=create_asset, amount=amount,
                **unlock_kwargs)
        else:
            result, sub_effects, credited = unlock_mpt(
                account=account, issuer=issuer,
                create_asset=create_asset, amount=amount,
                **unlock_kwargs)
        effects.extend(sub_effects)
        if result != "tesSUCCESS":
            return (result, tuple(effects), balance, owner_count, 0)
        if issuer_node:
            if not issuer_dir_ok:
                return ("tefBAD_LEDGER", tuple(effects), balance,
                        owner_count, credited)
            effects.append("remove_issuer_dir")
    owner_count -= 1
    effects.append("owner_count_minus_1")
    effects.append("update_account")
    effects.append("erase_escrow")
    return ("tesSUCCESS", tuple(effects), balance, owner_count, credited)


def apply_flow(present_fields=None, flags=0, fix1543=True,
               feature_batch=True, offer_sequence=5,
               generic_preclaim="tesSUCCESS", token_escrow=True,
               escrow_present=True, amount_kind="xrp", account="alice",
               issuer="issuer", require_auth_result="tesSUCCESS",
               issuance_exists=True, **apply_kwargs):
    """Full modelled order: format, gate, extra features, flags, own
    preflight, generic preclaim passthrough, own preclaim, doApply."""
    if present_fields is None:
        present_fields = ALL_REQUIRED
    if format_check(present_fields) != "format_ok":
        return ("format_rejected", ())
    result = gate()
    if result != "tesSUCCESS":
        return (result, ())
    if not check_extra_features():
        return ("temDISABLED", ())
    result = flag_check(flags, fix1543, feature_batch)
    if result != "tesSUCCESS":
        return (result, ())
    result = own_preflight(offer_sequence)
    if result != "tesSUCCESS":
        return (result, ())
    if generic_preclaim != "tesSUCCESS":
        return (generic_preclaim, ())
    result = preclaim(token_escrow=token_escrow,
                      escrow_present=escrow_present,
                      amount_kind=amount_kind, account=account,
                      issuer=issuer,
                      require_auth_result=require_auth_result,
                      issuance_exists=issuance_exists)
    if result != "tesSUCCESS":
        return (result, ())
    result, effects, _, _, _ = do_apply(
        escrow_present=escrow_present, token_escrow=token_escrow,
        amount_kind=amount_kind, account=account, issuer=issuer,
        **apply_kwargs)
    return (result, effects)


def check(name, detail, condition):
    return {"case": name, "detail": detail, "pass": bool(condition)}


def run_cases():
    cases = []
    add = cases.append

    # Format, gate, flags.
    add(check("format_required_fields_present",
              "sfOwner and sfOfferSequence plus common required fields "
              "present: format ok",
              format_check(ALL_REQUIRED) == "format_ok"))
    add(check("format_missing_owner_rejected",
              "sfOwner absent: construction rejects, no TER",
              format_check(ALL_REQUIRED - {"sfOwner"})
              == "format_rejected"))
    add(check("format_missing_offer_sequence_rejected",
              "sfOfferSequence absent: construction rejects, no TER",
              format_check(ALL_REQUIRED - {"sfOfferSequence"})
              == "format_rejected"))
    add(check("format_missing_common_required_rejected",
              "sfAccount or sfFee absent: construction rejects, no TER",
              format_check(ALL_REQUIRED - {"sfAccount"})
              == "format_rejected"
              and format_check(ALL_REQUIRED - {"sfFee"})
              == "format_rejected"))
    add(check("format_optional_fields_absent_ok",
              "every common optional field absent: format ok",
              format_check(ALL_REQUIRED) == "format_ok"
              and all(style != "soeREQUIRED" or name in ALL_REQUIRED
                      for name, style in TX_FIELDS)))
    add(check("gate_no_amendment_never_disabled",
              "amendment uint256{} maps to no feature: generic gate "
              "passes regardless of enabled state",
              gate() == "tesSUCCESS" and gate(enabled=True)
              == "tesSUCCESS"))
    add(check("gate_check_extra_features_base_true",
              "no checkExtraFeatures override in EscrowCancel: base "
              "returns true, no second gate",
              check_extra_features() is True))
    add(check("flags_fix1543_enabled_universal_pass",
              "fix1543 on: flags 0 and both universal bits pass the "
              "tfUniversalMask check",
              flag_check(0) == "tesSUCCESS"
              and flag_check(TF_UNIVERSAL) == "tesSUCCESS"))
    add(check("flags_fix1543_enabled_low_bit_invalid",
              "fix1543 on: flags=0x00000001 and 0xFFFFFFFF -> "
              "temINVALID_FLAG",
              flag_check(0x00000001) == "temINVALID_FLAG"
              and flag_check(0xFFFFFFFF) == "temINVALID_FLAG"))
    add(check("flags_fix1543_disabled_any_mask_passes",
              "fix1543 off: mask is 0, so 0x00000001 and 0xFFFFFFFF "
              "pass the mask check",
              flag_check(0x00000001, fix1543=False) == "tesSUCCESS"
              and flag_check(0xFFFFFFFF, fix1543=False)
              == "tesSUCCESS"))
    add(check("flags_inner_batch_without_batch_feature_invalid",
              "tfInnerBatchTxn with featureBatch off -> temINVALID_FLAG "
              "even with fix1543 off",
              flag_check(TF_INNER_BATCH_TXN, fix1543=False,
                         feature_batch=False) == "temINVALID_FLAG"))
    add(check("flags_fix1543_enabled_nonuniversal_high_bit_invalid",
              "fix1543 on: flags=0x20000000 (just below the universal "
              "bits) -> temINVALID_FLAG",
              flag_check(0x20000000) == "temINVALID_FLAG"))

    # Own preflight: empty.
    add(check("preflight_always_success_zero_sequence",
              "own preflight returns tesSUCCESS even for offer "
              "sequence 0; it reads no field",
              own_preflight(0) == "tesSUCCESS"))
    add(check("preflight_always_success_max_sequence",
              "own preflight returns tesSUCCESS for offer sequence "
              "4294967295 and every value between",
              all(own_preflight(v) == "tesSUCCESS"
                  for v in (1, 5, 1000, UINT32_MAX))))

    # Preclaim: featureTokenEscrow gate, lookup, token helpers.
    add(check("preclaim_token_escrow_disabled_absent_success",
              "featureTokenEscrow off, escrow absent: preclaim still "
              "tesSUCCESS, lookup skipped",
              preclaim(token_escrow=False, escrow_present=False)
              == "tesSUCCESS"))
    add(check("preclaim_token_escrow_disabled_skips_token_checks",
              "featureTokenEscrow off, token escrow with issuer equal "
              "to account: preclaim tesSUCCESS, helpers not called",
              preclaim(token_escrow=False, amount_kind="issue",
                       issuer="alice") == "tesSUCCESS"))
    add(check("preclaim_absent_tec_no_target",
              "featureTokenEscrow on, escrow absent -> tecNO_TARGET",
              preclaim(escrow_present=False) == "tecNO_TARGET"))
    add(check("preclaim_xrp_present_success",
              "featureTokenEscrow on, XRP escrow present: tesSUCCESS, "
              "no helper called",
              preclaim(amount_kind="xrp") == "tesSUCCESS"))
    add(check("preclaim_issue_issuer_is_account_tec_internal",
              "Issue escrow whose issuer is the escrow account -> "
              "tecINTERNAL before requireAuth",
              preclaim(amount_kind="issue", issuer="alice",
                       require_auth_result="tecNO_AUTH")
              == "tecINTERNAL"))
    add(check("preclaim_issue_require_auth_failure_passthrough",
              "Issue escrow, requireAuth failure propagates unchanged",
              preclaim(amount_kind="issue",
                       require_auth_result="tecNO_AUTH")
              == "tecNO_AUTH"))
    add(check("preclaim_issue_authorized_success",
              "Issue escrow, authorized account: tesSUCCESS",
              preclaim(amount_kind="issue") == "tesSUCCESS"))
    add(check("preclaim_mpt_issuer_is_account_precedes_issuance",
              "MPT escrow, issuer is the account and issuance missing "
              "-> tecINTERNAL, issuance not yet read",
              preclaim(amount_kind="mpt", issuer="alice",
                       issuance_exists=False) == "tecINTERNAL"))
    add(check("preclaim_mpt_issuance_missing_tec_object_not_found",
              "MPT escrow, issuance entry absent -> "
              "tecOBJECT_NOT_FOUND before requireAuth",
              preclaim(amount_kind="mpt", issuance_exists=False,
                       require_auth_result="tecNO_AUTH")
              == "tecOBJECT_NOT_FOUND"))
    add(check("preclaim_mpt_require_auth_failure_passthrough",
              "MPT escrow, WeakAuth requireAuth failure propagates "
              "unchanged",
              preclaim(amount_kind="mpt",
                       require_auth_result="tecNO_AUTH")
              == "tecNO_AUTH"))
    add(check("preclaim_mpt_authorized_success",
              "MPT escrow, issuance present and authorized: "
              "tesSUCCESS",
              preclaim(amount_kind="mpt") == "tesSUCCESS"))

    # doApply: absent escrow and the cancel-time gate.
    add(check("apply_absent_token_escrow_disabled_tec_no_target",
              "escrow absent, featureTokenEscrow off -> tecNO_TARGET",
              do_apply(escrow_present=False, token_escrow=False)[0]
              == "tecNO_TARGET"))
    add(check("apply_absent_token_escrow_enabled_tec_internal",
              "escrow absent, featureTokenEscrow on -> tecINTERNAL "
              "(preclaim should have caught it)",
              do_apply(escrow_present=False, token_escrow=True)[0]
              == "tecINTERNAL"))
    add(check("apply_no_cancel_after_tec_no_permission",
              "fix1571 on, no sfCancelAfter -> tecNO_PERMISSION, no "
              "effects",
              do_apply(cancel_after=None)[:2]
              == ("tecNO_PERMISSION", ())))
    add(check("apply_cancel_after_equal_now_tec_no_permission",
              "fix1571 on, now == sfCancelAfter: after() is strict "
              "-> tecNO_PERMISSION",
              do_apply(now=100, cancel_after=100)[0]
              == "tecNO_PERMISSION"))
    add(check("apply_cancel_after_in_future_tec_no_permission",
              "fix1571 on, now before sfCancelAfter -> "
              "tecNO_PERMISSION",
              do_apply(now=99, cancel_after=100)[0]
              == "tecNO_PERMISSION"))
    add(check("apply_legacy_no_cancel_after_tec_no_permission",
              "fix1571 off, no sfCancelAfter -> tecNO_PERMISSION",
              do_apply(fix1571=False, cancel_after=None)[0]
              == "tecNO_PERMISSION"))
    add(check("apply_legacy_equal_now_tec_no_permission",
              "fix1571 off, now == sfCancelAfter: <= fires -> "
              "tecNO_PERMISSION",
              do_apply(fix1571=False, now=100, cancel_after=100)[0]
              == "tecNO_PERMISSION"))
    add(check("apply_legacy_after_cancel_time_success",
              "fix1571 off, now after sfCancelAfter: XRP escrow "
              "cancels, tesSUCCESS",
              do_apply(fix1571=False, now=101, cancel_after=100)[0]
              == "tesSUCCESS"))

    # doApply: directories, XRP credit, owner count.
    add(check("apply_owner_dir_failure_tef_bad_ledger",
              "owner directory removal fails first -> tefBAD_LEDGER, "
              "no effects, balance and count unchanged",
              do_apply(owner_dir_ok=False)
              == ("tefBAD_LEDGER", (), 1000, 3, 0)))
    add(check("apply_destination_node_absent_skips_recipient_dir",
              "no sfDestinationNode: no recipient directory effect",
              do_apply(destination_node=False)[1]
              == ("remove_owner_dir", "credit_xrp",
                  "owner_count_minus_1", "update_account",
                  "erase_escrow")))
    add(check("apply_destination_node_present_removed",
              "sfDestinationNode present: recipient directory removed "
              "after owner directory, before credit",
              do_apply(destination_node=True)[1][:3]
              == ("remove_owner_dir", "remove_destination_dir",
                  "credit_xrp")))
    add(check("apply_destination_dir_failure_tef_bad_ledger",
              "recipient directory removal fails -> tefBAD_LEDGER "
              "with the owner effect kept, no credit",
              do_apply(destination_dir_ok=False)
              == ("tefBAD_LEDGER", ("remove_owner_dir",), 1000, 3, 0)))
    add(check("apply_xrp_credited_to_entry_account_not_submitter",
              "third-party submitter: XRP amount credited to the "
              "escrow entry account balance, 1000 + 500",
              do_apply(submitter="bob")[2] == 1500
              and do_apply(submitter="bob")[4] == 500))
    add(check("apply_xrp_owner_count_decrement_erase_last",
              "owner count 3 -> 2 exactly, erase is the last effect",
              do_apply()[3] == 2 and do_apply()[1][-1] == "erase_escrow"
              and do_apply(owner_count=1)[3] == 0))
    add(check("apply_token_amount_token_escrow_disabled_tem_disabled_after_dirs",
              "token escrow, featureTokenEscrow off -> temDISABLED "
              "only after owner and destination directory removal",
              do_apply(amount_kind="issue", token_escrow=False)
              == ("temDISABLED",
                  ("remove_owner_dir", "remove_destination_dir"),
                  1000, 3, 0)))

    # doApply: Issue unlock helper.
    add(check("apply_issue_unlock_success_effects_order",
              "Issue escrow: owner dir, destination dir, ripple "
              "credit, issuer dir, owner count -1, update, erase",
              do_apply(amount_kind="issue")
              == ("tesSUCCESS",
                  ("remove_owner_dir", "remove_destination_dir",
                   "ripple_credit", "remove_issuer_dir",
                   "owner_count_minus_1", "update_account",
                   "erase_escrow"), 1000, 2, 500)))
    add(check("apply_issue_issuer_node_absent_skips_issuer_dir",
              "no sfIssuerNode: no issuer directory effect, still "
              "tesSUCCESS",
              "remove_issuer_dir" not in
              do_apply(amount_kind="issue", issuer_node=False)[1]
              and do_apply(amount_kind="issue", issuer_node=False)[0]
              == "tesSUCCESS"))
    add(check("apply_issue_issuer_dir_failure_after_credit",
              "issuer directory removal fails after the credit -> "
              "tefBAD_LEDGER, credit effect kept, no erase",
              do_apply(amount_kind="issue", issuer_dir_ok=False)[0]
              == "tefBAD_LEDGER"
              and "ripple_credit" in
              do_apply(amount_kind="issue", issuer_dir_ok=False)[1]
              and "erase_escrow" not in
              do_apply(amount_kind="issue", issuer_dir_ok=False)[1]))
    add(check("apply_issue_no_trustline_not_creator_tec_no_line",
              "no trust line and submitter is not the escrow account "
              "(createAsset false) -> tecNO_LINE",
              do_apply(amount_kind="issue", submitter="bob",
                       trustline_exists=False)[0] == "tecNO_LINE"))
    add(check("apply_issue_no_trustline_creator_insuf_reserve",
              "no trust line, creator, reserve short -> "
              "tecNO_LINE_INSUF_RESERVE",
              do_apply(amount_kind="issue", trustline_exists=False,
                       reserve_ok=False)[0]
              == "tecNO_LINE_INSUF_RESERVE"))
    add(check("apply_issue_no_trustline_creator_creates_line",
              "no trust line, creator, reserve covered: line created, "
              "then credit, tesSUCCESS",
              do_apply(amount_kind="issue", trustline_exists=False)[1]
              == ("remove_owner_dir", "remove_destination_dir",
                  "create_trust_line", "ripple_credit",
                  "remove_issuer_dir", "owner_count_minus_1",
                  "update_account", "erase_escrow")))
    add(check("apply_issue_limit_exceeded_not_creator",
              "not creator: line balance plus amount over the limit "
              "-> tecLIMIT_EXCEEDED, no credit",
              do_apply(amount_kind="issue", submitter="bob",
                       line_limit=400, line_balance=0)[0]
              == "tecLIMIT_EXCEEDED"))
    add(check("apply_issue_limit_not_checked_for_creator",
              "creator (submitter is escrow account): limit check "
              "skipped, credit proceeds over the limit",
              do_apply(amount_kind="issue", line_limit=400)[0]
              == "tesSUCCESS"))
    add(check("apply_issue_parity_rate_credits_full_amount",
              "lockedRate is parity on the cancel path: full amount "
              "credited, no fee branch at parity",
              do_apply(amount_kind="issue", amount=500)[4] == 500))

    # doApply: MPT unlock helper.
    add(check("apply_mpt_unlock_success",
              "MPT escrow with token present: unlock, issuer dir, "
              "owner count -1, erase, tesSUCCESS",
              do_apply(amount_kind="mpt")
              == ("tesSUCCESS",
                  ("remove_owner_dir", "remove_destination_dir",
                   "unlock_mpt", "remove_issuer_dir",
                   "owner_count_minus_1", "update_account",
                   "erase_escrow"), 1000, 2, 500)))
    add(check("apply_mpt_no_token_not_creator_tec_no_permission",
              "no MPToken and not creator -> tecNO_PERMISSION",
              do_apply(amount_kind="mpt", submitter="bob",
                       mptoken_exists=False)[0] == "tecNO_PERMISSION"))
    add(check("apply_mpt_no_token_creator_insuf_reserve",
              "no MPToken, creator, reserve short -> "
              "tecINSUFFICIENT_RESERVE",
              do_apply(amount_kind="mpt", mptoken_exists=False,
                       reserve_ok=False)[0]
              == "tecINSUFFICIENT_RESERVE"))
    add(check("apply_mpt_no_token_creator_creates_token",
              "no MPToken, creator: token created with owner-count "
              "+1 on sleDest, then unlock and the -1, tesSUCCESS",
              do_apply(amount_kind="mpt", mptoken_exists=False)[1]
              == ("remove_owner_dir", "remove_destination_dir",
                  "create_mptoken", "owner_count_plus_1_on_sledest",
                  "unlock_mpt", "remove_issuer_dir",
                  "owner_count_minus_1", "update_account",
                  "erase_escrow")))

    # Full flow ordering.
    add(check("flow_format_rejected_precedes_flags",
              "missing sfOwner plus invalid flag: format_rejected, "
              "nothing else reached",
              apply_flow(present_fields=ALL_REQUIRED - {"sfOwner"},
                         flags=1) == ("format_rejected", ())))
    add(check("flow_invalid_flag_precedes_preclaim_absent",
              "fix1543 on, invalid flag plus absent escrow -> "
              "temINVALID_FLAG, preclaim not reached",
              apply_flow(flags=1, escrow_present=False)
              == ("temINVALID_FLAG", ())))
    add(check("flow_preclaim_no_target_precedes_apply",
              "featureTokenEscrow on, absent escrow -> tecNO_TARGET "
              "from preclaim, doApply tecINTERNAL never reached",
              apply_flow(escrow_present=False)
              == ("tecNO_TARGET", ())))
    add(check("flow_generic_preclaim_failure_passthrough",
              "a generic preclaim failure propagates before the "
              "transactor's preclaim and doApply",
              apply_flow(generic_preclaim="terPRE_SEQ")
              == ("terPRE_SEQ", ())))
    add(check("flow_third_party_cancels_after_time_funds_to_owner",
              "fully valid third-party cancel after sfCancelAfter: "
              "tesSUCCESS, erase last, funds to escrow account",
              apply_flow(submitter="bob")[0] == "tesSUCCESS"
              and apply_flow(submitter="bob")[1][-1] == "erase_escrow"))

    return cases


def main():
    results = run_cases()
    passed = sum(1 for r in results if r["pass"])
    total = len(results)
    compact = json.dumps(results, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(compact.encode("utf-8")).hexdigest()
    payload = {
        "pin": PIN,
        "passed": passed,
        "total": total,
        "overall_pass": passed == total,
        "digest": digest,
        "cases": results,
    }
    sys.stdout.write(json.dumps(payload, sort_keys=True, indent=2) + "\n")
    if passed == total:
        sys.stderr.write(
            "HARNESS PASS: %d/%d cases passed\n" % (passed, total))
    else:
        sys.stderr.write(
            "HARNESS FAIL: %d/%d cases passed\n" % (passed, total))
    sys.stderr.write("digest: %s\n" % digest)
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
