# Airworthiness control-plane routing

Use the smallest discipline that governs the active failure seam. Each skill is standalone; related skills increase continuity or evidence without becoming dependencies.

## Routing map

| Situation | Primary skill | Related skill |
|---|---|---|
| Set autonomous work limits | [execution-envelope](skills/execution-envelope) | [handoff-tracker](https://github.com/knowledgeco/handoff-tracker) |
| Delegate to a subagent | [execution-envelope](skills/execution-envelope) | [second-instrument](https://github.com/knowledgeco/second-instrument) |
| Establish product character | [surface-charter](skills/surface-charter) | [handoff-tracker](https://github.com/knowledgeco/handoff-tracker) |
| Explore a surface direction | [specimen-first](skills/specimen-first) | [surface-charter](skills/surface-charter) |
| Preserve component intent | [surface-genealogy](skills/surface-genealogy) | [seamkeeper](https://github.com/knowledgeco/seamkeeper) |
| Complete real workflow states | [statewright](skills/statewright) | [voicekeeper](skills/voicekeeper) |
| Audit generic convergence | [surface-witness](skills/surface-witness) | [second-instrument](https://github.com/knowledgeco/second-instrument) |
| Preserve product language | [voicekeeper](skills/voicekeeper) | [surface-charter](skills/surface-charter) |
| End a session truthfully | [pass-close](https://github.com/knowledgeco/pass-close) | all active skills |
| Prepare a release | [release-preflight](https://github.com/knowledgeco/release-preflight) | [surface-witness](skills/surface-witness) |

## Control flow

```text
Operator intent
    ↓
Execution envelope
    ↓
Surface constitution, when surface work is involved
    ↓
Specimen selection, if identity is not established
    ↓
Delegated implementation with inherited child contracts
    ↓
State completion + genealogy residue
    ↓
Independent implementation and surface verification
    ↓
Session close
    ↓
Artifact preflight
```

This is a routing map, not a mandatory pipeline. Skip stages that do not govern the current work. No orchestration layer may fabricate an operator decision, taste verdict, approval, sign-off, override, listening verdict, or ship decision merely to keep the flow moving.

## Authority and precedence

1. Follow the product repository's current safety, contribution, and release protocols.
2. Apply explicit operator constraints and protected language.
3. Apply inherited parent constraints to delegated work; a child may tighten but not loosen them.
4. Apply the relevant portable skill discipline where local authority is silent.
5. Escalate incompatible constraints instead of silently selecting a convenient interpretation.

Portable schemas are fallback contracts. A product repository with an established equivalent retains its own names, locations, and machine-parsed formats.

## Artifact ownership

| Artifact | Portable fallback | Local owner |
|---|---|---|
| Execution envelope and child contract | `schemas/execution-envelope.schema.json` | Product repository/operator |
| Surface constitution | `schemas/surface-constitution.schema.json` | Product and design authority |
| Surface genealogy/default debt | `schemas/surface-genealogy.schema.json` | Product repository |
| State manifest | `schemas/state-manifest.schema.json` | Product workflow owners |
| Voice constitution and term inventory | `schemas/voice-constitution.schema.json` | Product/content authority |
| Surface audit | `schemas/surface-audit.schema.json` | Independent witness record |

Generated examples are proposals and teaching artifacts. They are never evidence that an operator selected a profile, surface direction, protected phrase, perceptual verdict, or release posture.

## Common routes

### Broad autonomous implementation

Resolve the envelope, expose actual effective settings after profile and zone expansion, and compile the relevant subset into each child contract. Route public-interface, destructive, security, fidelity, or irreversible conflicts to the operator. Evidence requirements determine the verification seat and method.

### New or generic-looking product surface

Establish posture and anti-goals with SurfaceCharter. If no direction has been chosen, use SpecimenFirst on representative high-pressure screens. Extract a system only from selected evidence, record irreducible lineage/default debt, complete relevant states and copy, then audit the rendered result through SurfaceWitness.

### Consequential unresolved decision

Present the viable options, a model recommendation with its cost and confidence, and a blank operator choice. HandOffTracker can preserve the fork. Do not turn continued implementation into evidence that the operator approved one option.

### Release boundary

Meet the active envelope's release evidence, verify visible claims with SurfaceWitness when relevant, then apply ReleasePreflight to the actual shipped bytes. The agent produces evidence; the human retains publication and ship/no-ship authority.
