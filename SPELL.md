# Blood Oracle — the spell

**Status:** Cast

## Purpose

The spell carries one read-only XRPL method call to a public node and returns the node's answer whole: an envelope line the spell renders, then the payload exactly as the node sent it. Every other spell in the family speaks one method; Oracle is the frame they share, standing on its own. The spell speaks the sixteen read methods on its allowlist, and no others. The methods change nothing on any ledger. The spell stands on the Communion chain: Blood Gate's policy judges the node, the policy configures the transport, and `pkg/http` carries the read that rides POST.

## The law of this spell

Oracle never signs. Oracle never submits. The spell holds no keys. The spell's requests are reads, and reads are all the spell can express: no code path in this spell builds a transaction, a signature, or a submission.

## Stance

- **Stance:** Open — Local.
- **Declared capabilities:** the first-party `pkg/http` package declares Clock, Fs, Net, Process, Random, and Scheduler. This spell's own source adds an Fs read of the policy file, the Clock for the witness line, and Stdio. The declared set is wide because the package's set is wide. The fact is reported, not hidden.
- **Enforced restriction:** three mechanisms bind this spell, and each is named. The Gate judgement runs before the request is built, and a DENY ends the run with no wire contact. The parsed policy becomes the `ClientFetchConfig`, so judge and client read the same document in the same run. The response limit is enforced by `pkg/http` while the body arrives.
- **Stated plainly:** the spell reads only the policy file named in its first argument and queries only the node the policy admits. Those are disciplines of this spell's code. The capability grant itself is the wide one above, and no narrower grant is claimed.

## Protocol

Usage: `blood_oracle <policy-file> <method> [params-json] [node-url]`. The node defaults to `http://s.altnet.rippletest.net:51234/`, a public XRPL testnet node in its plain-HTTP form. The verdict set stands in the source header of `main.blood`, and the protocol block in README.md shows a real run.

- Exit 0 on a rendered result.
- Exit 1 on a Gate denial, a node error, or a transport failure.
- Exit 2 on a shape, policy, or usage error, before any wire contact.

## The rendering

- The method set is an allowlist written into the code: account_info, account_lines, account_objects, account_tx, account_nfts, account_offers, account_currencies, book_offers, amm_info, tx, ledger, ledger_entry, fee, server_info, server_state, gateway_balances. Every name is a read by semantics. A name outside the list earns a refusal before any wire contact.
- Deliberately absent: path_find (a stateful session, not a read of record) and every submission, signing, wallet, and admin method the API defines.
- The params are one JSON object, given by the caller and inserted verbatim. That is the frame's contract, stated in the open: the caller is trusted for the params' shape, the Gate judges the destination, and the allowlist judges the method.
- The envelope renders from the response's own fields. A method that carries no ledger reference (server_info) renders a dash, and the witness falls back to 0. The payload then stands verbatim: Oracle does not parse what it carries.

## Limits

One call per run. The response limit is 1,048,576 bytes: a frame that carries any read must carry the heavy ones. The response limit is 1048576 bytes at the wire. The request timeout is 20 seconds. Plain HTTP only: `pkg/tls` stays unaudited and unused.

## Failure modes

- A denied node earns no wire contact.
- A malformed argument earns no wire contact and no policy judgement.
- A node error renders in the node's own word. The spell never invents a friendlier one.
- An undecodable reply earns `bad_response`. The spell never renders a partial result as if it were whole.

## Proof tier

The headline proof is **live and pinned**: the cross-check runs the frame against ledger-by-index, tx-by-hash, and account-at-a-pinned-ledger queries and requires the PAYLOAD to parse to the same JSON as its own control responses. The lab proves the frame's two other laws: the payload is byte-verbatim against a stub, and a submission-shaped method name earns method_not_allowed with a request count of zero at the stub.

## Communion battery

This spell speaks to COM-03 (destination policy), COM-06 (resource limits), COM-07 (response validation), and COM-11 (execution evidence). This chapter marks no COM gate passed. The battery stands 0/12 until a dedicated qualification run.
