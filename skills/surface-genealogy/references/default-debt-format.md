# Default debt format

Default debt names how much product identity is being delegated to a library, platform, template, generator, or legacy implementation. It is an awareness ledger, not a mandate to customize everything.

## Entry

```yaml
default_debt:
  - id: date-picker-default
    component: date_picker
    identity_load: conventional_utility
    source:
      kind: library_default
      detail: Calendar interaction and geometry
    status: accepted
    authority: repository_record
    rationale:
      status: documented
      text: Differentiation adds no product value to this utility interaction.
      sources:
        - docs/SURFACE.md#utility-controls
    risk: null
    replacement_target: null
    review_triggers:
      - The default fails accessibility requirements.
```

## Status and authority

| Status | Meaning |
|---|---|
| `accepted` | A documented decision keeps the default without an active replacement obligation. |
| `tolerated` | A documented decision keeps the default temporarily despite a known mismatch. |
| `unresolved` | No disposition has been made. Do not silently convert this to accepted. |
| `scheduled_for_replacement` | A documented plan identifies a replacement target or trigger. |
| `retired` | The debt no longer applies, but its record remains useful. |
| `unknown` | The implementation is known to be default-derived, but its disposition cannot be recovered. |

Use `authority` to separate `operator_decision`, `repository_record`, `implementation_fact`, `machine_proposal`, and `unknown`. An agent may propose a disposition, but a `machine_proposal` cannot become `accepted`, `tolerated`, or `scheduled_for_replacement` without a documented human or repository decision.

## Debt economy

- Record a default when it carries identity, creates a known product mismatch, or could be mistaken for a deliberate product choice.
- Accept conventional utility without apology when customization adds no product value.
- Concentrate replacement work in high-identity areas rather than scattering novelty across every control.
- State a concrete risk or replacement target when one exists; use `null` rather than inventing one.
- Add review triggers that could change the disposition, such as accessibility failure, library migration, or promotion into a high-identity workflow.
- Retire rather than erase an entry when the old default explains current lineage or prevents reintroduction.

The target condition is zero **unconscious** defaults. A ledger with zero entries is not evidence that no default debt exists.
