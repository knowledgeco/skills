# Workflow state protocol

## Establish the boundary

Name one user goal, its entry condition, and its observable success condition. Split the manifest when two paths preserve different data, expose different recovery, or could be completed independently.

## Select states by consequence

Include a state when it changes at least one of:

- what the user can truthfully believe;
- what data is present, trusted, stale, partial, failed, or preserved;
- which actions are available or blocked;
- what recovery is possible;
- what assistive technology must announce;
- how the workflow transforms on a narrow screen.

Consider the standard inventory, but do not satisfy a quota. Record `not_applicable` only when a reader is likely to expect the state and its absence needs explanation. Use `unknown` when applicability itself cannot yet be established.

## Design each applicable state

1. State the trigger and visible condition without implying success that has not occurred.
2. Name preserved and unavailable data. Preserve user input through recoverable failures unless a documented safety rule prohibits it.
3. Expose available actions and explain blocked actions before a destructive or unsupported attempt.
4. Define recovery as a real transition with a success condition. A recoverable error without an action is not recoverable.
5. Keep stale, offline, queued, and degraded status visible for as long as it affects trust.
6. Preserve layout during loading where it reduces disorientation, but never fabricate skeleton content that looks like real data.
7. Source copy from the local voice inventory or name the local source explicitly.
8. Specify access and responsive behavior before calling the state designed.

## Connect the implementation

Bind each required state to the strongest available artifacts without prescribing a framework:

- acceptance tests for workflow truth and recovery;
- component stories for deterministic render states;
- visual fixtures for layout and non-color signaling;
- integration tests for persistence, retry, conflict, and permissions;
- manual worksheets for perceptual or environment-dependent checks.

Record an evidence result only after observing it. `code_trace` is weaker than execution; `not_run` is not failure, but it cannot satisfy a required passing gate.

## Audit completion

For every required state, check:

- implementation is `implemented`, not planned or partial;
- trigger and visible condition are distinguishable from neighboring states;
- recovery exists when the state is declared recoverable;
- preserved data survives the tested transition;
- required evidence passed;
- access behavior and narrow-screen recovery are implemented;
- any human verdict remains pending until supplied.

Keep the manifest incomplete when any required item fails. The semantic validator should also reject duplicate state IDs, unknown blocker IDs, a `complete` claim with blockers, a `complete` claim containing non-implemented required states, any non-passing required evidence, and any test binding without matching passed evidence at the same reference.
