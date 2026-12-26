# EscrowCancel — source evidence report

Pinned upstream: `postfiatorg/postfiatd` at commit `0085a1ff885d6a446369cf73a4430f75af22be55`. Every line citation below was taken
from a local checkout of that commit with `grep -n` / direct reading; no other source was used for line numbers.

Labels: [FAKTA] is a fact read directly from the pinned source, with its citation (source-proven). [ANALISIS] is modelled inference
about how those facts compose. [ESTIMASI] is a numeric example computed from a stated rule, not a measured value. The accompanying
harness (`harness/model.py`) is synthetic: it does not execute postfiatd, builds and links no upstream code, and observes no ledger.
It mirrors branch order only. Section A8 separates what is source-proven, what is only modelled, and what is unproven / not
executed. Unlike a single-field cancel, this transactor's reachable branches include two amendment-gated regimes
(`featureTokenEscrow`, `fix1571`), a fix-dependent flag mask (`fix1543`), and a shared token-unlock helper; the 58 cases are
permutations of those real branches, never invented ones.

## A1. Format, feature gates, and flags

- [FAKTA] The transaction type is `ttESCROW_CANCEL`, numeric type 4, handled by class `EscrowCancel`
  (`include/xrpl/protocol/detail/transactions.macro:120`). The macro comment states the type cancels an existing escrow
  (`include/xrpl/protocol/detail/transactions.macro:116`).
- [FAKTA] The macro entry marks the type `Delegation::delegatable` (`include/xrpl/protocol/detail/transactions.macro:121`), gives it
  amendment `uint256{}` (`include/xrpl/protocol/detail/transactions.macro:122`), and assigns `noPriv`
  (`include/xrpl/protocol/detail/transactions.macro:123`).
- [FAKTA] The type-specific format lists exactly two fields, both required and none optional: `sfOwner` and `sfOfferSequence`,
  each `soeREQUIRED` (`include/xrpl/protocol/detail/transactions.macro:124-127`).
- [FAKTA] `sfOwner` is ACCOUNT code 2 (`include/xrpl/protocol/detail/sfields.macro:325`) and `sfOfferSequence` is UINT32 code 25
  (`include/xrpl/protocol/detail/sfields.macro:93`).
- [FAKTA] The common fields shared by all transaction formats are added to the type-specific fields
  (`src/libxrpl/protocol/TxFormats.cpp:60`): required `sfTransactionType`, `sfAccount`, `sfSequence`, `sfFee`, and
  `sfSigningPubKey`, and optional `sfFlags`, `sfSourceTag`, `sfPreviousTxnID`, `sfLastLedgerSequence`, `sfAccountTxnID`,
  `sfOperationLimit`, `sfMemos`, `sfTicketSequence`, `sfTxnSignature`, `sfSigners`, `sfNetworkID`, and `sfDelegate`
  (`src/libxrpl/protocol/TxFormats.cpp:32-50`).
- [FAKTA] Common field codes include `sfTransactionType` UINT16 code 2 (`include/xrpl/protocol/detail/sfields.macro:51`), `sfFlags`
  UINT32 code 2 and `sfSourceTag` UINT32 code 3 and `sfSequence` UINT32 code 4 (`include/xrpl/protocol/detail/sfields.macro:68-70`),
  `sfNetworkID` UINT32 code 1 (`include/xrpl/protocol/detail/sfields.macro:67`), `sfLastLedgerSequence` UINT32 code 27
  (`include/xrpl/protocol/detail/sfields.macro:95`), `sfOperationLimit` UINT32 code 29
  (`include/xrpl/protocol/detail/sfields.macro:97`), and `sfTicketSequence` UINT32 code 41
  (`include/xrpl/protocol/detail/sfields.macro:109`).
- [FAKTA] Further common codes: `sfPreviousTxnID` UINT256 code 5 (`include/xrpl/protocol/detail/sfields.macro:189`),
  `sfAccountTxnID` UINT256 code 9 (`include/xrpl/protocol/detail/sfields.macro:193`), `sfFee` AMOUNT code 8
  (`include/xrpl/protocol/detail/sfields.macro:259`), `sfSigningPubKey` VL code 3 and `sfTxnSignature` VL code 4
  (`include/xrpl/protocol/detail/sfields.macro:291-292`), `sfAccount` ACCOUNT code 1 and `sfDelegate` ACCOUNT code 12
  (`include/xrpl/protocol/detail/sfields.macro:324`, `include/xrpl/protocol/detail/sfields.macro:335`), `sfSigners` ARRAY code 3
  (`include/xrpl/protocol/detail/sfields.macro:420`), and `sfMemos` ARRAY code 9 (`include/xrpl/protocol/detail/sfields.macro:426`).
