# Specimen First

**Prove a product surface direction on real pressure cases before turning it into a design system.**

## Failure mode

Starting with tokens, primitives, and a component catalog makes the earliest library defaults expensive to question. Agents then generate variations that differ in color and polish while sharing the same hierarchy, workflow, and silhouette. The system is consistent before the product is distinctive.

## What it does

Specimen First requires teams and coding agents to:

- establish a proposed product posture;
- build structurally divergent directions;
- test comparable high-pressure screens, states, and responsive forms;
- expose honest strengths, costs, risks, and recommendation confidence;
- preserve the operator's direction choice as pending until supplied;
- allow the outcome `no_direction_ready`; and
- extract tokens, components, rules, and exceptions only from selected evidence.

Component libraries remain implementation infrastructure. Their retained, modified, replaced, and identity-dominating defaults stay visible.

## Repository contents

```text
specimen-first/
  SKILL.md
  README.md
  agents/openai.yaml
  references/
    specimen-protocol.md
    direction-comparison-format.md
    system-extraction.md
```

Surface-constitution examples that can supply posture and pressure constraints live under [`../../examples/surface/`](../../examples/surface/).

## Install

Copy `skills/specimen-first/` into the skill directory supported by your coding agent. For Codex, install it under `$CODEX_HOME/skills/specimen-first/` (normally `~/.codex/skills/specimen-first/`). Project-scoped harnesses may load the same folder from their own rules or skills location.

## Model-agnostic adaptation

The protocol depends on comparable artifacts and an explicit decision record, not a particular model or rendering stack. In a harness without skill auto-loading, place `SKILL.md` in its always-loaded rules surface or system prompt and retain direction records beside the product work.

## Optional companions

Specimen First is standalone. It can compose with:

- [Surface Charter](../surface-charter/) for product posture and constitution constraints;
- [HandOffTracker](https://github.com/knowledgeco/handoff-tracker) for the operator direction fork;
- [Seamkeeper](https://github.com/knowledgeco/seamkeeper) for irreducible implementation intent;
- [PassClose](https://github.com/knowledgeco/pass-close) for truthful session closure;
- [SecondInstrument](https://github.com/knowledgeco/second-instrument) for independent comparison; and
- [ReleasePreflight](https://github.com/knowledgeco/release-preflight) for shipped-artifact verification.

## Contributing

Add only mechanics that make structural divergence, comparison fairness, operator authorship, or evidence-based extraction more reliable. Never add a preferred aesthetic or a component library as the implied answer.

## License and attribution

MIT licensed; see [`../../LICENSE`](../../LICENSE). Specimen First is a KnowledgeCo Software skill.
