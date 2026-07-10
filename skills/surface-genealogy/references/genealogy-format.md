# Genealogy format

Use the repository's established format when one exists. Otherwise create the YAML control file below. In a full Airworthiness checkout, validate it with `schemas/surface-genealogy.schema.json` and `tools/validate_control_files.py`. A standalone skill-only install does not contain those shared assets, so use the format without claiming machine validation or copy the schema and validator from Airworthiness first.

## Record shape

```yaml
kind: surface-genealogy
version: 1

surface:
  id: archive-workspace
  name: Archive workspace
  constitution_ref: docs/SURFACE.md

components:
  - id: result-row
    name: result_row
    status: active
    purpose:
      primary: Rapid comparison
      secondary: Status recognition without opening detail
    identity_load:
      level: high
      basis:
        status: documented
        text: The left-edge status rhythm defines the primary scan pattern.
        sources:
          - docs/SURFACE.md#result-list
    history:
      status: partial
      known_facts:
        - The compact row predates the current component library.
      unknowns:
        - The original spacing study is unavailable.
    invariants:
      - Status remains on the left edge.
      - Selection does not change layout geometry.
    allowed_variance:
      - Secondary metadata may wrap on narrow screens.
    rejected_options:
      - id: result-cards
        option: Card-based result layout
        status: rejected
        rationale:
          status: documented
          text: Reduced scan speed and produced generic marketplace character.
          sources:
            - decisions/result-layout.md
    lineage: []
    sources:
      - kind: implementation
        ref: src/results/result-row
        supports: Current geometry and status placement

default_debt: []
exceptions: []
pending_operator_decisions: []
```

## Field rules

- `surface` names the local ownership boundary and points to the current constitution when one exists.
- `purpose` states the job that constrains the component. Do not use it for marketing language.
- `identity_load.level` is `high`, `medium`, or `conventional_utility`. Record a `basis` so the classification is not silently promoted to fact.
- `history.status` is `known`, `partial`, or `unknown`. Put observable history in `known_facts`; put cold trails in `unknowns` without supplying a plausible explanation.
- `invariants` are consequences a later change must preserve. Omit properties already obvious and cheap to recover.
- `allowed_variance` prevents preservation from becoming pixel freezing.
- `rejected_options` retain only options likely to recur or explain a current non-obvious shape.
- `lineage` records consequential transitions, not a chronological changelog.
- `sources` identify artifacts that support a fact. A source reference is not proof of the rationale unless it actually contains that rationale.

## Knowledge notes

Use the same object for rationales and classification bases:

```yaml
status: documented # documented | observed | inferred | unknown
text: Why this claim is classified this way, or null when nothing is recoverable
sources:
  - docs/decision-record.md
```

`documented` means the rationale is present in a repository or operator record. `observed` means the artifact demonstrates a property but not necessarily its reason. `inferred` is a machine interpretation that remains challengeable. `unknown` preserves the gap. Never relabel inference as documentation.

## Lifecycle

Keep stable entry IDs, including unique `rejected_options[].id` and `lineage[].id` values within each component. Change `status` to `superseded`, `retired`, or `withdrawn` instead of deleting a still-useful decision. Add a lineage event that names the new artifact or entry when the relationship is not recoverable from current structure. Remove an entry only when its residue no longer prevents ambiguity.
