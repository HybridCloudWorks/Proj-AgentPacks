---
name: publication-profile-and-handoff
description: Record how the author's publication formats, limits and gates content in a publication profile, built from the site's own writing guide, templates and code, then package a reviewed piece for it with correct front matter, module grammar, cover brief and readiness checks, and prepare the handoff to the CMS, site admin or repository for the author to publish. Use when content must match a specific site or newsletter format, when a publication profile is missing or out of date, or when a reviewed piece is ready to hand off for publishing or scheduling.
---

# Publication Profile and Handoff

## Purpose and activation

Make a finished piece land on the author's publication without rework, and stop at the line where publishing becomes the author's decision.

Activate for: a missing `.content-studio/publication-profile.md`; "match my site's format"; "what does my CMS need"; "get this ready to publish"; a piece that reached ready on the workboard.

## Scope and exclusions

In scope: reading the site's writing guide, templates, schemas and validation code; writing the profile; front matter; module or shortcode grammar; readiness gates; packaging; the handoff note; workboard updates after the author acts.

Out of scope: publishing, scheduling, uploading or committing to a shared repository yourself (Level 2); changing the site's code or settings; storing CMS credentials.

## Required inputs

- The site's own sources: writing guide, content templates, front matter schema, any validation or quality-score code, example published pieces. Read access only.
- The author's statements about the workflow (where drafts go, who approves, how publishing happens).
- For a handoff: the reviewed draft, the ledger, the review with SIGN_OFF or SIGN_OFF_WITH_FIXES, and the cover brief.

## Dependencies and tools

`publication-profile-template.md` in this skill folder. File reading for the site's repository or exported guide. A local shell to run the site's own validation script when the author has it locally and it needs no credentials.

## Workflow

### Build or refresh the profile

1. Read the site's guide, templates and validation code. Record each rule with its source file and line or section.
2. Capture: drafts folder, file naming, front matter fields and allowed values, structure rules, layouts, module or shortcode grammar and counts, minimum and maximum words and headings, banned phrases, punctuation and casing rules, required closing section, image and cover rules, the house picture style with who or what draws it, readiness or quality gates and their thresholds, and the publish path (who does what, where).
3. Note what the site checks automatically and what only a person checks.
4. Write the profile from the template and date it. Re-read the sources when the site changes.

### Package and hand off a piece

1. Confirm the review verdict and that every blocking finding is fixed.
2. Apply front matter exactly as the profile defines it; check allowed values.
3. Check structure, modules and limits against the profile; run the site's validator if available, otherwise the pack's lint.
4. Attach the picture brief and alt text, in the form the profile's picture tool takes when it names one.
5. Write the handoff note: the file, where it goes, the steps the author takes in the CMS or repository, the gates the site will apply, and anything the reviewer could not verify.
6. Stop. Publishing, scheduling, uploading and committing are Level 2: ask once, with the piece, the destination and the review verdict, and act only on the author's explicit yes for that exact piece and destination when a tool for it exists and is authorised.
7. After the author acts, update the workboard: scheduled with the date, or published with the live URL.

## Output

- `.content-studio/publication-profile.md`.
- A packaged piece in the drafts folder and a handoff note.
- Workboard updates.

## Validation

- Every profile rule names its source.
- Front matter values are allowed by the profile.
- Limits and gates met, with the validator result or the reason it was not run.
- Nothing was published, scheduled or uploaded without the author's recorded yes.

## Failure handling and escalation

- The site has no written guide: build the profile from three published pieces and mark every rule inferred.
- The site's validator needs credentials or network access to a shared system: do not run it; report it as not run.
- A gate fails (for example a quality score below the threshold): fix and rerun, or report CHANGES_REQUIRED with the failing check.

## Permissions and guardrails

Level 0 to read the site's sources, Level 1 to write the profile and package the piece, Level 2 to publish, schedule, upload or commit. Installed alone, this skill never publishes. Never store or ask for passwords, API keys or tokens in the profile or the handoff note.

## Workflow connection

Supplies the format every drafting skill follows and the limits editorial-quality-gate checks. Runs in the producer's HAND OFF step after independent-content-review. Moves the workboard to scheduled and published only on evidence.
