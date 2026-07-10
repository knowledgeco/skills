# Inheritance and delegation mechanics

Use these algorithms to resolve an effective envelope for one task context and to compile a delegated child contract. They are intentionally independent of any agent vendor.

## Contents

- [Resolution inputs](#resolution-inputs)
- [Deterministic resolution](#deterministic-resolution)
- [Zone matching](#zone-matching)
- [Monotonic merge](#monotonic-merge)
- [Conflict handling](#conflict-handling)
- [Child-contract compilation](#child-contract-compilation)
- [Child-contract validation](#child-contract-validation)
- [Parent-visible escalation](#parent-visible-escalation)

## Resolution inputs

Resolve against explicit inputs:

```text
source envelope
task context: path(s), component(s), workflow(s), domain(s)
inherited parent constraints, if delegated
local extension ordering, if any
```

Do not guess a missing context value merely to activate or avoid a zone. Report which context dimensions were unavailable.

## Deterministic resolution

Apply this sequence:

1. Validate syntax and document kind.
2. Expand the selected built-in profile into a complete base. For an `x-*` profile, require a complete locally declared profile definition.
3. Apply explicit root control fields as replacements for profile defaults.
   - An active `operator` or `repository` source may deliberately make a profile more or less restrictive; the explicit value is the policy.
   - A pending `machine` source may keep or tighten a default. Treat an attempted loosening only as a proposal and leave the stricter value effective.
4. Match every zone against the explicit task context.
5. Merge all matching zones into the root result using the monotonic merge below. Zone declaration order affects provenance display, never constraint strength.
6. Merge inherited parent non-negotiables using the same monotonic rule. Parent constraints cannot be replaced by root fields or zones.
7. Union evidence and escalation obligations.
8. Fail resolution if any value is unordered, contradictory, incomplete, or dependent on a pending operator choice.
9. Emit the full effective controls plus provenance for the profile, root declarations, matched zones, and inherited constraints.

The schema contains machine-readable `x-knowledgeco-profile-defaults` and `x-knowledgeco-strictness` annotations. A validator should read those annotations rather than maintain a second copy of the constants.

## Zone matching

### Normalize context

- Convert path separators to `/`.
- Remove one leading `./`.
- Reject absolute paths, `..` segments, NULs, and empty canonical labels.
- Treat path matches as repository-root-relative.
- Treat component, workflow, and domain labels as lowercase canonical strings supplied by the repository; do not infer labels from filenames unless local rules say to.

### Match patterns

A string `match` is shorthand for `{path: <string>}`.

Use anchored glob semantics:

- literal characters match themselves;
- `?` matches one non-`/` character;
- `*` matches zero or more non-`/` characters;
- `**` as a full path segment matches zero or more complete segments; and
- the pattern must match the entire normalized value.

For an object match:

- every declared dimension must match (AND);
- one entry in a dimension's array must match (OR);
- an omitted dimension imposes no condition; and
- a declared dimension with no corresponding context value does not match.

An `x-*` match dimension requires a repository-defined matcher. Without one, fail closed for that zone and report the unsupported matcher.

### Multiple matches

Collect all matches before merging. Sort zone names or generated indices only for stable diagnostics. Do not use “last one wins,” and do not let a more specific path loosen a broader constraint. Specificity may explain diagnostics but has no authority of its own.

## Monotonic merge

For every matched-zone or inherited scalar:

1. If values are identical, retain the value.
2. If the control has a declared low-to-high strictness order, retain the stricter value.
3. If two values share an equivalence rank, choose the lexicographically smaller value for stable rendering and retain both sources in provenance.
4. If either value is a custom `x-*` value, use a local declared ordering; unequal unordered values conflict.
5. If the control has no order, unequal values conflict.

Merge evidence requirements as a stable set union. Render one requirement as a scalar and multiple requirements as an array in first-seen source order. Merge `escalate_on` the same way. The source order is profile/root, matching zones in declaration order, then inherited constraints; it affects rendering, not strength.

### Built-in low-to-high orders

| Control | Less restrictive to more restrictive |
|---|---|
| `autonomy.execution` | `high` < `medium` < `low` < `plan_only` < `approval_required` < `prohibited` |
| `autonomy.commits`, `autonomy.publication` | `allowed` < `approval_required` < `prohibited` |
| every fidelity dimension | `experimental` < `interpretive` < `adaptive` < (`bounded`, `bounded_interpretation`) < `preserve` < `preserve_unless_blocked` < `exact` < (`locked`, `unchanged`) < `approval_required` |
| every deviation dimension | `allowed` < (`bounded`, `local_only`) < `approval_required` < `prohibited` |
| `granularity.planning` | `milestone_to_feature` < `feature_to_acceptance_criterion` < `acceptance_criterion_to_symbol` < `one_symbol` |
| `granularity.execution_batch` | `milestone` < `one_feature` < `one_acceptance_criterion` < `one_file` < `one_symbol` |
| `granularity.diff_scope` | `repository` < `subsystem` < `component` < `local_only` < `one_file` < `one_symbol` |
| `granularity.commit_unit` | `milestone` < `independently_reversible` < `one_acceptance_criterion` < `one_file` < `one_symbol` |
| `granularity.checkpoint` | `milestone` < `each_commit` < `each_batch` < `each_file` |
| `granularity.verification_resolution` | `static_review` < `smoke` < `targeted` < `per_batch` < `full_suite` < `cross_instrument` |
| `granularity.operator_update` | `final_only` < `material_change_only` < `each_checkpoint` < `each_batch` < `each_file` |
| `granularity.subagent_task` | `one_subsystem` < `one_feature` < `one_acceptance_criterion` < `one_file` < `one_symbol` |

Values specialized to an experiment, migration, or release—such as `one_experiment`, `one_migration_step`, and `one_release_gate`—are not ordered against unrelated units. Unequal values conflict unless the repository declares an order.

`autonomy.stop_at` is also conflict-only: its values name qualitatively different boundaries. Evidence strategies accumulate rather than outrank each other.

## Conflict handling

A conflict is actionable when its diagnostic includes:

```text
control path
candidate values
source profile/root/zone/parent for each value
task context that activated the sources
whether a local ordering is missing or the values are inherently incompatible
the escalation event, normally fidelity_conflict
```

Do not silently select a value, discard a matching zone, or broaden the work context. Stop before work governed by the conflict. A machine may propose a resolution, but only the appropriate repository or operator authority may change the source declaration.

## Child-contract compilation

Compile a child contract only from the effective parent envelope, never from unresolved profile shorthand.

`parent_envelope.ref` is a local path relative to the child contract. `parent_envelope.context` records the exact path, component, workflow, and domain values used to resolve parent zones. The portable validator rejects absolute or parent-traversing references, loads and validates the parent, resolves that context, and compares the child against the measured effective controls. A symbolic parent name is not verifiable and is therefore insufficient for an active child contract.

```yaml
kind: delegated-child-contract
version: 1
authority:
  origin: parent
  status: active
objective: Implement offline queue replay
parent_envelope:
  ref: zoned-example.yaml
  context:
    component: sync
    workflow: offline-replay
    domain: field-data

inherited_nonnegotiables:
  autonomy.publication: prohibited
  product_behavior: exact
  data_loss: prohibited
  public_api: bounded
  # Continue with every remaining effective parent control.

tightened_constraints:
  public_api: unchanged

local_freedom:
  internal_data_structure: adaptive
  helper_layout: adaptive

work_limit:
  files:
    - src/sync/**
  scope: component
  completion_unit: one_acceptance_criterion

required_return:
  - changed_artifacts
  - verification_evidence
  - deviations
  - unresolved_assumptions
  - confidence
```

Compilation steps:

1. State one observable objective.
2. Copy every effective parent control into `inherited_nonnegotiables`; do not let the child silently decide that a parent constraint is irrelevant. Use documented flat aliases if preferred.
3. Record stricter child values separately in `tightened_constraints`; the inherited map still retains the measured parent value.
4. Name freedom only for child-local extension dimensions that do not replace a parent control.
5. Set `files` to repository-root-relative path patterns, a `scope` no broader than parent `granularity.diff_scope`, and one completion unit no larger than `granularity.subagent_task` and `granularity.execution_batch`. Free-form file prose is invalid. A non-repository scope needs a literal root prefix before any glob; `one_file` and `one_symbol` require one exact non-glob file path.
6. Copy every parent escalation event. Child-local escalation events may be added, never substituted.
7. Require the five standard return fields. Add an `x-*` return token only when a local consumer understands it.

Flat aliases in the brief map as follows:

| Child key | Canonical parent control |
|---|---|
| `product_behavior` | `fidelity.product_behavior` |
| `public_api` | `fidelity.public_api` |
| `data_loss` | `deviation.data_loss` |

Other keys may use a documented flat alias or a dotted control path. Preserve the mapping in validator diagnostics.

## Child-contract validation

Perform schema validation plus these semantic checks:

1. `authority.origin` is `parent` and status is `active`.
2. Every effective parent control is present, and every inherited value equals the effective parent value for the same canonical key.
3. Every `tightened_constraints` key exists in `inherited_nonnegotiables` and its value is equal or stricter.
4. `local_freedom` is disjoint from inherited and tightened keys after alias canonicalization.
5. Work scope does not exceed parent `granularity.diff_scope`, and the completion unit does not exceed either parent batch or subagent-task granularity.
6. `required_return` contains `changed_artifacts`, `verification_evidence`, `deviations`, `unresolved_assumptions`, and `confidence`.
7. Every parent escalation event remains present.
8. No operator decision changed state during compilation.

A child may issue a new contract for its own child only by repeating this compilation against its effective constraints. It may tighten inherited values and record the change in `tightened_constraints`; it may not erase the original inherited value.

## Parent-visible escalation

When a child believes a looser constraint is necessary:

1. Stop before the dependent action.
2. Return the affected constraint, current value, requested value, reason, alternatives attempted, and evidence.
3. Record it under `deviations` or `unresolved_assumptions`; do not edit the active child contract.
4. Let the parent resolve or route the decision. The parent may issue a replacement contract only if its own authority permits the change.
5. If the constraint originated with the operator or repository and the parent lacks authority to loosen it, escalate again rather than self-approve.

Parent visibility is necessary but not sufficient authority. A visible request is still pending until the proper owner decides it.
