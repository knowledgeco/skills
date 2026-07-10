# Voice constitution format

Use the repository's own language artifacts when they already exist. The portable constitution is a fallback for durable rules, not a second copy catalog.

## Portable skeleton

```yaml
kind: voice-constitution
version: 1

identity:
  posture: "A field instrument speaking to a capable operator"
  user_relationship: "peer-to-peer, concise under pressure"
  technical_literacy: specialist
  warmth: reserved
  humor: prohibited
  formality: direct
  sentence_rhythm:
    - "short status clauses"
    - "one recovery instruction at a time"
  anthropomorphism: prohibited

certainty:
  measured_claims_only: true
  uncertainty_pattern: "Name what is unknown and the next available measurement."
  prohibited_promises:
    - "Everything is safe"
    - "This will definitely work"

mechanics:
  capitalization: sentence-case
  punctuation: "periods for status; no exclamation marks"
  button_labels: "verb first; name the affected object when consequence is high"

protected_language:
  - text: "Field Record"
    term_ref: field_record
    match: exact
    scopes: [navigation, export]
    source: operator
    status: protected

terms:
  - preferred: field_record
    display: "Field Record"
    prohibited_alternatives: [session, capture]
    definition: "A locally stored observation bundle."
    contexts: [navigation, export, recovery]
    capitalization: exact
    plural: "Field Records"
    migration: null

context_rules:
  errors: "State the condition, preserved data, recovery action, and next system action."
  offline: "Lead with local capability before unavailable network behavior."
  destructive: "Name the object and irreversibility; do not use reassurance."
  assistant_output: "Separate generated interpretation from measured fact."

prohibited_patterns:
  - pattern: "Oops"
    match: case-insensitive-literal
    reason: "Trivializes field failure."
  - pattern: "seamless"
    match: token
    reason: "Unsupported marketing promise."

operator_tone_verdict:
  status: pending
  question: "Does this voice feel appropriately calm under field pressure?"
```

## Field ownership

- Machine-proposed posture, alternatives, or findings must be labeled `proposed` outside operator-owned values.
- `source: operator` is valid only when the operator supplied the protected language.
- Keep unresolved decisions pending or unset. Do not convert model confidence into operator approval.
- Store actual interface strings in the product's copy catalog when one exists; the constitution governs them rather than duplicating them.

## Precedence

Apply rules in this order unless the local repository declares another:

1. protected exact language;
2. canonical term mechanics;
3. context-specific rule;
4. global mechanics;
5. general posture.

When two rules conflict at the same level, stop and surface the conflict. Do not silently choose the more generic one.

When protected exact language and a canonical term overlap in scope, the term must preserve the protected display form and capitalization. Its plural must preserve that display form, and its migration remains null while the protected status is active. A migration away from protected language requires the owning operator or product authority to change the protected record first.

## Versioning

Increment the artifact's local revision according to repository convention. `version: 1` identifies the portable schema contract, not the product's editorial revision. Preserve migrations for renamed terms until all stored, public, and interface surfaces have changed.

Validate the portable structure with `schemas/voice-constitution.schema.json`.
