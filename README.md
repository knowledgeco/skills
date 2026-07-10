# Airworthiness

*Airworthiness — for the solo developer who still needs a team to make it fly.*

Airworthiness gives coding agents explicit operating boundaries without making the operator micromanage implementation. This repository adds two portable control planes to the existing KnowledgeCo skill family:

- **Execution control** governs autonomy, fidelity, granularity, deviation, evidence, escalation, and delegated inheritance.
- **Surface control** governs product posture, visual and interaction grammar, voice, real state completeness, design lineage, specimen selection, and independent surface evidence.

The operating model is **bounded autonomy with operator-adjustable resolution**. Agents may plan and execute within the active contract; they may not silently decide what is close enough, enlarge the permitted work unit, weaken proof, replace identity-bearing choices with defaults, or fabricate an operator verdict.

## Skills in this repository

| Skill | Control seam |
|---|---|
| [execution-envelope](skills/execution-envelope) | Compile explicit work limits and inherited delegation contracts. |
| [surface-charter](skills/surface-charter) | Establish the product's durable surface constitution. |
| [specimen-first](skills/specimen-first) | Prove a surface direction before extracting a system. |
| [surface-genealogy](skills/surface-genealogy) | Preserve only irreducible lineage behind identity-bearing patterns. |
| [statewright](skills/statewright) | Complete workflows across their relevant real state space. |
| [surface-witness](skills/surface-witness) | Independently audit fidelity and generic convergence in rendered artifacts. |
| [voicekeeper](skills/voicekeeper) | Preserve product voice, terminology, exact language, errors, and states. |

Every skill is installable and useful alone. Composition is explicit but optional; no skill requires another KnowledgeCo skill to function.

## Existing KnowledgeCo skills

The new family extends rather than replaces five public disciplines:

- [handoff-tracker](https://github.com/knowledgeco/handoff-tracker) — operator-facing decisions at consequential forks;
- [seamkeeper](https://github.com/knowledgeco/seamkeeper) — irreducible intent inside the work;
- [pass-close](https://github.com/knowledgeco/pass-close) — truthful session-boundary state in the repository's own format;
- [second-instrument](https://github.com/knowledgeco/second-instrument) — maker/witness separation and evidence integrity;
- [release-preflight](https://github.com/knowledgeco/release-preflight) — proof measured from shipped bytes before a human release gate.

See [CONTROL-PLANE.md](CONTROL-PLANE.md) for routing and composition.

## Install

Clone the repository:

```bash
git clone https://github.com/knowledgeco/airworthiness
```

Install one skill for Codex:

```bash
cp -R airworthiness/skills/execution-envelope "${CODEX_HOME:-$HOME/.codex}/skills/execution-envelope"
```

Install the whole new family for Codex:

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
cp -R airworthiness/skills/* "${CODEX_HOME:-$HOME/.codex}/skills/"
```

For Claude Code, use `~/.claude/skills/` instead. For Cursor, Windsurf, custom agent loops, or local models, load a selected `SKILL.md` in the harness's project rules or system prompt and expose its directly linked references. Only automatic triggering is harness-specific; the disciplines and repository artifacts are model-agnostic.

## Repository layout

```text
skills/       seven installable skill packages
schemas/      JSON Schema Draft 2020-12 control contracts
examples/     valid execution and surface control files
tools/        offline control-file validator
tests/        valid and invalid fixtures plus semantic tests
```

Detailed mechanics stay in each skill's `references/`; routinely loaded `SKILL.md` files stay at the principle and behavioral-contract level. Product repositories continue to own their actual envelopes, constitutions, state manifests, genealogy, copy catalogs, and exceptions.

## Validate control files

The validator uses `jsonschema` and `PyYAML`; it does not access the network or rewrite inputs.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python tools/validate_control_files.py examples
```

Use strict discovery when every YAML or JSON file in the target is expected to be a supported control file:

```bash
.venv/bin/python tools/validate_control_files.py --strict examples
```

Show an execution profile expanded to effective controls, optionally for a matching zone target:

```bash
.venv/bin/python tools/validate_control_files.py --show-effective --target src/public-api/client.py --component api examples/execution/zoned-example.yaml
```

The effective form includes deterministic per-control provenance for profile defaults, explicit root declarations, and every matching zone. Active delegated child contracts carry a local `parent_envelope.ref` plus resolution context so validation can compare inherited values and work-unit size with the measured parent rather than trusting a child-authored summary.

Run the test suite:

```bash
.venv/bin/python -m unittest discover -s tests -v
```

`x-*` values and top-level keys are the documented extension surface. Arbitrary unknown values and critical top-level keys fail rather than becoming silent policy.

## Concise workflow

1. Resolve an execution envelope before substantial or delegated work.
2. Resolve a surface constitution when the work changes the product users perceive.
3. Use specimens before system extraction if identity is not established.
4. Delegate only the relevant inherited constraints; a child may tighten but never loosen them silently.
5. Complete relevant states and retain only irreducible genealogy residue.
6. Verify implementation and surface claims with the strongest practical independent instrument.
7. Close the session and preflight releases through the repository's own protocols.

No stage may fill an operator-owned choice merely to keep the workflow moving.

## Contribution principle

Every rule must prevent a predictable failure, make a false claim impossible, preserve operator control, remove future-session ambiguity, or counter a specific convergence pressure. Delete ceremonial rules. Keep examples concrete, control files diffable, and local product authority local.

## License

MIT — free to use, modify, fork, and redistribute, with attribution retained. See [LICENSE](LICENSE).

Airworthiness is a free offering from **KnowledgeCo Software**.

- GitHub: [@knowledgeco](https://github.com/knowledgeco)
- Threads: [@knowledgeco_sw](https://www.threads.net/@knowledgeco_sw)
