# Surface Charter

**Turn product character into an explicit, durable constitution without imposing a house style or inventing operator taste.**

## Failure mode

Instructions such as "clean," "modern," or "premium" leave the consequential interpretation to whichever agent or component library acts next. The result may be polished yet generic, inconsistent across sessions, incomplete outside the happy path, and falsely described as approved.

## What it does

Surface Charter establishes repository-local control for:

- product posture, tensions, anti-goals, signature traits, and rejected defaults;
- visual, interaction, content, state, and responsive grammars;
- independent fidelity dimensions and macro/meso/micro work units;
- decomposed references and anti-references;
- high-, medium-, and conventional-identity areas;
- intentional exceptions and signature asymmetries; and
- explicit pending operator decisions.

It is aesthetic-neutral: a severe field instrument, playful consumer tool, quiet editorial workspace, or dense data surface can each have a valid constitution.

## Repository contents

```text
surface-charter/
  SKILL.md
  README.md
  agents/openai.yaml
  references/
    surface-constitution-format.md
    reference-decomposition.md
    distinctiveness-and-exceptions.md
```

The shared schema lives at [`../../schemas/surface-constitution.schema.json`](../../schemas/surface-constitution.schema.json), with divergent examples under [`../../examples/surface/`](../../examples/surface/).

## Install

Copy `skills/surface-charter/` into the skill directory supported by your coding agent. For Codex, install it under `$CODEX_HOME/skills/surface-charter/` (normally `~/.codex/skills/surface-charter/`). For project-scoped use, place the same folder in the repository's supported skill or instruction location.

## Model-agnostic adaptation

If a harness does not auto-load skills, place `SKILL.md` in its always-loaded rules surface or include it in the agent system prompt. Keep product-specific `surface.yaml` and `SURFACE.md` files in the product repository; the portable skill never owns their local vocabulary.

## Optional companions

Surface Charter is standalone. It can compose with:

- [Specimen First](../specimen-first/) to earn a direction before extracting a system;
- [HandOffTracker](https://github.com/knowledgeco/handoff-tracker) for consequential operator choices;
- [Seamkeeper](https://github.com/knowledgeco/seamkeeper) for continuity of irreducible implementation intent;
- [PassClose](https://github.com/knowledgeco/pass-close) for truthful session closure;
- [SecondInstrument](https://github.com/knowledgeco/second-instrument) for independent evidence; and
- [ReleasePreflight](https://github.com/knowledgeco/release-preflight) for shipped-artifact verification.

## Contributing

Add only rules that preserve operator control, prevent a named convergence failure, or make an ambiguity recoverable. Keep principle in `SKILL.md`, mechanics in `references/`, and product taste in product repositories.

## License and attribution

MIT licensed; see [`../../LICENSE`](../../LICENSE). Surface Charter is a KnowledgeCo Software skill.
