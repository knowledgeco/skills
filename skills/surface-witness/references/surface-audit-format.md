# Surface audit format

Use this format only when the repository has not established another audit record. Preserve a local format when it already carries the same evidence and operator boundaries.

## Contents

- [Discover the audit inputs](#discover-the-audit-inputs)
- [Portable YAML skeleton](#portable-yaml-skeleton)
- [Finding lifecycle](#finding-lifecycle)
- [Grades](#grades)
- [Re-run protocol](#re-run-protocol)

## Discover the audit inputs

Record exact paths or artifact identifiers for:

- the rendered build, deployed preview, or executable surface;
- the surface constitution and its revision;
- relevant state manifest entries;
- genealogy, exceptions, and accepted default debt;
- claimed responsive transformations;
- acceptance criteria and the implementation commit;
- the witness instrument and its relationship to the maker.

Do not substitute screenshots for an executable artifact when interaction is part of the claim. Do not substitute source inspection for rendered evidence when rendering is available.

## Portable YAML skeleton

```yaml
kind: surface-audit
version: 1
audit_id: surface-audit-2026-07-09

subject:
  artifact: "preview://build-184"
  implementation_ref: "0123456789abcdef"
  constitution: "product/surface.yaml@4"
  state_manifest: "product/states.yaml@2"
  genealogy: "product/surface-genealogy.yaml@3"

witness:
  independence: fresh-context
  maker_relation: not-the-maker
  disclosure: "Fresh agent received rendered artifacts and control files, not maker rationale."
  limitations:
    - "Touch-device behavior was not executable in this environment."

checks:
  - id: mobile-primary-workflow
    test: mobile-mutation
    input_artifact: "preview://build-184/viewport/390x844"
    method: "Execute create, interrupt, and resume flows at narrow width."
    evidence:
      - class: interaction-execution
        source: "run/mobile-create-184"
        observation: "Primary actions remain reachable without horizontal scrolling."
    finding:
      status: no-finding
      grade: pass
      statement: "The workflow mutates to a sequential mobile form."
    affected_rules:
      - "responsive.primary_workflow"
    counterevidence: []
    remediation: null
    decision_route: not-applicable
    human_verdict: null

operator_release_verdict:
  status: pending
  question: "Does the implemented surface preserve the intended product character strongly enough to ship?"
```

Omit a human-verdict object when no human judgment is implicated. When it is implicated, use a pending object until the operator supplies a decision; do not infer a decision from implementation activity.

## Finding lifecycle

Use one of these statuses:

- `no-finding` — the check produced no mismatch at its evidence level;
- `suspected` — evidence points to a problem but does not confirm it;
- `confirmed` — the artifact contradicts a declared rule or an executable claim;
- `withdrawn` — refutation showed that an earlier finding was wrong or already justified;
- `not-testable` — the required artifact or method was unavailable.
- `not-applicable` — the test does not govern the audited scope, with the reason retained as evidence.

A withdrawal keeps the original statement, the counterevidence, and the withdrawal reason. Append or supersede; never erase the path by which the finding was tested.

## Grades

- `pass` — no mismatch found at the stated evidence level;
- `advisory` — improvement opportunity without a declared-rule failure;
- `finding` — confirmed bounded mismatch;
- `blocker` — confirmed failure of a release or safety boundary;
- `human-verdict-required` — evidence is complete enough to ask, but the verdict is perceptual or strategic;
- `not-testable` — no honest grade is available.
- `not-applicable` — the test is outside the audited scope for the recorded reason.

`pass` means “this check did not find a mismatch,” not “the product is beautiful” or “the release is approved.”

## Re-run protocol

After remediation:

1. retain the original check identifier;
2. record the new artifact and implementation ref;
3. re-execute the original method before adding a new method;
4. preserve the prior finding as superseded or withdrawn;
5. record new evidence and limitations;
6. leave operator verdicts pending unless the operator answered them.

The portable audit accounts for each built-in convergence test exactly once. Keep an explicit `not-testable` record with the missing input when a test cannot run; add repository-local `x-*` checks without substituting them for built-ins.

Use `schemas/surface-audit.schema.json` to validate the portable format.
