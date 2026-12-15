---
name: range
description: "The test range Eris attacks and Aegis defends: how to reset it, run an Eris campaign against it, and collect the evidence that proves a ticket. Stub: the range does not exist yet."
---

# Range

**Status: stub.** The range has not been built yet. The identity tenant comes first. This skill is completed when it exists.

## Until the range exists

- A ticket whose proof needs the range is **not proven**. Report it as "not proven: no range", never as a pass, and never substitute another environment.
- **Never run an Eris technique, campaign or repro against a real tenant, a customer system, or any network target other than the local machine.** Use tests at agreed seams and local fakes, and say that range proof is still owed.

## What this skill will cover

The contract the full skill must meet, from the factory design:

- **Access.** Connection details live in `docs/agents/range.md` in the product repo; credentials come from the environment or the secrets store and never appear in output. Anything that touches the range runs on the self-hosted runner.
- **Reset.** Every proof starts from a known state: one command resets the identity tenant (Active Directory and Entra ID, seeded with synthetic users, groups, stale accounts and risky permission chains) and the cloud sandbox, and reports the seed version.
- **Run an Eris campaign.** Create the authorisation record, run the campaign within its scope, and capture each step.
- **Prove an Aegis ticket.** Run the matching Eris campaign and check that a tripwire fires and the intruder is contained within the target time.
- **Evidence.** The commands, outputs, timestamps, the seed version and the build under test, attached to the ticket or PR.
- **Datasets.** Record every run as a dataset in a stable format: each campaign's steps, model proposals, the core's verdicts and the outcome (ADR-0005).
- **Isolation.** The range is fully isolated from anything real, and is itself a guarded path.