- [ANALISIS] There is no amount, destination, condition, fulfillment, or cancel-time field in this transaction's format: the caller
  names only an owner account and a sequence number, and everything else — amount, destination, cancel time — is read from the
  stored escrow entry. The submitter (`sfAccount`) is a common field and need not equal `sfOwner`; nothing in the format or the
  transactor requires them to match (A4).
- [FAKTA] Transaction construction applies the type template and may throw (`src/libxrpl/protocol/STTx.cpp:90-94`); a missing
  required field, including `sfOwner` or `sfOfferSequence`, is therefore rejected before any result code exists.
- [ANALISIS] The harness labels that outcome `format_rejected`; it is a modelling label, not a TER from the source.
- [FAKTA] There is no type-level feature gate. The amendment slot is `uint256{}`
  (`include/xrpl/protocol/detail/transactions.macro:122`); the feature map is built from that slot
  (`src/libxrpl/protocol/Permissions.cpp:33-36`), and `getTxFeature` returns no feature when the stored value is `uint256{}`
  (`src/libxrpl/protocol/Permissions.cpp:158-160`). Generic preflight returns `temDISABLED` only when a feature exists and is not
  enabled (`src/xrpld/app/tx/detail/Transactor.h:416-420`), so that return cannot fire for this type at the generic gate. (A
  different `temDISABLED` exists inside `doApply` for token escrows, A4.)
- [FAKTA] The transactor defines no `checkExtraFeatures` override — its header declares only the constructor, `getFlagsMask`,
  `preflight`, `preclaim`, and `doApply` (`src/xrpld/app/tx/detail/Escrow.h:87-107`) — so the base implementation returning `true`
  applies (`src/xrpld/app/tx/detail/Transactor.h:375-379`); there is no second feature gate specific to this type. The sibling
  `EscrowFinish` in the same header does declare `checkExtraFeatures` (`src/xrpld/app/tx/detail/Escrow.h:62-63`), which makes the
  absence here a property of `EscrowCancel`, not of the file. Generic preflight order is feature, extra features, `preflight1`
  (which applies the flag mask), the transactor's own `preflight`, `preflight2`, then `preflightSigValidated`
  (`src/xrpld/app/tx/detail/Transactor.h:416-434`).
- [FAKTA] Amendments are instead read inside the transactor's own paths: `fix1543` in `getFlagsMask`
  (`src/xrpld/app/tx/detail/Escrow.cpp:1228-1233`), `featureTokenEscrow` in `preclaim` and `doApply`
  (`src/xrpld/app/tx/detail/Escrow.cpp:1301`, `src/xrpld/app/tx/detail/Escrow.cpp:1333`,
  `src/xrpld/app/tx/detail/Escrow.cpp:1403`), and `fix1571` in `doApply` (`src/xrpld/app/tx/detail/Escrow.cpp:1339`). The shared
  unlock helper it calls additionally reads `fixTokenEscrowV1` (`src/xrpld/app/tx/detail/Escrow.cpp:1026`). In the feature table,
  `TokenEscrow` is a feature with `VoteBehavior::DefaultNo` (`include/xrpl/protocol/detail/features.macro:47`), `fixTokenEscrowV1`
  is a fix with `DefaultNo` (`include/xrpl/protocol/detail/features.macro:40`), and `fix1543` and `fix1571` are fixes with
  `DefaultYes` (`include/xrpl/protocol/detail/features.macro:121-122`).
- [ANALISIS] Delegation is permitted for this type (`include/xrpl/protocol/detail/transactions.macro:121`), and the generic
  delegation check allows delegation for a type with no required amendment regardless of the delegate fix state
  (`src/libxrpl/protocol/Permissions.cpp:182-188`). The harness does not model delegation execution (A8).
- [FAKTA] `EscrowCancel::getFlagsMask` is an override: it returns `tfUniversalMask` when `fix1543` is enabled and `0` otherwise,
  with the comment that 0 means allow any flags (`src/xrpld/app/tx/detail/Escrow.cpp:1228-1233`). `tfUniversal` is
  `tfFullyCanonicalSig | tfInnerBatchTxn` and `tfUniversalMask` is `~tfUniversal` (`include/xrpl/protocol/TxFlags.h:62-63`).
- [ANALISIS] The flag regime therefore flips with the fix: with `fix1543` enabled no transaction-specific flag bit is permitted,
  only the two universal bits; with it disabled the mask check passes every flag value.
