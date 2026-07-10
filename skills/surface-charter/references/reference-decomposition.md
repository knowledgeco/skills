# Reference decomposition

Use references as parts inventories, not products to imitate.

## Procedure

1. Name the design problem before selecting references.
2. Give each reference a narrow role: `reference` or `anti_reference`.
3. Separate directly useful attributes from transferable principles.
4. Record product-specific structure that must not transfer.
5. Record attractive attributes that still conflict with this product.
6. Declare one synthesis target in the product's own terms.
7. Check the result without the source logos, colors, and copy. If its structure still reads as one source product, decompose again.

## Record shape

```yaml
references:
  - id: reference-a
    label: "Operator-supplied or locally documented source"
    role: reference
    authority: local_document
    problem_addressed: "Dense comparison without card fragmentation"
    attributes_to_borrow:
      - "persistent row alignment"
    attributes_to_reject:
      - "source-specific navigation taxonomy"
    transferable_principles:
      - "comparison improves when values retain stable columns"
    non_transferable_structure:
      - "the source product's entity model and workflows"

  - id: anti-reference-b
    label: "A named convergence risk"
    role: anti_reference
    authority: machine_proposed
    problem_addressed: "Suppress default dashboard composition"
    attributes_to_borrow: []
    attributes_to_reject:
      - "one rounded card per concept"
    transferable_principles: []
    non_transferable_structure:
      - "the anti-reference's page shell"

synthesis_target:
  statement: "A product-owned structural aim, not a collage instruction"
  combine:
    - "stable comparison geometry"
    - "the product's declared interaction posture"
  avoid:
    - "source navigation, terminology, and visual silhouette"
```

## Anti-reference discipline

An anti-reference suppresses a likely failure; it does not require the opposite of every trait. "No rounded cards" does not imply sharp boxes everywhere. State the failure being prevented and preserve accessible or conventional utility behavior when it remains useful.

## Evidence labels

Label each decomposition item as operator-supplied, documented locally, observed, inferred, or machine-proposed where the distinction matters. Never invent why the operator supplied a reference. If intent is unavailable, record `unknown` and ask only the decision that changes implementation.

## Synthesis test

A valid synthesis target answers:

- Which product problem will the borrowed attribute solve?
- Which constitution rule constrains it?
- What must remain recognizably product-owned?
- What resemblance would count as copying or generic convergence?

Reject the decomposition if it says only "like A, but with B's colors."
