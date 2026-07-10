# Interface copy inventory

## Discover copy before rewriting it

Identify the product's real copy sources:

- localization catalogs and message keys;
- component literals and route metadata;
- validation and API error mappings;
- notifications, emails, and background-job messages;
- assistant prompts and generated-output wrappers;
- public release or onboarding surfaces;
- tests and fixtures that encode exact language.

Prefer repository search over a manually curated list. Record generated or server-supplied copy separately when the client cannot own it.

## Inventory record

```yaml
- key: offline.queue.status
  surface: background-processing
  state: offline
  source_path: ui/messages/en.yaml
  text: "3 Field Records waiting to sync"
  term_refs: [field_record]
  constitution_refs: [context_rules.offline]
  exact: false
  evidence: rendered
  findings: []
```

Use stable keys where possible. Paths alone change too easily to anchor a term migration.

## Drift checks

For each inventory item, test:

1. every owned concept uses its preferred display term;
2. prohibited alternatives do not appear outside documented migration or quoted user content;
3. capitalization and pluralization match the term entry;
4. exact protected language is byte-for-byte correct where the rule requires it;
5. uncertainty and promises match measured behavior;
6. anthropomorphism stays within the declared limit;
7. context rules hold across normal, empty, loading, offline, failed, and recovered states;
8. the same action is named consistently in labels, confirmations, errors, and documentation.

Searches produce candidates, not automatic defects. A prohibited token may occur in code, a migration note, accessibility text, or user content. Inspect context before finding drift.

## Finding format

```yaml
finding:
  key: export.failure.title
  class: competing-term
  observed: "Session could not be uploaded"
  expected_term: "Field Record"
  evidence:
    source: ui/messages/en.yaml
    line: 184
  impact: "Failure state renames the product's primary object."
  proposed_change: "Field Record could not be uploaded"
  operator_verdict: null
```

Do not mark a proposed rewrite approved. Where copy carries cultural, spiritual, legal, or brand-sensitive meaning, route the alternative and its consequence to the operator.

## Generated copy

Wrap generated text in stable product language that states its status. Validate generated output for prohibited promises and term drift, but do not pretend a finite static scan guarantees all future generations. Record prompt, model, and sampling context when a reproduction matters.

## Migration

For a renamed term:

1. enumerate interface, stored-data, API, documentation, analytics, and support surfaces;
2. distinguish display-only changes from public-schema changes;
3. preserve compatibility aliases only where technically required;
4. keep the old term prohibited for new copy while migration remains active;
5. remove the migration note only after searches and runtime surfaces confirm completion.
