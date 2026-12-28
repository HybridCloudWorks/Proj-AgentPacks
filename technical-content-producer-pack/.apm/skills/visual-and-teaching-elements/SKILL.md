---
name: visual-and-teaching-elements
description: Add the elements that make technical content teach, such as complete code blocks, Mermaid diagrams, comparison tables, number boards, callouts, "Did you know" boxes, step lists, images with alt text and cover image briefs, each chosen because it replaces words and each mapped to the publication's own module format. Use when a draft needs code, a diagram, a table, a callout, a fact box, an image, alt text or a cover image brief, or when a piece reads as a wall of text.
---

# Visual and Teaching Elements

## Purpose and activation

Turn explanation into something a reader can see, copy and remember. Each element must do work: show a model, compare options, warn about a trap or surface a fact worth repeating.

Activate for: "add a diagram", "add code", "make it more visual", "Did you know box", "cover image", "alt text", or a draft with long unbroken explanation.

## Scope and exclusions

In scope: code blocks, diagrams as text (Mermaid or the publication's format), tables, number boards, callouts, fact boxes, step lists, image placement, alt text and cover image briefs.

Out of scope: generating or buying images (a cover brief goes to the author or their image tool; paying for stock is Level 2); reproducing another site's diagrams or illustrations; logos or brand art the author has no right to use.

## Required inputs

- The draft and its takeaway.
- The publication profile's module or shortcode grammar and limits.
- The ledger, so every fact box and number is sourced.

## Dependencies and tools

A local shell to syntax-check code and render or lint diagrams when tools exist. source-verification-and-citation for facts placed in boxes.

## Workflow

1. Read the draft and mark where a reader would lose the thread or need to try something.
2. Choose the element by job: a diagram for structure or flow, a table for comparison, a number board for limits and timings, a callout for a trap or a rule, a fact box for a surprising sourced fact, a step list for a procedure, code for anything the reader will run.
3. Code: complete, minimal, with the language named, generic names, no secrets, comments only where a line is not obvious. Show expected output where it helps.
4. Diagrams: one idea each, labels in the reader's words, no more nodes than needed; check the syntax renders.
5. Fact boxes: one fact, the source in the ledger, written so it surprises or saves time.
6. Map each element to the publication profile's module format exactly (type names, attributes, nesting) and respect its count limits.
7. Images: alt text that says what the image shows and why it matters; a cover brief with subject, style, text on the image (if any) and size from the publication profile.
8. House picture style: when the publication profile names one, follow it in place of a style of your own. Name the style the profile gives for this kind of piece, the one subject that carries the cover, the real result to show on it (a number, code or status that is in the draft and the ledger), and the sentences that could each become a small picture. Give this in the form the profile's picture tool or skill takes. Never describe a new look, and never ask another image tool for one.

## Output

- The draft with elements in place, in the publication's format.
- A picture brief: the cover, and any small pictures with the sentence each belongs to.
- Ledger entries for facts in boxes and numbers on boards.

## Validation

- Every element replaces words or enables action; none is decorative.
- Code passes a syntax check, and runnable snippets are tested or marked untested.
- Diagram syntax renders or passes a linter where available.
- Module count and grammar match the publication profile.
- Every image has alt text.
- The picture brief uses the profile's house style, and every number, code or status in it is in the draft.

## Failure handling and escalation

- The publication cannot render an element type: fall back to a table or a numbered list and note it.
- A diagram becomes too dense: split it or replace it with a step list.
- A fact for a box has no source: drop the box.
- The profile's picture tool or skill is not available: hand over the finished brief and say that no picture was made. Do not imitate the style.

## Permissions and guardrails

Level 1. Installed alone, this skill edits drafts only. Never embed images or code copied from other sites without a licence that allows it, and never include real identifiers in screenshots or code.

## Workflow connection

Used by every drafting skill. editorial-quality-gate checks element limits; independent-content-review checks code and facts.
