# Statewright

**Make a workflow complete across the states users actually encounter, not only the populated happy path.**

The failure mode is demonstration completeness: the primary state renders, but empty data, stale data, loss of connectivity, interrupted operations, permissions, conflicts, errors, recovery, accessibility, or narrow-screen behavior remain undefined or unsafe.

## What it does

Statewright creates a scoped state manifest that connects visible conditions to preserved data, available and blocked actions, recovery paths, implementation status, evidence, copy, accessibility, and responsive behavior. It distinguishes missing, empty, partial, stale, and failed data, allows irrelevant states to be marked not applicable with a reason, and blocks completion claims on unimplemented required states.

It is standalone and does not require a framework, test runner, model, or house style.

## Repository contents

```text
skills/statewright/
  SKILL.md
  README.md
  agents/openai.yaml
  references/
    state-matrix-format.md
    workflow-state-protocol.md
    responsive-and-accessible-states.md
schemas/state-manifest.schema.json
examples/surface/state-manifest-example.yaml
```

## Install

Copy the complete `skills/statewright/` directory into a harness-specific or project-local skills directory. Harnesses that discover `SKILL.md` can load it directly. In another agent system, place the `SKILL.md` body in the always-loaded repository instructions or system prompt and retain the references beside it. This skill-only install includes the full behavioral format; optional machine validation additionally requires `schemas/state-manifest.schema.json`, `tools/validate_control_files.py`, and the root requirements from the Airworthiness repository.

The behavioral contract is model-agnostic; automatic triggering is the only harness-specific feature.

## Optional companions

Statewright works alone. Within this repository it can compose with `surface-charter` for state posture, `voicekeeper` for canonical copy, `surface-genealogy` for irreducible deviations, and `surface-witness` for independent review. Existing public KnowledgeCo skills remain optional:

- [HandOffTracker](https://github.com/knowledgeco/handoff-tracker) for operator-owned forks
- [Seamkeeper](https://github.com/knowledgeco/seamkeeper) for implementation intent
- [PassClose](https://github.com/knowledgeco/pass-close) for truthful session closure
- [SecondInstrument](https://github.com/knowledgeco/second-instrument) for independent evidence
- [ReleasePreflight](https://github.com/knowledgeco/release-preflight) for shipped-artifact verification

## Contributing

Add state rules only when they prevent a concrete completeness, recovery, access, or data-trust failure. Do not inflate the inventory with irrelevant states, passing evidence that was not observed, or human verdicts no human supplied.

## License and attribution

MIT. See [LICENSE](../../LICENSE). Statewright is a KnowledgeCo Software skill.
