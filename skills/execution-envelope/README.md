# Execution Envelope

**Give autonomous coding agents room to execute without giving them silent control over fidelity, work-unit size, evidence, deviation, or escalation.**

## Failure mode

An agent receives broad authority and quietly treats it as authority to reinterpret requirements, widen a batch, relax proof, publish, or delegate looser instructions. The result may look autonomous and productive while crossing boundaries the operator never surrendered.

## What it does

Execution Envelope separates seven controls that are often collapsed into one autonomy setting:

- execution authority;
- multidimensional fidelity;
- multidimensional granularity;
- permitted deviation;
- required evidence;
- escalation boundaries; and
- inherited constraints for child agents.

Profiles provide visible starting points, zones tighten controls for particular paths, components, workflows, or domains, and delegated child contracts carry the relevant non-negotiables forward. Operator choices remain operator-owned; machine proposals are labeled and kept separate.

## Repository contents

```text
skills/execution-envelope/
  SKILL.md
  README.md
  agents/openai.yaml
  references/
    execution-envelope-format.md
    inheritance-and-delegation.md
    profiles-and-examples.md
schemas/execution-envelope.schema.json
examples/execution/
```

The skill folder is standalone behavioral guidance. The repository-level [schema](../../schemas/execution-envelope.schema.json) and [examples](../../examples/execution/) add machine validation and fixtures without making another skill a dependency.

## Install

Copy `skills/execution-envelope/` into the skill directory used by the coding harness. For Codex, for example:

```bash
cp -R skills/execution-envelope ~/.codex/skills/execution-envelope
```

For Claude Code, Cursor, Windsurf, a local model, or a custom loop, load `SKILL.md` as project or agent instructions and retain its `references/` directory beside it. Adapt the installation path, not the behavioral contract. A harness without automatic skill discovery can load the file explicitly whenever a trigger in its description applies.

Keep the product repository's actual envelope, vocabulary, and exceptions in that product repository. This portable skill does not claim ownership of local formats.

## Optional companion skills

Execution Envelope works alone. It can also route distinct seams to KnowledgeCo's public skills:

- [HandOffTracker](https://github.com/knowledgeco/handoff-tracker) for consequential operator decisions;
- [Seamkeeper](https://github.com/knowledgeco/seamkeeper) for durable implementation-intent residue;
- [PassClose](https://github.com/knowledgeco/pass-close) for truthful session state;
- [SecondInstrument](https://github.com/knowledgeco/second-instrument) for independent evidence; and
- [ReleasePreflight](https://github.com/knowledgeco/release-preflight) for artifact release integrity.

These are optional compositions, not prerequisites.

## Contributing

Add a rule only when it prevents a concrete loss of operator control, false evidence claim, inheritance ambiguity, or silent boundary crossing. Keep governing principles in `SKILL.md` and mechanical fields, algorithms, and examples in `references/`.

## License and attribution

MIT licensed; see [LICENSE](../../LICENSE). Execution Envelope is a KnowledgeCo Software skill.
