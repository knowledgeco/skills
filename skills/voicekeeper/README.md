# Voicekeeper

**Preserve product identity through interface language, terminology, errors, and states without normalizing away operator-authored voice.**

Copy written one screen at a time tends to drift even when every sentence is grammatical. One concept acquires three names, errors speak in an infrastructure voice, and distinctive language gets replaced by generic SaaS reassurance. Voicekeeper turns product voice into a durable interaction contract and a testable term inventory.

## The idea in one line

**Product voice is an interaction system, not a late-stage wording pass.**

## What it does

- Captures voice posture, user relationship, technical depth, warmth, humor, formality, rhythm, uncertainty, and anthropomorphism.
- Owns preferred terms, prohibited alternatives, capitalization, pluralization, definitions, and migrations.
- Protects exact operator language from automatic normalization.
- Carries the same voice through labels, onboarding, empty states, errors, permissions, offline behavior, assistants, and notifications.
- Audits term drift, generic rhetoric, false promises, and inconsistent degraded-state copy.
- Leaves tone and naming approval blank until the operator actually decides.

## What's in here

```text
skills/voicekeeper/
  SKILL.md
  agents/openai.yaml
  references/
    voice-constitution-format.md
    interface-copy-inventory.md
    errors-states-and-naming.md
  README.md
```

The shared schema and worked example live at `schemas/voice-constitution.schema.json` and `examples/surface/voice-constitution-example.yaml`.

## Install

```bash
git clone https://github.com/knowledgeco/airworthiness
cp -R airworthiness/skills/voicekeeper "${CODEX_HOME:-$HOME/.codex}/skills/voicekeeper"
```

For Claude Code, copy the same folder to `~/.claude/skills/voicekeeper`. In Cursor, Windsurf, custom loops, or local models, load `SKILL.md` as a rule or prompt and make its references available. The repository artifacts—not the model vendor—carry continuity.

## Optional companions

Voicekeeper is standalone. It composes with [surface-charter](../surface-charter), [statewright](../statewright), [specimen-first](../specimen-first), and [surface-witness](../surface-witness). Existing public KnowledgeCo companions remain optional:

- [handoff-tracker](https://github.com/knowledgeco/handoff-tracker) for consequential naming decisions;
- [seamkeeper](https://github.com/knowledgeco/seamkeeper) for irreducible implementation intent;
- [pass-close](https://github.com/knowledgeco/pass-close) for truthful session closure;
- [second-instrument](https://github.com/knowledgeco/second-instrument) for independent language audits; and
- [release-preflight](https://github.com/knowledgeco/release-preflight) for shipped public-copy verification.

None is required.

## Contributing

Add a rule only when it prevents a real terminology fork, false promise, lost protected phrase, or operator-approval fabrication. Do not add generic style preferences.

## License

MIT — free to use, modify, fork, and redistribute, with attribution retained. See [LICENSE](../../LICENSE).

## About

Voicekeeper is a free offering from **KnowledgeCo Software**. It costs nothing and asks nothing — a small piece of how we think about building products whose language remains authored.

- GitHub: [@knowledgeco](https://github.com/knowledgeco)
- Threads: [@knowledgeco_sw](https://www.threads.net/@knowledgeco_sw)
