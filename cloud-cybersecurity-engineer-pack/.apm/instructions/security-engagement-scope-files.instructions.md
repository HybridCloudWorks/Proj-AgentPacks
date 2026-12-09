---
description: "Rules for editing engagement scope and rules-of-engagement files: authorization comes from a named human, never from an edit, and scope is never widened to fit a test."
applyTo: "**/rules-of-engagement*.json,**/rules-of-engagement*.md,**/engagement-scope*.md,**/ENGAGEMENT-SCOPE*"
---

# Engagement scope file instructions

When a change touches an engagement scope or rules-of-engagement file, apply security-engagement-scoping-and-authorization.

- Authority: these files record a decision made by a named person with authority over the targets. Editing the file does not create, extend or renew that authorization. Draft a change, mark it as proposed, keep `status` at `draft`, and leave the authorization reference (`authorizer.statement_of_authority` and `authorization_reference`) and the signature fields for the human. Only the human sets `status` to `signed`, after signing; a draft authorizes nothing.
- No silent widening: never add a target, remove an exclusion, extend the window, add a technique or relax a data-handling rule so that a planned or finished test fits. A test that fell outside the document is reported as outside scope.
- Completeness: rules of engagement name the authorizer, the exact targets and explicit exclusions, the time window and time zone, permitted and prohibited techniques, data-handling rules, emergency contacts, a stop condition, and confirmation that the hosting provider's testing policy permits the activity. Leave a missing item visibly empty; do not fill it with a guess.
- Consistency: keep the Markdown scope and its `rules-of-engagement.json` twin in step, and after any edit run the `scope_guard.py` script from the security-engagement-scoping-and-authorization skill to confirm the file is well formed. A draft validates with the authorization reference empty, and the script's `check` answers OUT OF SCOPE for every target until the status is `signed`. A passing check confirms the document, not the authority behind it.
- Identities: use real contact details only where the user supplied them for this engagement, and never place credentials, tokens or keys in these files.
- Once testing has started under a version of the rules, keep that version unchanged and record amendments as a new dated version approved by the same authority, as the `cloud-cybersecurity-engineer-contract` instruction requires for any wider scope.
