# Responsive and accessible states

Treat access and responsive behavior as part of each state transition, not as a final overlay.

## Accessibility behavior

- **Focus:** State where focus remains or moves after the trigger, error, retry, dismissal, conflict resolution, and success. Do not move focus merely because background status changed.
- **Announcements:** Announce meaningful asynchronous changes with appropriate urgency. Avoid repeating decorative or continuously changing progress.
- **Keyboard:** Keep every available action reachable in logical order. Do not trap recovery inside hover-only or pointer-only UI.
- **Reduced motion:** Preserve causal understanding without non-essential animation. Replace indefinite motion with stable text or progress where possible.
- **Non-color signaling:** Pair color with text, shape, icon, position, or another perceivable cue. Offline, stale, failed, and success states must not depend on color alone.
- **Contrast:** Follow the product's accessibility target for state text, controls, focus indicators, and meaningful icons. Record the local target rather than inventing one.

Use polite announcements for ordinary background progress and assertive treatment only when immediate interruption is necessary. Preserve the user's current task whenever a non-blocking update occurs.

## Responsive transformation

Describe what the state becomes, not only where a breakpoint occurs:

- what remains persistent;
- what compresses or reorders;
- where status and recovery move;
- how dense or tabular state detail becomes sequential;
- which secondary context moves into disclosure;
- what may never disappear.

Recovery actions, data-trust labels, destructive consequences, and preserved-input status must survive the narrow-screen form. Do not bury the only retry or conflict-resolution action in an undiscoverable overflow menu.

## Review worksheet

For each required state, verify:

| Concern | Question |
|---|---|
| Focus | Can the user locate the next available action after the transition? |
| Announcement | Is the change conveyed once, with appropriate urgency? |
| Keyboard | Can the state be understood and recovered without a pointer? |
| Reduced motion | Does the state remain understandable with motion reduced? |
| Non-color signal | Are meaning and action available without color perception? |
| Narrow screen | Are truth, preserved data, and recovery still visible? |

Record machine-observable results as evidence. Leave perceptual adequacy questions pending for a human when the criterion cannot be established mechanically.
