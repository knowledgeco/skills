# Evidence and human verdicts

## Witness compatibility

`independence` and `maker_relation` describe one witness and must agree:

| `maker_relation` | Allowed built-in `independence` values |
|---|---|
| `not-the-maker` | `different-instrument`, `fresh-context`, `different-method`, `artifact-floor` |
| `same-maker-different-method` | `different-method`, `artifact-floor` |
| `same-maker` | `self-reviewed-only` |

`artifact-floor` is an evidence floor, not a claim that the witness is independent. It means the review measured the artifact instead of relying on the maker narrative; the accompanying `maker_relation` still discloses who held that instrument. Portable validation fails an `x-*` independence value closed; a repository that needs one must extend both the schema and semantic validator with an explicit maker-relation compatibility registry first.

## Independence ladder

Prefer the strongest practical witness for the stakes:

1. `different-instrument` — another vendor, model family, or human specialist;
2. `fresh-context` — a new adversarial context that receives artifacts without maker narrative;
3. `different-method` — rendered measurement or interaction execution rather than the method that produced the surface;
4. `artifact-floor` — deterministic or artifact-based checks available in the current environment;
5. `self-reviewed-only` — the maker reviews its own work and discloses the limitation.

Independence is a property of the review arrangement, not the model name. Two seats using the same hidden narrative are not independent merely because they have different labels.

## Evidence classes

- `rendered-artifact` — directly observed in a specified render, capture, or build;
- `interaction-execution` — observed while executing a named flow;
- `implementation-trace` — located in source, tokens, or component configuration;
- `constitution-mismatch` — compared artifact evidence contradicts a cited constitution rule;
- `suspected-convergence` — a diagnostic signal that still needs corroboration or judgment;
- `human-verdict-required` — evidence can frame the question but cannot decide it;
- `not-testable` — current artifacts or environment cannot support the claim.
- `not-applicable` — the test does not govern this audited scope; the evidence observation records why.

Record source and observation for every evidence item. “Looks generic” without an artifact location, comparison, or rule is not evidence.

## Evidence-to-grade rules

| Finding status | Permitted grade |
|---|---|
| `no-finding` | `pass` |
| `suspected` | `advisory`, `human-verdict-required` |
| `confirmed` | `finding`, `blocker` |
| `withdrawn` | `pass`, `advisory` |
| `not-testable` | `not-testable` |
| `not-applicable` | `not-applicable` |

- A source trace cannot confirm rendered behavior by itself.
- A screenshot cannot confirm an interaction path by itself.
- A constitution mismatch requires both an artifact observation and the cited rule.
- Suspected convergence cannot become `blocker` solely through model preference.
- `not-testable` cannot become `pass` because no failure was seen.
- `not-applicable` requires a non-empty reason, an exclusively `not-applicable` evidence set, `decision_route: not-applicable`, `remediation: null`, and `human_verdict: null`; it cannot substitute for a test that merely lacked inputs or coexist with a substantive finding.
- A human verdict remains pending even when every machine check passes.
- A confirmed finding needs rendered, interaction, implementation, or constitution evidence; suspicion alone cannot confirm it.
- A withdrawal retains non-empty counterevidence, and a constitution mismatch cites at least one affected rule.

## Refutation protocol

For each suspected or confirmed finding:

1. state the claim narrowly;
2. identify evidence that would disprove it;
3. check declared identity load, exceptions, accessibility, platform convention, and default debt;
4. seek a counterexample in another relevant state or viewport;
5. mark the result `confirmed`, `downgraded`, or `withdrawn` with reasons.

Do not quietly edit a broad finding into a narrower true one. Preserve the original claim and record the downgrade.

## Blank human-verdict worksheet

```yaml
human_verdict:
  status: pending
  question: "Does this surface express the intended tension between precision and warmth?"
  evidence_refs:
    - "check:thumbnail-primary"
    - "check:copy-substitution-errors"
  model_recommendation:
    value: "revise-before-release"
    confidence: "moderate"
    tradeoff: "Revision delays release but protects the declared high-identity workflow."
  operator_choice: null
  operator_reason: null
```

Only the operator may replace `null` choice fields or mark the verdict decided. If a schema represents a decided verdict, it must identify `decided_by: operator`; that is a structural honesty check, not proof that the operator actually participated.

## Withdrawal record

```yaml
finding:
  status: withdrawn
  grade: pass
  statement: "The date picker exposes uncontrolled library identity."
counterevidence:
  - "Genealogy classifies the picker as conventional utility."
  - "The component follows platform accessibility behavior and occupies no high-identity workflow."
withdrawal_reason: "The audit initially ignored declared identity load."
```

Retaining withdrawals calibrates future audits and prevents the same false positive from recurring.
