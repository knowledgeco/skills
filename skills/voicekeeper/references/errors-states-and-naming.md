# Errors, states, and naming

## Error information floor

Where space and consequence allow, answer four questions:

1. What happened?
2. What remains safe or preserved?
3. What can the user do now?
4. What will the system do next?

This is an information floor, not a mandatory sentence template. A compact field validation message may need only the condition and correction. A destructive or asynchronous failure usually needs all four.

```text
Upload paused. Your Field Record is saved on this device.
Keep working offline or retry when a connection returns. Sync will resume automatically.
```

Avoid blame, false reassurance, implementation codes without interpretation, and apologies that displace recovery information.

## State language matrix

For every relevant workflow, bind copy to the state manifest:

| State | Copy must distinguish | Typical action |
|---|---|---|
| empty | no data from failed data | create, import, or explain eligibility |
| loading | waiting from blocked | cancel or continue elsewhere when supported |
| partial | available from unavailable portions | inspect available, retry missing |
| stale | last known from current | refresh or work with timestamped data |
| offline | local capability from network loss | continue locally, retry, view queue |
| permission denied | identity/role boundary from system failure | request access or switch account |
| validation failure | correction from destructive failure | preserve input and focus first issue |
| recoverable error | preserved work and recovery | retry, undo, resume, or export |
| terminal error | finality and support evidence | safe exit, diagnostic reference |
| success | completed action and resulting state | next meaningful action, if any |

Do not announce success before the system has evidence. Do not call partial data empty or stale data current.

## Canonical naming

Each owned term needs:

- one preferred machine key and display form;
- a concise definition;
- contexts where it applies;
- prohibited or legacy alternatives;
- capitalization and pluralization;
- migration notes where old names persist;
- exact/protected status and source when operator-authored.

Prefer predictable action labels over clever variants. If a button creates a Field Record, use the owned term rather than rotating among “capture,” “session,” and “entry.”

## Exact language

Treat exactness as a contract:

- compare with the declared matching rule (`exact`, `case-sensitive`, or a narrower protected span);
- retain deliberate punctuation and capitalization;
- do not transliterate or anglicize protected cultural or spiritual terms without operator direction;
- distinguish a transcription error from a style preference before changing it;
- surface collisions with platform accessibility or localization requirements rather than resolving them silently.

## Naming handoff

When a consequential concept has multiple viable names, present distinct options with:

- meaning and user expectation;
- conflicts with existing terms;
- public API or stored-data consequences;
- localization and accessibility concerns;
- migration cost;
- a model recommendation with its tradeoff;
- blank operator choice and reason.

Naming work is complete only when the selected term reaches the inventory and all affected surfaces—or when the unresolved fork is honestly recorded as pending.
