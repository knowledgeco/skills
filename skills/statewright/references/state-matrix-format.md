# State matrix format

Use the repository's established format when one exists. Otherwise create the YAML manifest below. In a full Airworthiness checkout, validate it with `schemas/state-manifest.schema.json` and `tools/validate_control_files.py`. A standalone skill-only install does not contain those shared assets, so use the format without claiming machine validation or copy the schema and validator from Airworthiness first.

## Contents

- [Manifest shape](#manifest-shape)
- [Required distinctions](#required-distinctions)
- [Human verdict integrity](#human-verdict-integrity)
- [Completion](#completion)

## Manifest shape

```yaml
kind: state-manifest
version: 1

workflow:
  id: field-inspection-sync
  name: Capture and sync a field inspection
  scope: From opening an assigned site through confirmed server receipt
  success_condition: The accepted inspection has a server receipt and the local draft remains traceable.

completion:
  status: incomplete
  blocking_state_ids:
    - sync-conflict

states:
  - id: offline-capture
    state: offline
    custom_state: null
    applicability: required
    applicability_reason: Field connectivity is intermittent.
    implementation:
      status: implemented
      artifacts:
        - src/inspection/offline-queue
    trigger: Connectivity is lost before server receipt.
    user_visible_condition: Offline status remains visible beside the local save state.
    data:
      condition: current
      preserved:
        - Form values
        - Captured media references
      unavailable:
        - Server receipt
      risk: Unsynced work must not be mistaken for accepted work.
    actions:
      available:
        - id: save-local
          label_source: copy.inspection.save_on_device
          effect: Persist the draft to the local queue.
      blocked:
        - id: claim-submitted
          explanation: Server receipt is unavailable while offline.
          explained_before_attempt: true
    recovery:
      kind: automatic
      actions:
        - Retry queued submission when connectivity returns.
      success_condition: A server receipt is attached to the queued inspection.
      preserves_input: true
    evidence:
      - class: integration_test
        ref: tests/offline-queue-reconnect
        result: passed
        observed: Draft survives restart and submits once after reconnect.
    human_verdict:
      status: pending
      question: Is the distinction between saved locally and submitted unmistakable in field use?
      verdict: null
      rationale: null
      recorded_by: null
    accessibility:
      focus: Keep focus on the initiating control; expose status in the workflow heading.
      announcement: Announce offline and local-save changes through a polite status region.
      keyboard: Keep local save and retry reachable in workflow order.
      reduced_motion: Replace the syncing animation with a static status change.
      non_color_signal: Pair color with text and a status icon.
      contrast: Use the product's required text and icon contrast thresholds.
    responsive:
      narrow_screen_transformation: Move the persistent status into a compact sticky header.
      information_priority: Show local-save state before queued metadata.
      recovery_action_location: Keep retry beside the queue status rather than inside an overflow menu.
      preserved_elements:
        - Offline label
        - Local-save confirmation
        - Retry action
    copy_source:
      kind: canonical_inventory
      ref: copy/inspection-states.yaml
    test_bindings:
      - kind: acceptance_test
        ref: acceptance/offline-inspection.md#reconnect
        covers:
          - recovery
          - data_preservation
          - accessibility
```

## Required distinctions

Use `data.condition` to keep `missing`, `empty`, `partial`, `stale`, `failed`, `current`, `none`, and `unknown` distinct. A zero-row result is `empty`; an uncompleted request is `failed`; an absent required field is `missing`. Do not reuse one surface for these conditions unless their actions and truth are genuinely identical.

`applicability` is `required`, `not_applicable`, or `unknown`. A not-applicable or unknown state needs an explicit reason. It does not need the full behavior matrix. A required state does.

`implementation.status` is measured separately from design intent: `implemented`, `partial`, `planned`, `missing`, `unknown`, or `not_applicable`. A designed state with no implementation remains `planned` or `missing`.

## Human verdict integrity

Use `pending` with null verdict fields until a human supplies a perceptual or strategic judgment. A recorded verdict must identify `recorded_by: operator`; a machine cannot promote its recommendation into that field. Use `not_required` only when the criterion is fully operational and no human judgment is being requested.

## Completion

Set `completion.status` to `complete` only when every required state is implemented, every required evidence item passes, and every `test_bindings` entry has matching passed evidence with the same reference and compatible class. Otherwise use `incomplete`, `unknown`, or `not_claimed` and list known blockers by stable state ID. Schema validation proves shape; the validator's semantic pass must prove blocker references and completion consistency.
