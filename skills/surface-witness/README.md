# SurfaceWitness

**Audit whether an implemented product still expresses its declared surface identity without letting the maker become its only critic.**

A product can satisfy its component tests and still look interchangeable, lose its voice outside the happy path, or collapse into a vertical desktop stack on mobile. Maker context hides those failures. SurfaceWitness inspects the artifact users encounter, compares it with the product's own constitution, and separates observable mismatch from taste that only a human can judge.

## The idea in one line

**The instrument that made the surface must not be its only critic.**

## What it does

- Establishes and discloses the strongest practical witness independence.
- Audits rendered or executable artifacts before relying on maker narrative.
- Runs nine convergence tests covering identity, hierarchy, library residue, responsive mutation, copy, states, exceptions, and distinctiveness concentration.
- Classifies evidence, attempts refutation, and preserves withdrawn findings.
- Routes implementation defects separately from pending human-perception verdicts.
- Produces a structured, re-runnable surface audit without prescribing a house style.

## What's in here

```text
skills/surface-witness/
  SKILL.md
  agents/openai.yaml
  references/
    surface-audit-format.md
    convergence-tests.md
    evidence-and-human-verdicts.md
  README.md
```

The shared schema and worked example live at `schemas/surface-audit.schema.json` and `examples/surface/surface-audit-example.yaml` in the umbrella repository.

## Install

Clone the umbrella repository, then copy this skill into the agent's skill directory:

```bash
git clone https://github.com/knowledgeco/airworthiness
cp -R airworthiness/skills/surface-witness "${CODEX_HOME:-$HOME/.codex}/skills/surface-witness"
```

For Claude Code, copy the same folder to `~/.claude/skills/surface-witness`. For Cursor, Windsurf, custom loops, or local models, load `SKILL.md` as a project rule or system-prompt block and expose the reference files when the audit needs them. The behavioral contract is unchanged.

## Optional companions

SurfaceWitness is standalone. It composes with [surface-charter](../surface-charter), [statewright](../statewright), and [surface-genealogy](../surface-genealogy). Existing public KnowledgeCo companions remain optional:

- [handoff-tracker](https://github.com/knowledgeco/handoff-tracker) for consequential operator decisions;
- [seamkeeper](https://github.com/knowledgeco/seamkeeper) for irreducible implementation intent;
- [pass-close](https://github.com/knowledgeco/pass-close) for truthful session closure;
- [second-instrument](https://github.com/knowledgeco/second-instrument) for maker/witness evidence discipline; and
- [release-preflight](https://github.com/knowledgeco/release-preflight) for shipped-artifact verification.

None is required.

## Contributing

Add checks only when they can expose a distinct false claim or preserve a real operator judgment. A new synonym for “looks generic” is not a new instrument.

## License

MIT — free to use, modify, fork, and redistribute, with attribution retained. See [LICENSE](../../LICENSE).

## About

SurfaceWitness is a free offering from **KnowledgeCo Software**. It costs nothing and asks nothing — a small piece of how we think about building software with honest evidence and a human still holding the final verdict.

- GitHub: [@knowledgeco](https://github.com/knowledgeco)
- Threads: [@knowledgeco_sw](https://www.threads.net/@knowledgeco_sw)