- [ESTIMASI] `tfUniversal` evaluates to `0xC0000000`, so the enabled mask evaluates to `0x3FFFFFFF`; flags `0x00000001`,
  `0x20000000`, and `0xFFFFFFFF` intersect it, while `0x00000000`, `0x80000000`, `0x40000000`, and `0xC0000000` do not. With the
  mask at 0, all of those values pass the mask check.
- [FAKTA] Generic `preflight1` returns `temINVALID_FLAG` when the transaction flags intersect the mask
  (`src/xrpld/app/tx/detail/Transactor.cpp:87-93`). Separately it returns `temINVALID_FLAG` when `tfInnerBatchTxn` is set but
  `featureBatch` is not enabled (`src/xrpld/app/tx/detail/Transactor.cpp:234-235`), and `temMALFORMED` when `sfTicketSequence`
  is present but `featureTicketBatch` is not enabled (`src/xrpld/app/tx/detail/Transactor.cpp:168-172`).
- [ANALISIS] The inner-batch check is independent of `fix1543`: even with the mask at 0, an inner-batch flag without
  `featureBatch` is still `temINVALID_FLAG`. The harness models that check; it does not model the ticket-field check (A8).
- [FAKTA] The class uses the `Normal` consequences factory (`src/xrpld/app/tx/detail/Escrow.h:90`) and derives directly from
  `Transactor` (`src/xrpld/app/tx/detail/Escrow.h:87`).
- [FAKTA] `noPriv` is privilege value `0x0000`, meaning the transaction can perform none of the enumerated privileged operations
  (`src/xrpld/app/tx/detail/InvariantCheck.cpp:68-70`).
- [FAKTA] The ledger entry it can delete is `ltESCROW`, code `0x0075` (`include/xrpl/protocol/detail/ledger_entries.macro:347`),
  with required `sfAccount`, `sfDestination`, `sfAmount`, `sfOwnerNode`, `sfPreviousTxnID`, and `sfPreviousTxnLgrSeq`, and
  optional `sfSequence`, `sfCondition`, `sfCancelAfter`, `sfFinishAfter`, `sfSourceTag`, `sfDestinationTag`,
  `sfDestinationNode`, `sfTransferRate`, and `sfIssuerNode` (`include/xrpl/protocol/detail/ledger_entries.macro:348-362`).
- [FAKTA] Escrow-entry field codes include `sfCancelAfter` UINT32 code 36 (`include/xrpl/protocol/detail/sfields.macro:104`),
  `sfFinishAfter` UINT32 code 37 (`include/xrpl/protocol/detail/sfields.macro:105`), `sfTransferRate` UINT32 code 11
  (`include/xrpl/protocol/detail/sfields.macro:77`), `sfOwnerNode` UINT64 code 4
  (`include/xrpl/protocol/detail/sfields.macro:142`), `sfDestinationNode` UINT64 code 9
  (`include/xrpl/protocol/detail/sfields.macro:147`), `sfIssuerNode` UINT64 code 27
  (`include/xrpl/protocol/detail/sfields.macro:165`), `sfAmount` AMOUNT code 1 and `sfBalance` AMOUNT code 2
  (`include/xrpl/protocol/detail/sfields.macro:252-253`), `sfDestination` ACCOUNT code 3
  (`include/xrpl/protocol/detail/sfields.macro:326`), and `sfCondition` VL code 17
  (`include/xrpl/protocol/detail/sfields.macro:306`).
- [FAKTA] The entry key is `keylet::escrow(src, seq)`, hashing the source account and sequence under the ESCROW namespace into an
  `ltESCROW` key (`src/libxrpl/protocol/Indexes.cpp:397-400`, declared at `include/xrpl/protocol/Indexes.h:236`). Identity is
  therefore the pair (owner, sequence) named by `sfOwner` and `sfOfferSequence`.

## A2. Preflight (own)

- [FAKTA] `EscrowCancel::preflight` is empty: it reads no field, no rules, and no ledger state, and returns `tesSUCCESS`
  unconditionally (`src/xrpld/app/tx/detail/Escrow.cpp:1235-1239`).
- [ANALISIS] Every input that survives format construction and the generic flag checks passes own preflight, including
  `sfOfferSequence` 0 and 4294967295 and any `sfOwner` value. There is no zero-sequence, owner-equals-submitter, or
  amount-related preflight rejection for this type; all such conditions, where they exist at all, are preclaim or apply matters.
