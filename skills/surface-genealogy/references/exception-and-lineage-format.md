# Exception and lineage format

Use exceptions to distinguish deliberate system breaks from drift. Use lineage to retain consequential transitions that the current artifact cannot explain.

## Exception entry

```yaml
exceptions:
  - id: live-workspace-edge
    area: live_workspace
    rule_broken: standard_page_padding
    classification: signature_asymmetry
    status: active
    identity_load: high
    rationale:
      status: documented
      text: The workspace must behave like an instrument surface, not a document.
      sources:
        - docs/SURFACE.md#workspace-exceptions
    guardrails:
      - Keep recovery controls inside the safe-area inset on narrow screens.
    review_triggers:
      - Primary workspace navigation changes.
    sources:
      - kind: implementation
        ref: src/workspace/layout
        supports: Edge-to-edge workspace geometry
```

Classify as `intentional_exception`, `signature_asymmetry`, `state_specific_deviation`, `accessibility_deviation`, `candidate_exception`, `unexplained_drift`, or `unknown`. Only a documented rationale can establish intentionality. Use `candidate_exception` for inferred intent and `unexplained_drift` when no governing reason is recoverable.

## Lineage event

```yaml
lineage:
  - id: compact-row-restored
    event: reinstated
    status: historical
    summary: Restored fixed row geometry after the card experiment.
    rationale:
      status: documented
      text: Comparison speed recovered in the representative archive workflow.
      sources:
        - decisions/result-layout.md
    artifact_refs:
      - src/results/result-row
```

Use events such as `introduced`, `modified`, `superseded`, `reinstated`, `audited`, or `unknown`. Keep a superseded or withdrawn event when it explains a surviving constraint or blocks a likely regression. This is not a release log.

## Audit protocol

1. Observe current behavior and structure before reading a maker narrative.
2. Compare the implementation with the current surface constitution.
3. Label each finding as recoverable fact, documented rationale, inference, or unknown.
4. Promote an inconsistency to an intentional exception only when evidence supports intent.
5. Record a high-identity conflict as unresolved when current artifacts disagree.
6. Preserve rejected and superseded paths; mark withdrawals rather than erasing them. Keep rejected-option and lineage-event IDs unique within their component so references remain unambiguous.
7. Delete prose that only restates the current implementation.

## Conflict handling

Current executable behavior establishes what exists; the active constitution establishes declared intent; genealogy explains only irreducible history. When they disagree, do not let the genealogy silently win. Record the conflict, identify the affected invariant and evidence, and leave any operator-owned resolution pending.

An accessibility-driven deviation is not a defect merely because it breaks a visual rule. Record the access requirement, the protected behavior, and any boundary that prevents the exception from spreading without review.
