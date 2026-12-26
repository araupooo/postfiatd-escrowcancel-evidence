# Claim index — EscrowCancel

Pinned upstream commit `0085a1ff885d6a446369cf73a4430f75af22be55`. One row per harness case in `harness/model.py`, in harness order. The harness is synthetic and does not execute postfiatd.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| C1 | `include/xrpl/protocol/detail/transactions.macro:124-127; src/libxrpl/protocol/TxFormats.cpp:32-50`; `format_required_fields_present` | format ok | verified |
| C2 | `include/xrpl/protocol/detail/transactions.macro:125; src/libxrpl/protocol/STTx.cpp:90-94`; `format_missing_owner_rejected` | format_rejected (modelling label, no TER) | verified |
| C3 | `include/xrpl/protocol/detail/transactions.macro:126; src/libxrpl/protocol/STTx.cpp:90-94`; `format_missing_offer_sequence_rejected` | format_rejected (modelling label, no TER) | verified |
| C4 | `src/libxrpl/protocol/TxFormats.cpp:36,41; src/libxrpl/protocol/STTx.cpp:90-94`; `format_missing_common_required_rejected` | format_rejected (modelling label, no TER) | verified |
| C5 | `src/libxrpl/protocol/TxFormats.cpp:32-50`; `format_optional_fields_absent_ok` | format ok | verified |
| C6 | `include/xrpl/protocol/detail/transactions.macro:122; src/libxrpl/protocol/Permissions.cpp:158-160; src/xrpld/app/tx/detail/Transactor.h:416-420`; `gate_no_amendment_never_disabled` | tesSUCCESS, no generic temDISABLED | verified |
| C7 | `src/xrpld/app/tx/detail/Escrow.h:87-107; src/xrpld/app/tx/detail/Transactor.h:375-379`; `gate_check_extra_features_base_true` | true, no second gate | verified |
| C8 | `src/xrpld/app/tx/detail/Escrow.cpp:1228-1233; include/xrpl/protocol/TxFlags.h:62-63`; `flags_fix1543_enabled_universal_pass` | tesSUCCESS | verified |
| C9 | `src/xrpld/app/tx/detail/Escrow.cpp:1232; src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flags_fix1543_enabled_low_bit_invalid` | temINVALID_FLAG | verified |
| C10 | `src/xrpld/app/tx/detail/Escrow.cpp:1231-1232`; `flags_fix1543_disabled_any_mask_passes` | tesSUCCESS, mask 0 allows any flags | verified |
| C11 | `src/xrpld/app/tx/detail/Transactor.cpp:234-235`; `flags_inner_batch_without_batch_feature_invalid` | temINVALID_FLAG | verified |
| C12 | `src/xrpld/app/tx/detail/Escrow.cpp:1232; include/xrpl/protocol/TxFlags.h:62-63`; `flags_fix1543_enabled_nonuniversal_high_bit_invalid` | temINVALID_FLAG | verified |
| C13 | `src/xrpld/app/tx/detail/Escrow.cpp:1235-1239`; `preflight_always_success_zero_sequence` | tesSUCCESS | verified |
| C14 | `src/xrpld/app/tx/detail/Escrow.cpp:1235-1239`; `preflight_always_success_max_sequence` | tesSUCCESS for every sequence value | verified |
| C15 | `src/xrpld/app/tx/detail/Escrow.cpp:1301,1323`; `preclaim_token_escrow_disabled_absent_success` | tesSUCCESS, lookup skipped | verified |
| C16 | `src/xrpld/app/tx/detail/Escrow.cpp:1301,1311-1321`; `preclaim_token_escrow_disabled_skips_token_checks` | tesSUCCESS, helpers not called | verified |
| C17 | `src/xrpld/app/tx/detail/Escrow.cpp:1303-1306`; `preclaim_absent_tec_no_target` | tecNO_TARGET | verified |
| C18 | `src/xrpld/app/tx/detail/Escrow.cpp:1308-1323`; `preclaim_xrp_present_success` | tesSUCCESS | verified |
| C19 | `src/xrpld/app/tx/detail/Escrow.cpp:1255-1263`; `preclaim_issue_issuer_is_account_tec_internal` | tecINTERNAL, requireAuth not reached | verified |
| C20 | `src/xrpld/app/tx/detail/Escrow.cpp:1261-1263; include/xrpl/ledger/View.h:990-997`; `preclaim_issue_require_auth_failure_passthrough` | tecNO_AUTH passthrough | verified |
| C21 | `src/xrpld/app/tx/detail/Escrow.cpp:1261-1266`; `preclaim_issue_authorized_success` | tesSUCCESS | verified |
| C22 | `src/xrpld/app/tx/detail/Escrow.cpp:1275-1285`; `preclaim_mpt_issuer_is_account_precedes_issuance` | tecINTERNAL, issuance not read | verified |
| C23 | `src/xrpld/app/tx/detail/Escrow.cpp:1281-1293`; `preclaim_mpt_issuance_missing_tec_object_not_found` | tecOBJECT_NOT_FOUND | verified |
| C24 | `src/xrpld/app/tx/detail/Escrow.cpp:1290-1293`; `preclaim_mpt_require_auth_failure_passthrough` | tecNO_AUTH passthrough (WeakAuth) | verified |
| C25 | `src/xrpld/app/tx/detail/Escrow.cpp:1290-1296`; `preclaim_mpt_authorized_success` | tesSUCCESS | verified |
| C26 | `src/xrpld/app/tx/detail/Escrow.cpp:1331-1337`; `apply_absent_token_escrow_disabled_tec_no_target` | tecNO_TARGET | verified |
| C27 | `src/xrpld/app/tx/detail/Escrow.cpp:1331-1336`; `apply_absent_token_escrow_enabled_tec_internal` | tecINTERNAL | verified |
| C28 | `src/xrpld/app/tx/detail/Escrow.cpp:1343-1345`; `apply_no_cancel_after_tec_no_permission` | tecNO_PERMISSION, no effects | verified |
| C29 | `src/xrpld/app/tx/detail/Escrow.cpp:1347-1349; src/libxrpl/ledger/View.cpp:3956-3959`; `apply_cancel_after_equal_now_tec_no_permission` | tecNO_PERMISSION (strict after) | verified |
| C30 | `src/xrpld/app/tx/detail/Escrow.cpp:1347-1349`; `apply_cancel_after_in_future_tec_no_permission` | tecNO_PERMISSION | verified |
| C31 | `src/xrpld/app/tx/detail/Escrow.cpp:1357-1360`; `apply_legacy_no_cancel_after_tec_no_permission` | tecNO_PERMISSION | verified |
| C32 | `src/xrpld/app/tx/detail/Escrow.cpp:1357-1360`; `apply_legacy_equal_now_tec_no_permission` | tecNO_PERMISSION (<=) | verified |
| C33 | `src/xrpld/app/tx/detail/Escrow.cpp:1351-1362,1398-1400`; `apply_legacy_after_cancel_time_success` | tesSUCCESS | verified |
| C34 | `src/xrpld/app/tx/detail/Escrow.cpp:1368-1375`; `apply_owner_dir_failure_tef_bad_ledger` | tefBAD_LEDGER, no effects | verified |
| C35 | `src/xrpld/app/tx/detail/Escrow.cpp:1380-1386`; `apply_destination_node_absent_skips_recipient_dir` | no recipient-dir effect, tesSUCCESS | verified |
| C36 | `src/xrpld/app/tx/detail/Escrow.cpp:1368-1386`; `apply_destination_node_present_removed` | owner dir then destination dir | verified |
| C37 | `src/xrpld/app/tx/detail/Escrow.cpp:1382-1391`; `apply_destination_dir_failure_tef_bad_ledger` | tefBAD_LEDGER, owner effect kept | verified |
| C38 | `src/xrpld/app/tx/detail/Escrow.cpp:1395-1400`; `apply_xrp_credited_to_entry_account_not_submitter` | balance 1000 -> 1500, credited 500 | verified |
| C39 | `src/xrpld/app/tx/detail/Escrow.cpp:1440-1446`; `apply_xrp_owner_count_decrement_erase_last` | owner count -1 exactly, erase last | verified |
| C40 | `src/xrpld/app/tx/detail/Escrow.cpp:1368-1404`; `apply_token_amount_token_escrow_disabled_tem_disabled_after_dirs` | temDISABLED after directory removals | verified |
| C41 | `src/xrpld/app/tx/detail/Escrow.cpp:1408-1446; src/xrpld/app/tx/detail/Escrow.cpp:945-952`; `apply_issue_unlock_success_effects_order` | tesSUCCESS, erase last | verified |
| C42 | `src/xrpld/app/tx/detail/Escrow.cpp:1427-1430`; `apply_issue_issuer_node_absent_skips_issuer_dir` | no issuer-dir effect, tesSUCCESS | verified |
| C43 | `src/xrpld/app/tx/detail/Escrow.cpp:1429-1435`; `apply_issue_issuer_dir_failure_after_credit` | tefBAD_LEDGER, credit kept, no erase | verified |
| C44 | `src/xrpld/app/tx/detail/Escrow.cpp:848-891,1407`; `apply_issue_no_trustline_not_creator_tec_no_line` | tecNO_LINE | verified |
| C45 | `src/xrpld/app/tx/detail/Escrow.cpp:848-858`; `apply_issue_no_trustline_creator_insuf_reserve` | tecNO_LINE_INSUF_RESERVE | verified |
| C46 | `src/xrpld/app/tx/detail/Escrow.cpp:865-891`; `apply_issue_no_trustline_creator_creates_line` | trust line created, then credit | verified |
| C47 | `src/xrpld/app/tx/detail/Escrow.cpp:919-941`; `apply_issue_limit_exceeded_not_creator` | tecLIMIT_EXCEEDED | verified |
| C48 | `src/xrpld/app/tx/detail/Escrow.cpp:919,1407`; `apply_issue_limit_not_checked_for_creator` | tesSUCCESS, limit not checked | verified |
| C49 | `src/xrpld/app/tx/detail/Escrow.cpp:893-915,1412`; `apply_issue_parity_rate_credits_full_amount` | full amount credited at parity | verified |
| C50 | `src/xrpld/app/tx/detail/Escrow.cpp:994-1027,1426-1446`; `apply_mpt_unlock_success` | tesSUCCESS, erase last | verified |
| C51 | `src/xrpld/app/tx/detail/Escrow.cpp:974-996,1407`; `apply_mpt_no_token_not_creator_tec_no_permission` | tecNO_PERMISSION | verified |
| C52 | `src/xrpld/app/tx/detail/Escrow.cpp:974-981`; `apply_mpt_no_token_creator_insuf_reserve` | tecINSUFFICIENT_RESERVE | verified |
| C53 | `src/xrpld/app/tx/detail/Escrow.cpp:983-991`; `apply_mpt_no_token_creator_creates_token` | token created, +1 on sleDest, tesSUCCESS | verified |
| C54 | `include/xrpl/protocol/detail/transactions.macro:125; src/xrpld/app/tx/detail/Transactor.h:425-429`; `flow_format_rejected_precedes_flags` | format_rejected | verified |
| C55 | `src/xrpld/app/tx/detail/Transactor.h:425-429; src/xrpld/app/tx/detail/Escrow.cpp:1232`; `flow_invalid_flag_precedes_preclaim_absent` | temINVALID_FLAG | verified |
| C56 | `src/xrpld/app/tx/detail/Escrow.cpp:1303-1306,1331-1336`; `flow_preclaim_no_target_precedes_apply` | tecNO_TARGET, apply not reached | verified |
| C57 | `src/xrpld/app/tx/detail/applySteps.cpp:196-221`; `flow_generic_preclaim_failure_passthrough` | generic result passthrough | verified |
| C58 | `src/xrpld/app/tx/detail/Escrow.cpp:1339-1446`; `flow_third_party_cancels_after_time_funds_to_owner` | tesSUCCESS, erase last | verified |