- [ANALISIS] Ordering around own preflight is generic: an invalid flag is reported before anything escrow-specific, because
  `preflight1` runs before the transactor's own `preflight` (`src/xrpld/app/tx/detail/Transactor.h:425-429`), and preflight as a
  whole precedes preclaim dispatch (`src/xrpld/app/tx/detail/applySteps.cpp:196-221`).

## A3. Preclaim: the featureTokenEscrow gate and token authorization

- [FAKTA] Before the transactor's preclaim runs, generic dispatch performs sequence-proxy, prior-transaction/last-ledger, and
  signature checks, then fee and permission checks, returning early on any failure
  (`src/xrpld/app/tx/detail/applySteps.cpp:196-221`).
- [ANALISIS] A generic failure therefore precedes and masks every cancel-specific outcome below; the harness models that ordering
  with a passthrough but does not reimplement those generic checks.
- [FAKTA] The whole body of `EscrowCancel::preclaim` is inside `if (ctx.view.rules().enabled(featureTokenEscrow))`; with the
  feature disabled it returns `tesSUCCESS` without reading the escrow at all
  (`src/xrpld/app/tx/detail/Escrow.cpp:1298-1324`).
- [ANALISIS] Preclaim existence and authorization checking is thus a token-escrow-era addition: in the disabled regime an absent
  escrow, a token escrow, and an XRP escrow all pass preclaim identically, and every distinction is deferred to `doApply`.
- [FAKTA] With the feature enabled, step 1 reads `keylet::escrow(sfOwner, sfOfferSequence)`; if absent, the result is
  `tecNO_TARGET` (`src/xrpld/app/tx/detail/Escrow.cpp:1303-1306`).
- [FAKTA] Step 2 reads the entry's `sfAccount` and `sfAmount`; only if the amount is not XRP does it dispatch to
  `escrowCancelPreclaimHelper<T>` for the amount's asset type and propagate any non-success result
  (`src/xrpld/app/tx/detail/Escrow.cpp:1308-1321`). An XRP escrow therefore passes preclaim as soon as it exists.
- [FAKTA] The Issue helper first returns `tecINTERNAL` (marked `LCOV_EXCL_LINE`) if the amount issuer equals the escrow account,
  then propagates any `requireAuth` failure for that account, else returns `tesSUCCESS`
  (`src/xrpld/app/tx/detail/Escrow.cpp:1250-1266`). `requireAuth` for an Issue can return `tecNO_AUTH` or `tecNO_LINE`
  (`include/xrpl/ledger/View.h:990-997`); the harness models the propagation with `tecNO_AUTH`.
- [FAKTA] The MPTIssue helper has the same issuer-equals-account `tecINTERNAL` first
  (`src/xrpld/app/tx/detail/Escrow.cpp:1275-1278`), then returns `tecOBJECT_NOT_FOUND` if the issuance entry
  `keylet::mptIssuance(...)` is absent (`src/xrpld/app/tx/detail/Escrow.cpp:1281-1285`), then propagates any `requireAuth`
  failure under `AuthType::WeakAuth` (`src/xrpld/app/tx/detail/Escrow.cpp:1289-1293`), else returns `tesSUCCESS`
  (`src/xrpld/app/tx/detail/Escrow.cpp:1295-1296`).
- [ANALISIS] Ordering inside the helpers is observable: issuer-equals-account masks both the missing-issuance and the
  authorization outcomes, and a missing issuance masks authorization. The account tested throughout is the escrow entry's
  `sfAccount` — the account that will receive the funds back — not the submitter and not `sfDestination`.
- [ANALISIS] Preclaim never checks the cancel time, the destination, the condition, or the submitter's relationship to the
  escrow. A too-early cancel and a third-party cancel both pass preclaim; the time gate exists only in `doApply` (A4).

## A4. Apply: peek, cancel-time gate, directories, XRP credit

- [FAKTA] `doApply` peeks `keylet::escrow(sfOwner, sfOfferSequence)` (`src/xrpld/app/tx/detail/Escrow.cpp:1329-1330`). If absent,
  it returns `tecINTERNAL` (marked `LCOV_EXCL_LINE`) when `featureTokenEscrow` is enabled, and `tecNO_TARGET` when it is not
  (`src/xrpld/app/tx/detail/Escrow.cpp:1331-1337`).
- [ANALISIS] The two absent-escrow codes encode the regime: with the feature enabled, preclaim (A3) should already have returned
  `tecNO_TARGET`, so reaching `doApply` without an entry is treated as an internal inconsistency; with it disabled, `doApply`
  is the first and only existence check. Unlike an absent offer, an absent escrow is never a successful no-op.
