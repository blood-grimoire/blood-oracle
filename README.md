<p align="center"><img src="assets/logo.png" alt="Blood Oracle" width="280"></p>

# Blood Oracle

**Status:** ✅ CAST — built and verified 2026-12-25
**Stance:** Open — Local. **Capabilities:** the first-party `pkg/http` package's declared set (`Clock`, `Fs`, `Net`, `Process`, `Random`, `Scheduler`) plus this spell's own `Fs` read of the policy file, the `Clock`, and `Stdio`.
**Writing:** the Ledger writing, cast on the Communion chain. Oracle speaks to COM-03, COM-06, COM-07, and COM-11. No COM gate is marked passed by this chapter; the battery stands 0/12.

The spell carries one read-only XRPL method call to a public node and returns the node's answer whole: an envelope line the spell renders, then the payload exactly as the node sent it. Every other spell in the family speaks one method; Oracle is the frame they share, standing on its own. The spell speaks the sixteen read methods on its allowlist, and no others. **The spell never signs. The spell never submits.** No code path in this spell builds a transaction.

## Protocol

```
$ blood_oracle fixtures/policy-testnet.txt ledger '{"ledger_index":794088}'
ORACLE method=ledger status=success ledger_index=794088 validated=true error=-
PAYLOAD {"result":{"ledger":{"account_hash":"C310831317336842346851DE8EC1B379E52DE1429EABDB46EAB44AD3A6533A53", "...": "the node's full ledger object, verbatim in the real run; trimmed here for the page"}}
WITNESS node=http://s.altnet.rippletest.net:51234/ ledger_index=794088 retrieved_unix=1798243419 validated=true
```

The full verdict set and the failure modes stand in [SPELL.md](SPELL.md) and in the source header of `main.blood`.

## Proof tier

The headline proof is **live and pinned**: the cross-check runs the frame against ledger-by-index, tx-by-hash, and account-at-a-pinned-ledger queries and requires the PAYLOAD to parse to the same JSON as its own control responses. The lab proves the frame's two other laws: the payload is byte-verbatim against a stub, and a submission-shaped method name earns method_not_allowed with a request count of zero at the stub.

## Caller

`oracle.py` is the independent cross-check. It ports the render to Python and runs the Blood binary against the lab double and against the live testnet node with a non-Blood control.

- `python3 oracle.py check` — every line must read AGREE

## Receipts (2026-12-25)

- `blood check` ok · `blood lint` 0 findings · `blood test` **4 of 4**
- Binary: `blood_oracle`, 1,830,080 bytes, native ELF
- Lab run: a counting stub in the cross-check served a recorded ledger response; the spell's PAYLOAD matched it byte for byte, and a submit call earned method_not_allowed while the stub's request count stayed at zero
- Live run: the spell carried ledger, tx, and account_info reads at pinned references to the live node; each payload parsed to the same JSON as the control's response; server_info matched on its stable fields, with its envelope honestly showing no ledger reference
- Cross-check: `oracle.py check` — **AGREE** on all 7 cases

## The law

Blood is an early pre-alpha language. Nothing in this org touches keys, payments, or production systems. Every spell declares its reach in its own source, and the compiler enforces the declaration. A manifest describes intent. Only the compiler, the execution environment, and independent tests enforce it.

*Agents bound by Blood.*
