# Execution envelope format

Use this reference to author, inspect, or validate an envelope. The repository schema is JSON Schema Draft 2020-12 at `schemas/execution-envelope.schema.json`.

## Contents

- [Document kinds](#document-kinds)
- [Envelope source form](#envelope-source-form)
- [Authority and operator ownership](#authority-and-operator-ownership)
- [Control families](#control-families)
- [Extensions](#extensions)
- [Effective form](#effective-form)
- [When no envelope exists](#when-no-envelope-exists)

## Document kinds

The schema accepts two top-level document kinds:

| `kind` | Purpose |
|---|---|
| `execution-envelope` | Select a profile, declare overrides, and add contextual zones. |
| `delegated-child-contract` | Carry resolved parent constraints into one bounded delegated task. |

Both use integer `version: 1`. Reject another version until a migration rule exists.

## Envelope source form

An envelope source may be compact because the named profile supplies complete defaults:

```yaml
kind: execution-envelope
version: 1
profile: production
authority:
  origin: repository
  status: active

fidelity:
  public_api: locked

zones:
  - name: migration-files
    match: "migrations/**"
    autonomy:
      execution: approval_required
```

The top-level control families are partial overrides. Resolve them before execution; do not interpret omitted fields as unconstrained.

Required top-level fields:

| Field | Meaning |
|---|---|
| `kind` | `execution-envelope`. |
| `version` | Format version; currently integer `1`. |
| `profile` | One of the six built-ins or an explicitly defined `x-*` profile. |
| `authority` | Who declared the source and whether it is active or awaiting the operator. |

Optional top-level fields are `autonomy`, `fidelity`, `granularity`, `deviation`, `evidence`, `escalate_on`, `zones`, `operator_decisions`, `machine_proposals`, and `x-*` extensions. Unknown unprefixed top-level fields are errors.

## Authority and operator ownership

Use `authority` to prevent an inferred draft from masquerading as an active operator contract:

```yaml
authority:
  origin: machine
  status: pending_operator
```

Known origins are:

- `repository`: declared by applicable repository authority;
- `operator`: supplied by the operator in this task;
- `machine`: proposed by an agent, never active without ratification; and
- `parent`: compiled into a delegated child contract.

An `origin: machine` authority must have `status: pending_operator`. Repository- or operator-declared envelopes use `active`. A custom `x-*` origin must document who can activate it.

Keep operator decisions separate from machine proposals:

```yaml
operator_decisions:
  ship_decision:
    source: operator
    status: pending
    decision: null
    requested_for: Publish the signed release artifacts

machine_proposals:
  - source: machine
    status: proposed
    field: operator_decisions.ship_decision
    proposed_value: hold
    rationale: Artifact checksums do not match the manifest.
```

For an operator decision:

- `pending` requires `decision: null`;
- `operator_decided` requires a non-empty decision actually supplied by the operator; and
- an agent must not change `source` or copy its proposal into `decision`.

The schema separates these states but cannot prove authorship. Review history and the surrounding interaction remain the evidence for who made a decision.

## Control families

### `autonomy`

| Field | Controls | Common values |
|---|---|---|
| `execution` | How far implementation may proceed. | `high`, `medium`, `low`, `plan_only`, `approval_required`, `prohibited` |
| `commits` | Whether local commits may be created. | `allowed`, `approval_required`, `prohibited` |
| `publication` | Whether remote or externally visible publication may occur. | `allowed`, `approval_required`, `prohibited` |
| `stop_at` | The next mandatory stop boundary. | `completion`, `milestone`, `checkpoint`, `operator_review`, `escalation` |

Autonomy says how far the agent may move. It does not alter any other family.

### `fidelity`

Known dimensions are `product_behavior`, `public_api`, `data_schema`, `architecture`, `implementation`, `visual_design`, `operator_language`, `compatibility`, `performance`, `process`, and `product_workflow`. Add a product-specific dimension only as an `x-*` property.

| Level | Operational meaning |
|---|---|
| `experimental` | Variation is the purpose; keep the experiment isolated. |
| `interpretive` | Preserve intent while allowing broad form choices. |
| `adaptive` | Change the implementation to fit discovered constraints. |
| `bounded` / `bounded_interpretation` | Interpret only inside stated limits. |
| `preserve` | Retain the existing contract unless separately authorized. |
| `preserve_unless_blocked` | Preserve; if impossible, stop and show the blocker before changing it. |
| `exact` | Changes may occur only while reproducing the declared observable contract exactly. |
| `unchanged` / `locked` | Do not change the dimension. |
| `approval_required` | Stop before changing the dimension. |

Fidelity is never a single numeric score. A public API may be locked while internal implementation remains adaptive.

### `granularity`

| Field | Controls |
|---|---|
| `planning` | Decomposition resolution. |
| `execution_batch` | Maximum autonomous implementation batch. |
| `diff_scope` | Maximum affected scope in one batch. |
| `commit_unit` | Smallest meaningful commit boundary. |
| `checkpoint` | Checkpoint frequency. |
| `verification_resolution` | Resolution at which evidence is gathered. |
| `operator_update` | Resolution at which material state is reported. |
| `subagent_task` | Maximum delegated task size. |

Values name semantic units such as `one_acceptance_criterion`, `one_symbol`, `independently_reversible`, or `each_batch`. Granularity constrains batch size and verification cadence; it does not demand longer messages or step-by-step narration.

### `deviation`

Known dimensions are `adjacent_refactors`, `new_dependencies`, `scope_expansion`, `requirement_reinterpretation`, `destructive_changes`, and `data_loss`. Common values are `allowed`, `bounded`, `local_only`, `approval_required`, and `prohibited`.

An allowed implementation choice is not permission to expand scope. An `approval_required` value stops the dependent action; it is not a request that an agent may self-approve.

### `evidence`

Known change classes are `normal_change`, `bug_fix`, `architecture_change`, `security_change`, `migration`, and `release`. A requirement is either one string or an array of independently required strings.

Known evidence values include `proposed`, `static_review`, `executed`, `smoke`, `targeted_test`, `failing_test_then_passing_test`, `full_suite`, `independent_review`, `adr_and_tests`, `forward_and_rollback_rehearsal`, `artifact_checksums`, and `cross_instrument_preflight`.

Record only evidence actually produced. A command named in a plan is not `executed`; a model reviewing its own output is not automatically `independent_review`.

### `escalate_on`

This unique list names events that return agency before the consequential action. Built-in events cover public-interface changes, destructive migrations, security boundaries, irreversible external actions, fidelity conflicts, acceptance-criterion failures, dependency additions, evidence failures, artifact mismatches, data-loss risk, and required ship decisions. Add domain-specific events as `x-*` values.

### `zones`

A zone has a unique optional `name`, a required `match`, and at least one partial control family or `escalate_on` list. A string match is path shorthand. An object match may constrain `path`, `component`, `workflow`, and `domain`; object dimensions are ANDed and array entries within a dimension are ORed.

Read [inheritance-and-delegation.md](inheritance-and-delegation.md) for exact matching and merge mechanics.

## Extensions

Use `x-` prefixes for every non-standard property, enum value, profile, event, evidence token, match dimension, or return token:

```yaml
x-acme-risk-owner: platform-team
fidelity:
  x-acme-protocol-bytes: x-acme-byte-identical
```

Extension names use lowercase kebab-case. A custom value is valid syntax, not automatically compatible semantics. Two unequal custom values have no implied ordering; resolution must either use a locally declared ordering or report a conflict.

Do not use `x-*` to relabel an operator approval, bypass a known critical field, or hide a contradiction. Strict validation may require a local extension registry.

## Effective form

An effective envelope is the materialized result for one explicit task context. It must expose:

- every built-in control dimension from the profile after root overrides;
- every applicable zone and inherited source;
- merged evidence and escalation requirements;
- any extension values used;
- no unresolved conflict; and
- authority provenance without converting pending decisions into approvals.

Stable source order is profile, root overrides, matched zones in declaration order, then inherited constraints. De-duplicate set values in first-seen order and sort object keys for display. Declaration order affects provenance and rendering only; it never grants a later zone permission to loosen an earlier one.

## When no envelope exists

Do not invent a permissive default. Build a conservative draft with `authority.origin: machine` and `authority.status: pending_operator` from explicit task and repository constraints. Until ratified, limit work to reversible inspection, planning, or a clearly isolated experiment; prohibit publication and irreversible actions; preserve public interfaces and data; and stop before any assumption whose answer changes the requested outcome.

If the repository already owns another equivalent format, use it and map these concepts internally rather than adding a competing file.