- [FAKTA] With `fix1571` enabled, the cancel-time gate reads the parent close time: no `sfCancelAfter` on the entry returns
  `tecNO_PERMISSION`, and a present `sfCancelAfter` that is not strictly before now also returns `tecNO_PERMISSION`
  (`src/xrpld/app/tx/detail/Escrow.cpp:1339-1350`). The strictness comes from `after(now, mark)`, defined as
  `now.time_since_epoch().count() > mark` (`src/libxrpl/ledger/View.cpp:3956-3959`, declared with the same strict reading at
  `include/xrpl/ledger/View.h:1193-1199`).
- [FAKTA] With `fix1571` disabled, the legacy branch returns `tecNO_PERMISSION` when `sfCancelAfter` is absent or the parent
  close time count is less than or equal to it, in a block marked `LCOV_EXCL_START`/`LCOV_EXCL_STOP` for replaying old ledgers
  (`src/xrpld/app/tx/detail/Escrow.cpp:1351-1362`).
- [ANALISIS] The two regimes agree on outcomes — absent cancel time never cancels, equality with now never cancels, strictly
  after the cancel time proceeds — and differ only in formulation. An escrow created without a cancel time is therefore
  uncancellable by this transaction in both regimes; only finishing can release it.
- [ESTIMASI] With `sfCancelAfter` 100, now 99 and now 100 both give `tecNO_PERMISSION` and now 101 proceeds, under either
  `fix1571` state.
- [FAKTA] The gate is the only permission condition: `doApply` never compares the submitter (`account_`) against `sfOwner`, the
  entry's `sfAccount`, or `sfDestination` before this point, and the only later use of `account_` is the `createAsset` boolean
  in the token path (`src/xrpld/app/tx/detail/Escrow.cpp:1407`).
- [ANALISIS] Anyone may therefore submit a cancel once the cancel time has passed; the funds still return to the escrow
  account (below), so a third-party cancel cannot redirect them. The upstream test suite exercises third-party cancels being
  refused only on timing (`src/test/app/Escrow_test.cpp:535-540`).
- [FAKTA] Step 1 after the gate: the escrow is removed from the owner directory of the entry's `sfAccount` at `sfOwnerNode`;
  failure returns `tefBAD_LEDGER` in an `LCOV_EXCL` block (`src/xrpld/app/tx/detail/Escrow.cpp:1364-1377`). Note the directory
  is keyed by the entry's `sfAccount`, not by the transaction's `sfOwner` field.
- [FAKTA] Step 2: only if `sfDestinationNode` is present, the escrow is removed from the destination's owner directory; failure
  returns `tefBAD_LEDGER`, also `LCOV_EXCL` (`src/xrpld/app/tx/detail/Escrow.cpp:1379-1393`).
- [FAKTA] Step 3 peeks the account entry for the entry's `sfAccount` and reads `sfAmount`
  (`src/xrpld/app/tx/detail/Escrow.cpp:1395-1396`). For an XRP amount it credits that account entry directly:
  `sfBalance` increases by the escrow amount (`src/xrpld/app/tx/detail/Escrow.cpp:1398-1400`).
- [ESTIMASI] An XRP escrow of 500 against a balance of 1000 leaves 1500, whoever submitted the cancel; the destination and the
  submitter receive nothing from this transaction.
- [FAKTA] For a non-XRP amount, `doApply` first returns `temDISABLED` (marked `LCOV_EXCL_LINE`) if `featureTokenEscrow` is not
  enabled (`src/xrpld/app/tx/detail/Escrow.cpp:1401-1404`) — after both directory removals above have already been performed in
  the view. Otherwise it calls the shared unlock helper (A5) and propagates any failure
  (`src/xrpld/app/tx/detail/Escrow.cpp:1406-1424`), then, only if `sfIssuerNode` is present, removes the escrow from the
  issuer's owner directory, with `tefBAD_LEDGER` on failure (`src/xrpld/app/tx/detail/Escrow.cpp:1426-1437`).
- [ANALISIS] The issuer-directory removal is the last directory step and happens after the token credit, so its failure is the
  one `tefBAD_LEDGER` path that follows a completed transfer in the modelled effect list. Whether partial effects persist
  after any of these failure returns is a property of the surrounding apply machinery, which this pack does not model (A8).
