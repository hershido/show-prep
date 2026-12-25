# Prepare a show

## Inputs

Take a rider, a marked-up patch list, an existing session, or a combination. For Stager, if connected and authorized, list the stages and read the selected stage by ID. Clarify duplicate dates or venues. Use the actual I/O lists, technical notes and plot together. If the connector is unavailable accept a PDF, image, spreadsheet or exported JSON. Do not modify a stage as part of prep. Check scanned pages visually, including rows split across page breaks.

Store a human-readable show plan alongside the native plan. Capture source document, revision, line or page, signal identity, desk and role, rack/port, channel, alternate, stereo pair, group, monitor owner, output and confidence for each decision. Keep rider facts, engineer instructions and suggestions distinct. Never treat a free socket as approval to use it.

Ask a general routing question when necessary. “Is this one strip per input, or are there any splits, stereo pairs or alternate sources?” Ask for purpose only where it affects the routes. Compare any saved setup before asking. List conflicting names and unassigned feeds together. Match mic identities across aliases only when supported by context.

## Transfer between desks

Use [console research and transfer](transfer.md) for all brands, including changing models within a family. Determine the source, target and role before selecting a converter. Keep the requested brand and map logical signals before venue ports.

## Artist library

Use the engineer's chosen library or a user-controlled project folder such as `Show Prep/Artists/<artist>/`. Keep it outside this skill. Save files only when requested. Use a fresh version or create a backup before updating. Keep venue overrides under individual shows. Never put personal show files in a shared skill bundle or send them to a service without authorization.

Example profile data for a fictional artist:

```json
{
  "schema": 1,
  "artist": "Example",
  "sources": [
    {"id":"lead","aliases":["Lead vocal","Radio A"],"strips":[
      {"name":"Lead","purpose":"FOH"},
      {"name":"Lead MON","purpose":"monitors only"}],
     "alternate":"wiredSpare"}
  ],
  "preferences": {"monitorTap":"pre","fx":"off","externalInserts":"bypassed"},
  "confirmedByEngineer": true
}
```

Keep IDs stable. Resolve a source ID to its current venue socket independently of the fader order. An engineer may choose one-to-one routing instead. Translate confirmed profile values to the current desk plan explicitly. Profiles do not execute or apply automatically. Flag missing sources and conflicting instructions. Separate playback stem assignments, internal splits, macro behavior and FX preferences from venue-specific PA addresses and local talkback sockets.

## Interview before review

- Identify which machine will run the editor. A Windows laptop and a Linux remote runner can have different capabilities. Check the actual execution host.
- Ask about the stage box before socket mapping. “Which rack, connection and sample rate should I use? Who controls gain, and where should LR land?” Verify rack capacity, card layout, link offsets and clock source when these affect the patch. Record intentionally unpatched routes.
- Once channel roles are clear, show group names, widths, memberships and destinations. Ask whether to use that plan or the engineer’s grouping. Explain nested groups, monitor-only paths and remaining bus capacity when relevant.
- Ask what should be within reach on the first bank. Offer a concrete layout with master, spillover and utility positions. Alongside that question, present editor readiness. If installation is needed for the requested check, ask for that decision here and continue the preview in parallel. Do not treat layout approval as installation permission.
- Keep a decision list in the show plan. Resolve missing answers as they arise. Present any deliberately deferred routes and verification limitations at review. Avoid moving the rack, groups or setup interview to delivery.

## Review

Present a compact visual plan before committing ambiguous choices. Include stereo widths and required bus count, the monitor/FOH division of labor, unused and duplicate inputs, intended direct outs versus auxes, unassigned sources and rack limitations. Do not assign all IEM packs their own mix unless warranted. Blank desk defaults can include master output connections and main bus assignments. Inspect those before using the plan. No default gain, phantom, monitor level or PA connection is universally safe.

After discovery, document any remaining unsupported native edits with a checklist. If a separate conversion is performed, inspect its new target file and reconcile the routing and banks against the original before proposing changes. Never rename an extension to convert formats.
