# System extraction

Read this only after an operator-selected direction or operator-requested combination has passed the refinement gate.

## Trace before generalizing

For every proposed reusable rule, identify:

1. the selected specimen and pressure case that demonstrated it;
2. the product problem it solved;
3. the constitution rule it expresses;
4. the range of contexts in which the evidence applies; and
5. an exception or stop condition.

If a token or component exists only because a library already provides it, classify the default before adopting it as product policy.

## Extraction record

```yaml
selection_source: "local operator decision record"
selected_direction: direction-a

extracted:
  tokens:
    - name: workspace-row-height
      value_or_rule: "compact range proven in dense-workspace specimen"
      evidence: specimen-a#dense-workspace
      applies_to: [result_rows, queue_rows]
  component_families:
    - name: status-bearing-row
      invariant: "Status remains at the leading edge without changing row geometry"
      evidence: specimen-a#degraded-list
  interaction_patterns: []
  writing_patterns: []
  responsive_rules: []
  state_rules: []
  exceptions: []
```

Use concrete values in the product repository; the example shows provenance, not a universal token set.

## Library residue inventory

Classify every composite library element used by the chosen direction:

- `retained`: the default is a deliberate conventional utility choice;
- `modified`: identify the product-owned change and evidence;
- `replaced`: identify why the composite conflicted with the chosen direction;
- `dominant`: library identity still outweighs product identity and needs a decision; or
- `unknown`: provenance or rationale cannot be recovered.

```yaml
library_residue:
  - area: date_picker
    source: library_default
    disposition: retained
    reason: "Conventional utility; custom behavior would add learning cost"
  - area: primary_navigation
    source: library_composite
    disposition: dominant
    reason: "Its hierarchy still determines the product silhouette"
    route: pending_operator
```

The goal is zero unconscious defaults, not zero defaults.

## Extraction review

- Remove rules with no selected-specimen evidence.
- Avoid turning one screen's accident into a global token.
- Preserve variation when different pressure cases require it.
- Keep explicit exceptions instead of distorting the base rule to cover every case.
- Re-run the selected pressure cases after extraction; a system that breaks the specimens has not captured them.
- Record any post-extraction generic convergence for independent review.

Do not claim that extracted rules are operator-approved beyond the exact selection and decisions the operator supplied.