- [FAKTA] Final steps on every success path: the owner count of the peeked account entry is adjusted by -1, the account entry
  is updated, the escrow entry is erased, and the result is `tesSUCCESS`
  (`src/xrpld/app/tx/detail/Escrow.cpp:1440-1446`). `sfOwnerCount` is UINT32 code 13
  (`include/xrpl/protocol/detail/sfields.macro:79`); the count helper returns silently on a null entry and otherwise confines,
  records, writes, and updates (`src/libxrpl/ledger/View.cpp:1110-1126`).
- [ESTIMASI] Owner-count examples under the modelled rule: a count of 3 becomes 2 and a count of 1 becomes 0, exactly -1 per
  cancelled escrow regardless of amount or asset type.
- [ANALISIS] Negative space in `doApply`: it never pays `sfDestination`, never checks `sfCondition` or `sfFinishAfter`, never
  rewrites the escrow's terms, and never deletes an account or a directory page object itself. The account entry peeked at
  step 3 is dereferenced without a null check on the XRP path (`src/xrpld/app/tx/detail/Escrow.cpp:1395-1400`), so an absent
  escrow-account entry is not a modelled branch (A8).

## A5. Apply: the shared token unlock helper

- [FAKTA] The cancel path calls `escrowUnlockApplyHelper<T>` with `parityRate` as the locked rate, the escrow entry `slep` as
  the `sleDest` argument, the submitter's prior balance, the amount and issuer, sender and receiver both equal to the escrow
  account, and `createAsset` true exactly when the escrow account is the submitter
  (`src/xrpld/app/tx/detail/Escrow.cpp:1406-1421`). The helper is declared at
  `src/xrpld/app/tx/detail/Escrow.cpp:809-821`.
- [ANALISIS] Two call-site facts shape everything below. First, sender equals receiver, so several helper branches written for
  the finish path (where they differ) collapse or become unreachable. Second, `sleDest` is the escrow entry itself on this
  path, not an account entry; the helper nevertheless reads `sfOwnerCount` from it and passes it to trust-line / MPToken
  creation and owner-count adjustment (below). The harness models the branch order of those reads without modelling what the
  escrow entry yields for them (A8).
- [FAKTA] Issue variant: `senderIssuer` (issuer equals sender, here the escrow account) returns `tecINTERNAL`
  (`LCOV_EXCL_LINE`), and `receiverIssuer` would return `tesSUCCESS` immediately after
  (`src/xrpld/app/tx/detail/Escrow.cpp:836-846`).
- [ANALISIS] On the cancel path sender and receiver are the same account, so `receiverIssuer` implies `senderIssuer` and the
  `tesSUCCESS` early return is unreachable; issuer-equals-account always ends at `tecINTERNAL` in the helper, matching the
  preclaim helper (A3).
- [FAKTA] Issue variant, trust line: if no trust line exists for the receiver and `createAsset` is true, the helper checks
  reserve — prior balance below `accountReserve(ownerCount + 1)` returns `tecNO_LINE_INSUF_RESERVE`
  (`src/xrpld/app/tx/detail/Escrow.cpp:848-858`) — then creates the line via `trustCreate`, propagating any failure and updating
  `sleDest` (`src/xrpld/app/tx/detail/Escrow.cpp:865-887`). If no trust line exists after that (in particular when
  `createAsset` is false), the result is `tecNO_LINE` (`src/xrpld/app/tx/detail/Escrow.cpp:890-891`).
- [ANALISIS] Whether a missing trust line is created or is fatal therefore depends on who submits: the escrow account itself
  (creator) gets a line created subject to reserve, while a third-party submitter gets `tecNO_LINE` and the escrow stays.
- [FAKTA] Issue variant, amount and limit: the current transfer rate lowers the locked rate if it is smaller
  (`src/xrpld/app/tx/detail/Escrow.cpp:893-896`), and a fee is deducted from the amount only when neither side is the issuer and
  the locked rate differs from parity (`src/xrpld/app/tx/detail/Escrow.cpp:907-915`). Only when `createAsset` is false does
  the helper validate the line limit, returning `tecLIMIT_EXCEEDED` if limit is below balance plus final amount
  (`src/xrpld/app/tx/detail/Escrow.cpp:919-941`; a missing ripple-state entry there returns `tecINTERNAL`,
  `src/xrpld/app/tx/detail/Escrow.cpp:921-923`). Finally it credits via `rippleCredit` and propagates any failure
  (`src/xrpld/app/tx/detail/Escrow.cpp:945-952`).
