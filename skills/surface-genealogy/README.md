# Surface Genealogy

**Preserve the small amount of surface history that future authors cannot recover from the product itself.**

The failure mode is accidental normalization: a later refactor removes a signature asymmetry, revives a rejected generic layout, or lets a component library carry the product's identity because the visible artifacts cannot explain why the current choice exists.

## What it does

Surface Genealogy applies a recoverability test before writing history. It records only irreducible component invariants, permitted variance, rejected options, intentional exceptions, and default debt. It distinguishes documented rationale, observed facts, inference, and unknown history; superseded decisions remain recoverable. Identity load controls review strength, while conventional utility controls may remain conventional.

It is standalone and does not prescribe an aesthetic, framework, component library, or model.

## Repository contents

```text
skills/surface-genealogy/
  SKILL.md
  README.md
  agents/openai.yaml
  references/
    genealogy-format.md
    default-debt-format.md
    exception-and-lineage-format.md
schemas/surface-genealogy.schema.json
examples/surface/genealogy-example.yaml
```

## Install

Copy the complete `skills/surface-genealogy/` directory into a harness-specific or project-local skills directory. Harnesses that discover `SKILL.md` can load it directly. In another agent system, place the `SKILL.md` body in the always-loaded repository instructions or system prompt and retain the references beside it. This skill-only install includes the full behavioral format; optional machine validation additionally requires `schemas/surface-genealogy.schema.json`, `tools/validate_control_files.py`, and the root requirements from the Airworthiness repository.

The behavioral contract is model-agnostic; automatic triggering is the only harness-specific feature.

## Optional companions

Surface Genealogy works alone. Within this repository it can compose with `surface-charter` for current surface rules, `statewright` for state-specific deviations, and `surface-witness` for independent audits. Existing public KnowledgeCo skills remain optional:

- [HandOffTracker](https://github.com/knowledgeco/handoff-tracker) for operator-owned forks
- [Seamkeeper](https://github.com/knowledgeco/seamkeeper) for implementation intent
- [PassClose](https://github.com/knowledgeco/pass-close) for truthful session closure
- [SecondInstrument](https://github.com/knowledgeco/second-instrument) for independent evidence
- [ReleasePreflight](https://github.com/knowledgeco/release-preflight) for shipped-artifact verification

## Contributing

Add a rule only when it prevents a distinct lineage failure or preserves operator control. Keep recoverable facts in the surface and implementation; keep only non-recoverable residue here. Never invent missing history or human approval.

## License and attribution

MIT. See [LICENSE](../../LICENSE). Surface Genealogy is a KnowledgeCo Software skill.
