# Surface constitution format

Use this format when a repository has no stronger local convention. The JSON Schema is authoritative for syntax; this reference explains authorship and maintenance.

## Contents

- [Artifact split](#artifact-split)
- [Authority states](#authority-states)
- [Machine-readable shape](#machine-readable-shape)
- [State and responsive coverage](#state-and-responsive-coverage)
- [Fidelity and granularity](#fidelity-and-granularity)
- [Decision records](#decision-records)
- [Maintenance](#maintenance)

## Artifact split

Use `surface.yaml` for parseable controls. Use `SURFACE.md` only for orientation that is costly to recover from YAML: the posture in one paragraph, high-identity areas, unresolved operator questions, and links to rendered evidence. Never keep two independently editable copies of the same rule.

When local files already carry these controls, update them instead. Record the mapping rather than introducing a competing constitution.

## Authority states

- `machine_proposed`: a model drafted the current values; no operator approval is implied.
- `pending`: the question has been surfaced and awaits operator action.
- `operator_confirmed`: use only when the operator actually confirmed the constitution and retain the local evidence reference.
- `unknown` or `unset`: the source artifacts do not establish a value.
- `superseded`: retain only when local history requires it; point to the successor.

Observed implementation is evidence of what exists, not proof of intended product identity.
Authority applies to the whole document. Terms such as `locked`, `intentional`, and `preserve` do not outrank `authority.status`: inside a `machine_proposed` constitution they remain proposals. They may hold comparison conditions steady, but they cannot evidence operator approval.

## Machine-readable shape

The following is a routing outline, not a valid finished file. Complete every empty grammar object from the shared schema before validation.

```yaml
kind: surface-constitution
version: 1
constitution_id: product-surface

authority:
  status: machine_proposed
  operator_confirmation: null

identity:
  posture: "A machine proposal stated as a concrete audience relationship"
  audience_relationship: "How the product treats and addresses its user"
  metaphors: ["one useful organizing metaphor"]
  tensions: ["precise but not sterile"]
  anti_goals: ["a named failure posture"]
  signature_traits: ["a recognizable behavior or form"]
  rejected_generic_patterns: ["a likely default to suppress"]

visual_grammar: {}
interaction_grammar: {}
content_grammar: {}
state_grammar: {}
responsive_grammar: {}
fidelity: {}
granularity: {}
references: []
synthesis_target: {}
distinctiveness_budget: {}
exceptions: []
operator_decisions: []
```

Complete the grammar objects with the fields documented by `schemas/surface-constitution.schema.json`. Use top-level `x-*` keys for deliberately local extensions; do not hide critical controls in arbitrary undeclared fields.

## State and responsive coverage

For each supported state, set one of:

- `specified`: provide visible behavior and an identity cue;
- `not_applicable`: provide a product-specific reason;
- `unknown`: the behavior cannot yet be recovered; or
- `pending`: a named decision is still open.

Do not call failed data "empty" or stale data "current." Responsive entries describe mutation: compression, reordering, sequentialization, drawers, dense-data and table transformations, persistent elements, and elements that must never disappear.

## Fidelity and granularity

Set fidelity independently for information architecture, primary workflow, brand posture, typography, layout composition, component geometry, microinteraction, copy, responsive transformation, and decorative detail. Use `locked`, `bounded`, `interpretive`, or `experimental` with notes when the label alone is ambiguous.

Set granularity independently at:

- `macro`: navigation, page composition, information architecture, primary hierarchy;
- `meso`: component families, forms, panels, data display, repeated patterns; and
- `micro`: line height, borders, icon weight, focus, alignment, and timing.

Each scale declares autonomy and a review unit. Granularity is the size of an autonomous move, not the amount of prose or decoration.

## Decision records

A pending record keeps authorship visible:

```yaml
- id: annotation-emphasis
  question: "Should annotations use color or typographic marks as their primary signal?"
  status: pending
  options:
    - id: color
      label: "Restrained color"
      tradeoff: "Faster scanning; depends more on palette discipline"
    - id: marks
      label: "Typographic marks"
      tradeoff: "Survives monochrome; adds symbol learning"
  machine_recommendation:
    source: machine
    option_id: marks
    reason: "The proposed posture values print-like durability."
    confidence: medium
  operator_choice: null
  decided_by: null
```

Keep decision IDs unique, keep option IDs unique within each decision, and require both `machine_recommendation.option_id` and a decided `operator_choice` to name one of that decision's options. Never convert a recommendation into `operator_choice`. When the operator decides, set `status: decided`, copy the supplied choice, and set `decided_by: operator`.

## Maintenance

Update the constitution when posture, a major workflow, design-system foundations, responsive behavior, or identity-bearing exceptions change. For narrow implementation changes, consult it without rewriting it. Validate after edits, then inspect the diff for accidental taste changes and fabricated authority.