- [ANALISIS] The limit asymmetry mirrors the trust-line asymmetry: a third-party submitter is limit-checked, the escrow account
  submitting its own cancel is not. Since the locked rate starts at parity on this path, the fee branch can only engage
  through a current transfer rate below parity; the harness models the parity case numerically (full amount credited) and does
  not evaluate the fee arithmetic (A8).
- [FAKTA] MPTIssue variant: if no MPToken exists for the receiver and `createAsset` is true and the receiver is not the issuer,
  reserve shortfall returns `tecINSUFFICIENT_RESERVE` (`src/xrpld/app/tx/detail/Escrow.cpp:973-981`), otherwise the token is
  created via `MPTokenAuthorize::createMPToken` with failure propagated, and the owner count of `sleDest` is adjusted by +1
  (`src/xrpld/app/tx/detail/Escrow.cpp:983-991`). If no MPToken exists after that, the result is `tecNO_PERMISSION`
  (`src/xrpld/app/tx/detail/Escrow.cpp:994-996`). There is no sender-issuer early return in this variant
  (`src/xrpld/app/tx/detail/Escrow.cpp:969-970`).
- [FAKTA] MPTIssue variant, amount: the same transfer-rate lowering and parity-gated fee computation apply
  (`src/xrpld/app/tx/detail/Escrow.cpp:998-1019`), and the result is `rippleUnlockEscrowMPT` with the final amount and, under
  `fixTokenEscrowV1`, the original amount as the second quantity (`src/xrpld/app/tx/detail/Escrow.cpp:1021-1027`).
- [ANALISIS] The +1 owner-count adjustment on MPToken creation lands on `sleDest` — the escrow entry on the cancel path — while
  the -1 at the end of `doApply` lands on the account entry (A4); they are not the same entry, so the harness records them as
  distinct effects and does not net them. What that adjustment does to an escrow entry, which has no `sfOwnerCount` in its
  format (`include/xrpl/protocol/detail/ledger_entries.macro:348-362`), is unproven here (A8).

## A6. Ordering composition

- [ANALISIS] The complete modelled order is: format construction; the absent generic feature gate and base extra-feature
  check; flag mask (`fix1543`-dependent) and inner-batch check; empty own preflight; generic preclaim passthrough; own
  preclaim (`featureTokenEscrow` gate, existence, token authorization); `doApply` peek; cancel-time gate (`fix1571` or legacy
  formulation); owner directory; destination directory if present; then XRP credit, or token `temDISABLED` check, unlock
  helper, issuer directory if present; owner count -1; account update; erase. Each stage's failure masks every later stage.
- [ANALISIS] The same absent escrow yields three different codes by regime and stage: `tecNO_TARGET` in preclaim with
  `featureTokenEscrow` enabled, `tecINTERNAL` in `doApply` with it enabled, and `tecNO_TARGET` in `doApply` with it disabled.
  The code alone does not identify the stage; the amendment state does.
- [ANALISIS] Two `temDISABLED`-adjacent facts must not be conflated: the generic gate can never produce it for this type (A1),
  while `doApply` produces it for a token escrow when `featureTokenEscrow` is disabled — and only after the directory
  removals. A caller seeing `temDISABLED` from this type is seeing the apply-stage token check.
- [ANALISIS] Authorization composes from the time gate alone: after `sfCancelAfter`, any submitter can cancel, funds return to
  the escrow entry's `sfAccount`, and the only submitter-dependent branches are the token helper's `createAsset` asymmetries
  (trust-line / MPToken creation and the line-limit check). Before or at the cancel time, nobody can cancel, including the
  owner and the destination.
- [FAKTA] `tesSUCCESS` is code 0 (`include/xrpl/protocol/TER.h:244`). `temMALFORMED` is -299
  (`include/xrpl/protocol/TER.h:87`), and the tem codes then run in declaration order, with `temINVALID_FLAG`
  (`include/xrpl/protocol/TER.h:111`) and `temDISABLED` (`include/xrpl/protocol/TER.h:114`) among them.
- [ESTIMASI] Counting from `temMALFORMED` at -299 in declaration order gives `temINVALID_FLAG` -275 and `temDISABLED` -272;
  these are arithmetic on the cited declarations, not separately read constants.
