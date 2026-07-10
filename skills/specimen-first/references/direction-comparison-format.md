# Direction comparison format

Use one record to keep specimens comparable and the operator fork honest. Adapt field names to an established local decision format rather than creating a second ledger.

## Comparison record

```yaml
kind: surface-direction-comparison
version: 1
comparison_id: primary-workspace-directions
posture_source: surface.yaml#identity

pressure_cases:
  - id: dense-workspace
    task: "Compare and act on twenty active items"
    state: populated
    constraint: "No detail loss at a 1280px viewport"
    falsifies: "A direction that depends on sparse sample data"

directions:
  - id: direction-a
    label: "Machine-proposed descriptive name"
    structural_thesis: "Stable command field with persistent object context"
    specimen_artifacts:
      - "locally owned path or rendered artifact identifier"
    strengths:
      - "A concrete advantage observed in the specimen"
    costs:
      - "A real cost, including implementation or learning cost"
    risks:
      - "A condition under which the direction may fail"
    makes_easier:
      - "A user task or product evolution"
    makes_harder:
      - "A user task or product evolution"
    unresolved:
      - "A weakness still requiring evidence"

recommendation:
  source: machine
  direction_id: direction-a
  reason: "Evidence-based rationale that also names the cost"
  confidence: medium
  would_change_if:
    - "A named observation or operator priority"

operator_decision:
  status: pending
  selected_direction: null
  combination_instructions: null
  decided_by: null
```

## Non-rigging checks

- Give every direction the same required fields and pressure cases.
- Use neutral, descriptive labels; avoid names such as "safe" versus "visionary."
- State the best argument for every viable direction.
- Name the cost of the recommended direction and the evidence that would change the recommendation.
- Reject false options that differ only cosmetically.
- Add `no_direction_ready` when none has earned selection.

## Operator decision states

- `pending`: all operator-owned value fields remain `null`.
- `selected`: `selected_direction` and `decided_by: operator` come from the operator.
- `combine_requested`: record only the operator-supplied combination instructions; create and retest a new specimen.
- `rejected`: retain the compared options and the supplied rejection.
- `no_direction_ready`: a machine evidence outcome, not a substitute for operator taste.

A machine recommendation is advice, not choice. Never infer selection from silence, implementation momentum, or a request to "keep going."
