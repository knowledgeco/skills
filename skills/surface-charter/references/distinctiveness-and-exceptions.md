# Distinctiveness and exceptions

Concentrate expression where users learn the product; leave utility conventional when convention improves use.

## Allocate identity load

For every recurring area, assign:

- `high`: behavior or form users would associate with this product; changes require constitution review.
- `medium`: supports the posture but may follow shared patterns; review as a family.
- `conventional`: utility where novelty adds little; retain accessible defaults deliberately.

Give each allocation a product-specific reason. A budget with everything marked `high` is not a budget.

```yaml
distinctiveness_budget:
  budget_rule: "Concentrate expression in the live workspace and status language."
  allocations:
    - area: live_workspace
      identity_load: high
      reason: "Primary learned interaction and recognizable silhouette"
    - area: secondary_forms
      identity_load: medium
      reason: "Density matters; control mechanics may remain familiar"
    - area: date_picker
      identity_load: conventional
      reason: "Platform familiarity is more valuable than novelty"
```

## Classify departures

- **Drift**: an accidental divergence from a known rule. Reconcile or explicitly reclassify it.
- **Inconsistency**: conflicting treatments without a justified distinction. Unify or surface the missing distinction.
- **Exception**: a bounded rule break for a documented need.
- **Signature asymmetry**: a recurring, identity-bearing exception that is part of the product grammar.

Do not promote drift into an exception merely to avoid repair.

## Exception record

```yaml
exceptions:
  - area: live_workspace
    rule_broken: standard_page_padding
    reason: "The workspace must read as an instrument surface, not a document."
    classification: signature_asymmetry
    status: proposed
    authority: machine_proposed
```

Use `status: intentional` only after an operator decision or an authoritative local record establishes intent. Use `observed` with `authority: implementation_observed` when the code proves the departure but not its rationale. Leave the rationale `unknown` rather than laundering an inference into history.

## Review questions

- Does the high-identity set have a coherent center of gravity?
- Could a conventional area become simpler by retaining the platform or library default?
- Does an exception solve a concrete workflow, accessibility, or identity need?
- Would removing a claimed signature asymmetry make the product less recognizable in structure or behavior?
- Is a one-off flourish consuming budget without carrying product meaning?

Novelty is not proof of identity. Repeated, product-specific consequence is.
