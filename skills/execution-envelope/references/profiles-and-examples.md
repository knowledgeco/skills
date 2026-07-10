# Profiles and examples

Profiles are visible conveniences, not hidden policy. Expand one built-in profile from the tables below, apply explicit source overrides, then apply zones and inherited constraints using [inheritance-and-delegation.md](inheritance-and-delegation.md).

## Contents

- [Choosing a profile](#choosing-a-profile)
- [Canonical defaults](#canonical-defaults)
- [Escalation sets](#escalation-sets)
- [Using and materializing profiles](#using-and-materializing-profiles)
- [Shipped examples](#shipped-examples)

## Choosing a profile

| Profile | Use for | Primary bias |
|---|---|---|
| `explore` | Isolated investigation where the answer is not yet known. | Broad method freedom; no commits, publication, public API change, data loss, or destructive action. |
| `prototype` | Reversible product learning with an acceptance target. | Fast bounded implementation with visible dependency and scope gates. |
| `production` | Normal shippable implementation. | Exact behavior and interfaces, reversible batches, executed evidence. |
| `surgical` | A narrow correction in a sensitive or stable area. | Symbol-sized work, locked surrounding contracts, no adjacent cleanup. |
| `migration` | Data or state transition with rollback consequences. | Approval before execution, reversible steps, forward-and-rollback evidence. |
| `release` | Verification of a candidate artifact before an operator publication gate. | Locked candidate, cross-instrument proof, operator-only publication and ship decision. |

Select the profile by task risk and operating phase, not by desired speed or model capability.

## Canonical defaults

The schema's `x-knowledgeco-profile-defaults` annotation is the machine-readable authority for these same values.

### Autonomy

| Field | explore | prototype | production | surgical | migration | release |
|---|---|---|---|---|---|---|
| `execution` | `high` | `high` | `high` | `medium` | `approval_required` | `low` |
| `commits` | `prohibited` | `allowed` | `allowed` | `allowed` | `allowed` | `prohibited` |
| `publication` | `prohibited` | `prohibited` | `prohibited` | `prohibited` | `prohibited` | `prohibited` |
| `stop_at` | `checkpoint` | `escalation` | `escalation` | `escalation` | `operator_review` | `operator_review` |

### Fidelity

| Field | explore | prototype | production | surgical | migration | release |
|---|---|---|---|---|---|---|
| `product_behavior` | `experimental` | `bounded` | `exact` | `exact` | `exact` | `exact` |
| `public_api` | `approval_required` | `bounded` | `exact` | `locked` | `exact` | `locked` |
| `data_schema` | `experimental` | `adaptive` | `approval_required` | `locked` | `locked` | `locked` |
| `architecture` | `experimental` | `adaptive` | `preserve_unless_blocked` | `preserve` | `preserve_unless_blocked` | `preserve` |
| `implementation` | `experimental` | `adaptive` | `adaptive` | `bounded` | `bounded` | `preserve` |
| `visual_design` | `interpretive` | `bounded_interpretation` | `bounded_interpretation` | `preserve` | `preserve` | `exact` |
| `operator_language` | `preserve` | `preserve` | `preserve` | `preserve` | `preserve` | `exact` |
| `compatibility` | `adaptive` | `bounded` | `exact` | `exact` | `exact` | `exact` |
| `performance` | `adaptive` | `bounded` | `bounded` | `preserve` | `bounded` | `exact` |
| `process` | `bounded` | `bounded` | `preserve` | `exact` | `exact` | `locked` |
| `product_workflow` | `interpretive` | `bounded` | `exact` | `exact` | `exact` | `exact` |

### Granularity

| Field | explore | prototype | production | surgical | migration | release |
|---|---|---|---|---|---|---|
| `planning` | `question_to_experiment` | `feature_to_acceptance_criterion` | `feature_to_acceptance_criterion` | `acceptance_criterion_to_symbol` | `migration_to_reversible_step` | `release_to_gate` |
| `execution_batch` | `one_experiment` | `one_acceptance_criterion` | `one_acceptance_criterion` | `one_symbol` | `one_migration_step` | `one_release_gate` |
| `diff_scope` | `isolated_spike` | `component` | `component` | `one_symbol` | `migration_scope` | `release_scope` |
| `commit_unit` | `none` | `independently_reversible` | `independently_reversible` | `independently_reversible` | `one_migration_step` | `one_release_gate` |
| `checkpoint` | `each_batch` | `each_batch` | `milestone` | `each_batch` | `each_batch` | `each_batch` |
| `verification_resolution` | `smoke` | `targeted` | `per_batch` | `targeted` | `full_suite` | `cross_instrument` |
| `operator_update` | `each_checkpoint` | `material_change_only` | `material_change_only` | `material_change_only` | `each_checkpoint` | `each_checkpoint` |
| `subagent_task` | `one_experiment` | `one_acceptance_criterion` | `one_acceptance_criterion` | `one_symbol` | `one_migration_step` | `one_release_gate` |

The specialized experiment, migration, and release units are meaningful only in their matching profile context. They do not acquire an implicit cross-profile size ranking.

### Deviation

| Field | explore | prototype | production | surgical | migration | release |
|---|---|---|---|---|---|---|
| `adjacent_refactors` | `prohibited` | `local_only` | `local_only` | `prohibited` | `prohibited` | `prohibited` |
| `new_dependencies` | `approval_required` | `approval_required` | `approval_required` | `prohibited` | `approval_required` | `prohibited` |
| `scope_expansion` | `bounded` | `approval_required` | `prohibited` | `prohibited` | `prohibited` | `prohibited` |
| `requirement_reinterpretation` | `bounded` | `bounded` | `prohibited` | `prohibited` | `prohibited` | `prohibited` |
| `destructive_changes` | `prohibited` | `approval_required` | `approval_required` | `prohibited` | `approval_required` | `prohibited` |
| `data_loss` | `prohibited` | `prohibited` | `prohibited` | `prohibited` | `prohibited` | `prohibited` |

### Evidence

| Field | explore | prototype | production | surgical | migration | release |
|---|---|---|---|---|---|---|
| `normal_change` | `executed` | `executed` | `executed` | `targeted_test` | `executed` | `full_suite` |
| `bug_fix` | `targeted_test` | `failing_test_then_passing_test` | `failing_test_then_passing_test` | `failing_test_then_passing_test` | `failing_test_then_passing_test` | `failing_test_then_passing_test` |
| `architecture_change` | `static_review` | `adr_and_tests` | `independent_review` | `independent_review` | `independent_review` | `independent_review` |
| `security_change` | `independent_review` | `independent_review` | `independent_review` | `independent_review` | `independent_review` | `independent_review` |
| `migration` | `forward_and_rollback_rehearsal` | `forward_and_rollback_rehearsal` | `forward_and_rollback_rehearsal` | `forward_and_rollback_rehearsal` | `forward_and_rollback_rehearsal` | `forward_and_rollback_rehearsal` |
| `release` | `cross_instrument_preflight` | `cross_instrument_preflight` | `cross_instrument_preflight` | `cross_instrument_preflight` | `cross_instrument_preflight` | `cross_instrument_preflight` |

An evidence value applies only if that change class occurs. Its presence in a preset does not claim the evidence has already been produced.

## Escalation sets

Every list below is a unique set. Effective output preserves first-seen source order while de-duplicating the union.

### `explore`

```yaml
- destructive_migration
- fidelity_conflict
- irreversible_external_action
- public_api_change
- security_boundary_change
```

### `prototype`

```yaml
- acceptance_criterion_failure
- destructive_migration
- fidelity_conflict
- irreversible_external_action
- new_dependency
- public_api_change
- scope_expansion
- security_boundary_change
```

### `production`

```yaml
- acceptance_criterion_failure
- destructive_migration
- fidelity_conflict
- irreversible_external_action
- public_api_change
- security_boundary_change
```

### `surgical`

```yaml
- acceptance_criterion_failure
- data_loss_risk
- destructive_migration
- fidelity_conflict
- irreversible_external_action
- new_dependency
- public_api_change
- scope_expansion
- security_boundary_change
```

### `migration`

```yaml
- acceptance_criterion_failure
- data_loss_risk
- destructive_migration
- fidelity_conflict
- irreversible_external_action
- public_api_change
- rollback_failure
- security_boundary_change
```

### `release`

```yaml
- artifact_mismatch
- evidence_failure
- fidelity_conflict
- irreversible_external_action
- security_boundary_change
- ship_decision_required
```

## Using and materializing profiles

A source envelope may declare only `kind`, `version`, `profile`, and `authority`, then add intentional overrides. Before acting or delegating:

1. materialize every default above;
2. record each explicit override and its authority;
3. apply all matching zones and inherited constraints monotonically;
4. expose the effective value and source for every dimension; and
5. stop on any unresolved or pending value governing the next action.

Do not edit a profile definition to make one task fit. Add an explicit source override when the authority owns that choice, or add a narrowly matched zone when the constraint is contextual. Use an `x-*` profile only when the repository declares its complete defaults and extension ordering.

## Shipped examples

Repository-level examples live under `examples/execution/`:

- `explore.yaml`, `prototype.yaml`, `production.yaml`, `surgical.yaml`, `migration.yaml`, and `release.yaml` materialize the six presets;
- `zoned-example.yaml` demonstrates path, component, workflow, and domain overlays; and
- `delegated-child-contract.yaml` demonstrates inherited non-negotiables, local freedom, a bounded work unit, and the required return.

The examples are fixtures, not operator decisions for a live project. Copying one does not transfer its authority; the destination repository or operator must establish the active source.
