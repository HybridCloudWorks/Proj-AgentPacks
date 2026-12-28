---
name: technical-blog-posts
description: Write technical blog posts such as tutorials, how-tos, explainers, comparisons and field notes that teach one clear idea to practitioners, using a chosen layout, a strong hook, runnable code, teaching boxes and a short summary, in the author's voice and the publication's format. Use when the author asks for a blog post, tutorial, how-to, walkthrough, explainer, comparison or lab write-up, or when a workboard item with format blog post is next.
---

# Technical Blog Posts

## Purpose and activation

Teach one idea well enough that a practitioner can use it the same day. A good technical post has one takeaway, a reason to care in the first lines, a path the reader can follow, and code or steps that work.

Activate for: "write the next blog post", "turn this into a tutorial", "explain X for architects", "write up this lab", a workboard row with format blog post.

## Scope and exclusions

In scope: choosing a layout, outlining, drafting, code and steps, teaching elements, summary, and the post's sources section.

Out of scope: opinion-led pieces (editorials-and-opinion), hands-on product verdicts (product-and-service-reviews), publishing (publication-profile-and-handoff, Level 2).

## Required inputs

- The workboard row: reader, takeaway, pillar.
- The voice profile and the publication profile.
- The claim ledger, or the sources to build one.
- The author's own experience or lab output when the post rests on it.

## Dependencies and tools

`layout-catalog.md` in this skill folder. visual-and-teaching-elements for code blocks, diagrams and callouts. source-verification-and-citation for claims. A local shell for testing snippets.

## Workflow

1. State the takeaway in one sentence and the reader in one line. If you cannot, the topic is not ready.
2. Pick the layout from the catalog that fits the takeaway; prefer one the author has not used in the last two posts, and follow the publication profile when it lists layouts of its own.
3. Outline: hook, why it matters, the mental model, the steps or the build, the traps, a try-it-yourself section where it fits, the summary. Every heading earns its place.
4. Hook: open with a concrete scene, a number, a mistake or a question from the reader's day, in the author's opening style. No throat-clearing.
5. Draft the body. Introduce each term once in plain words. Keep code minimal and complete: a reader can paste it and it runs once they set their own names. Use generic resource names.
6. Add teaching elements where they replace words, not decorate: one diagram for the model, a comparison table for choices, "Did you know" boxes for surprising facts that are sourced, callouts for traps. When the publication profile names a house picture style with small pictures, write a few sentences, spread over the post, in which one concrete thing happens, so each can be drawn; leave no gaps or notes for them in the text.
7. End with the summary format the publication profile asks for (for example a TL;DR) and, where it helps, the next step for the reader.
8. Add sources: links to the primary sources in the ledger.
9. Hand to editorial-quality-gate.

## Output

- The draft in `drafts_folder` from the publication profile, named by slug, with front matter.
- An updated ledger.

## Validation

- One takeaway, stated early.
- Every step and code block is in the ledger as tested or marked untested.
- Meets the publication profile's minimums and maximums (words, headings, modules).
- Reads in the author's voice on the voice check.

## Failure handling and escalation

- The takeaway needs more than one post: propose a series and draft part one.
- A step cannot be verified: keep it out, or present it as the author's observed result with the author's evidence.
- The topic is a preview feature: label it in the title or first section, and add a refresh date on the workboard.

## Permissions and guardrails

Level 1 for drafts. Installed alone, this skill writes only in the content workspace and never publishes. Never copy another author's post structure and wording; never include secrets or real identifiers in code.

## Workflow connection

Drafting skill for the producer's DRAFT step. Uses voice-and-author-profile, source-verification-and-citation and visual-and-teaching-elements; hands to editorial-quality-gate, then independent-content-review, then publication-profile-and-handoff.