- [FAKTA] `tefFAILURE` is -199 (`include/xrpl/protocol/TER.h:166`), with `tefBAD_LEDGER` following in declaration order
  (`include/xrpl/protocol/TER.h:170`). The tec codes carry explicit values: `tecNO_LINE_INSUF_RESERVE` 126
  (`include/xrpl/protocol/TER.h:292`), `tecNO_LINE` 135 (`include/xrpl/protocol/TER.h:301`), `tecNO_TARGET` 138
  (`include/xrpl/protocol/TER.h:304`), `tecNO_PERMISSION` 139 (`include/xrpl/protocol/TER.h:305`),
  `tecINSUFFICIENT_RESERVE` 141 (`include/xrpl/protocol/TER.h:307`), `tecINTERNAL` 144
  (`include/xrpl/protocol/TER.h:310`), `tecOBJECT_NOT_FOUND` 160 (`include/xrpl/protocol/TER.h:326`), and
  `tecLIMIT_EXCEEDED` 195 (`include/xrpl/protocol/TER.h:361`).
- [ESTIMASI] The same declaration counting gives `tefBAD_LEDGER` -195.
- [ANALISIS] Complete negative-case map, in the order the checks can first fire: missing required field (construction
  rejection, no TER); any non-universal flag bit with `fix1543` enabled, or the inner-batch bit without `featureBatch`
  (`temINVALID_FLAG`); generic preclaim failure (passthrough); with `featureTokenEscrow` enabled, absent escrow
  (`tecNO_TARGET`), token issuer equal to escrow account (`tecINTERNAL`), missing MPT issuance (`tecOBJECT_NOT_FOUND`), or
  authorization failure (propagated, e.g. `tecNO_AUTH`); absent escrow in `doApply` (`tecINTERNAL` enabled /
  `tecNO_TARGET` disabled); missing or unreached cancel time (`tecNO_PERMISSION`); owner- or destination-directory removal
  failure (`tefBAD_LEDGER`); token amount with `featureTokenEscrow` disabled (`temDISABLED`); unlock-helper failures
  (`tecINTERNAL`, `tecNO_LINE_INSUF_RESERVE`, `tecNO_LINE`, `tecLIMIT_EXCEEDED`, `tecINSUFFICIENT_RESERVE`,
  `tecNO_PERMISSION`, or propagated creation/credit/unlock failures); issuer-directory removal failure (`tefBAD_LEDGER`).
  No wrong-submitter, wrong-owner-field, condition-mismatch, or destination-consent case exists anywhere in the path.
- [ANALISIS] The code families track the stage: caller-input problems are tem codes, existence/timing/authorization problems
  are tec codes (claimed, fee-bearing in the generic machinery), and every tef code indicates ledger-state inconsistency,
  matching the `LCOV_EXCL` marks on those returns.

## A8. Limitations: proven, modelled, unproven

- Source-proven [FAKTA]: format, the absent type-level gate, the absent `checkExtraFeatures` override, the `fix1543` flag
  mask, empty own preflight, the `featureTokenEscrow`-gated preclaim and its helpers, the cancel-time gate in both
  formulations, directory-removal order, XRP credit to the entry account, the token unlock helper's branch order as called
  from cancel, the single owner-count decrement, and erase-last, as cited above, at the single pinned commit named at the
  top. Behaviour at any other commit is out of scope.
- Modelled only [ANALISIS]/[ESTIMASI]: the harness mirrors that branch order in Python with synthetic inputs. It does not
  execute postfiatd, does not serialize transactions, and observes no ledger, so it cannot evidence consensus, fee, signature,
  sequence-proxy, ticket, delegation, or reserve behaviour beyond the rules stated in the source. Amounts are integers, the
  transfer-rate fee is modelled only at parity (full amount), `requireAuth` and creation/credit/unlock failures are modelled
  as propagations of a representative code, and all numeric examples and counted TER values are modelled interpretations of
  the cited code, checked for internal consistency by the harness cases, not measured on a ledger.
- Unproven / not executed: paths the source marks `LCOV_EXCL` (both `tecINTERNAL` issuer checks, the `doApply` absent-escrow
  `tecINTERNAL`, the token `temDISABLED`, all three `tefBAD_LEDGER` directory returns, the legacy `fix1571`-off block, and
  several helper propagations) are modelled from the code text; no claim is made that upstream tests reach them. The
  `sleDest`-is-the-escrow-entry call (A5) is source-proven as a call-site fact, but its runtime consequences — reading
  `sfOwnerCount` from, creating a trust line or MPToken against, and adjusting the owner count of an entry whose format has
  no `sfOwnerCount` — are not analysed and not modelled beyond effect order. Partial-effect persistence after a failing
  directory removal or a late `temDISABLED`, directory-page behaviour, the absent escrow-account entry dereference (A4),
  owner-count confinement at its limits, invariant enforcement, and metadata contents are not analysed. The
  missing-required-field path produces no TER in the source; its harness label is a modelling label, flagged wherever it
  appears.
