---
name: threat-model
description: "Threat-model a spec or feature: assets, trust boundaries, actors, abuse cases and the control that stops each, written to docs/threat-model.md. Use during to-spec, or when asked to threat-model a feature or the system."
---

# Threat model

Aegis and Eris attack and defend. Every spec needs its abuse cases, not only its use cases. Write one section per spec in `docs/threat-model.md` (create the file if it's missing), and copy the abuse-case table into the spec's **Abuse Cases** section.

Read first: the spec or conversation, `GLOSSARY.md`, `GUARDED.md`, the relevant ADRs, and the existing `docs/threat-model.md` so you extend it rather than repeat it.

## Section format

```md
## <Spec title> (<YYYY-MM-DD>, <link to the spec>)

### Assets
What an attacker wants or could damage: credentials, campaign authority, customer data, the audit trail, the kill switch, Aegis's judgement.

### Trust boundaries
Where data or control crosses from less trusted to more trusted: customer estate → connectors → core; agents → core over gRPC (`proto/`); runners → core; model endpoint ↔ agents; console → API.

### Actors
- **Customer**, misusing the product within their own estate, or beyond it.
- **Insider**: a Pantheon or customer operator with legitimate access.
- **External attacker** in the customer's estate.
- **The attacker's own AI**: an agent framework that reads everything it finds and acts on it.

### Abuse cases
| # | Actor | Abuse | Asset | Control that stops it | Guarded? | Proven by |
| --- | --- | --- | --- | --- | --- | --- |

### Open
Abuse cases with no control yet.
```

## What to look for

**Eris: abuse of the tool itself.** Running a campaign without a valid authorisation record, or outside its time window. Widening scope, or reaching a target outside it through a runner. A technique outside the library, or a tampered one. A runner escaping its sandbox or using its credentials beyond the instruction. A destructive step past the blast-radius limits. Bypassing or delaying the kill switch. Editing or dropping audit records. Using Eris as an offensive framework against someone else's estate.

**Aegis: steering the sentinel.** Prompt injection through telemetry, file contents or log lines, reaching a specialist that acts. Fingerprinting decoys to avoid tripwires. Triggering containment against legitimate users on purpose (Aegis as a denial-of-service weapon). Abusing the tripwire allow-list. Goading Aegis towards anything that looks like hack-back. Exfiltrating data through the model endpoint.

**Both.** Authentication and authorisation on the console and API, secrets handling, update bundle signing, and any outbound flow (`pantheon:pantheon-conventions`, self-hosted rule).

## Rules

- **A control is deterministic.** "The model will refuse" is not a control. The core decides; the planner and specialists only propose.
- **Every control on a guarded path says so** (check `GUARDED.md`), so `pantheon:guarded-paths` applies to the tickets that build it.
- **Every control says how it is proven:** a test at an agreed seam, an Eris campaign on the range (`pantheon:range`), or an `interrogate` run.
- **An abuse case with no control goes under Open.** The spec isn't ready for approval while Open has entries, unless the user accepts each one as a named risk.
