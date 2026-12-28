---
name: content-strategy-and-workboard
description: Plan an author's technical content as pillars, a calendar and a workboard that tracks every piece from idea to published, with topic scoring, de-duplication against what is already published, cadence that fits the author's time and evidence-based stage changes. Use when choosing what to write next, building or refreshing a content calendar or editorial plan, checking whether a topic was already covered, or reporting where each piece stands.
---

# Content Strategy and Workboard

## Purpose and activation

Decide what to write next and keep every piece visible until it ships or is dropped. The workboard is the single place an author and an agent look to see what is planned, in progress, waiting on review or ready to publish.

Activate for: "what should I write next", "plan my content for the quarter", "content calendar", "pick this week's post", "have I covered this already", "where is my draft", a missing `.content-studio/workboard.md`.

## Scope and exclusions

In scope: pillars, topic discovery, scoring, de-duplication, calendar and cadence, the workboard and its stages, series planning, and reporting status.

Out of scope: scheduling in a CMS or sending anything (Level 2, handled by publication-profile-and-handoff with approval); paid promotion; audience analytics the author has not shared.

## Required inputs

- The voice profile's positioning, audience and pillars.
- The list of published pieces (titles, dates, URLs or files) to de-duplicate against.
- Topic sources the author supplied: idea notes, questions from students or clients, release notes they track, talks they gave.
- The author's available time per week and the cadence they want.

## Dependencies and tools

File reading and writing in the content workspace; the template `workboard-template.md` in this skill folder; public web pages for release notes and announcements when the plan needs current events.

## Workflow

1. Confirm pillars from the voice profile; keep three to five.
2. Gather candidate topics. For each, write one sentence: the reader, the problem, the takeaway.
3. Check each candidate against published pieces by topic, not by title. A repeat is allowed only as a clearly new angle (an update, a contrast, a deeper part two) and says so.
4. Score each candidate from 1 to 5 on: fit with a pillar, reader pain, the author's first-hand experience, source availability (can every claim be verified now), timeliness, and teaching value. Drop anything scoring 1 on source availability or first-hand experience.
5. Choose the format per topic (blog post, editorial, review, newsletter item, podcast episode) by what the takeaway needs.
6. Build the calendar at a cadence the author's time supports; leave one open slot per month for news.
7. Write or update the workboard: slug, title, format, pillar, stage, target date, next step, links to draft, ledger and review. When the publication profile names a house picture style, note in the next step which style the piece takes and the one subject for its cover.
8. Move a piece only on evidence: planned when the angle and takeaway are written; drafting when a ledger exists; in review when a review is requested; ready on SIGN_OFF or SIGN_OFF_WITH_FIXES with fixes applied; scheduled on the author's yes; published on a live URL; dropped with a reason.
9. Report status as a short list: what is ready for the author, what is in review, what is blocked and on whom.

## Output

- `.content-studio/workboard.md` from the template.
- A ranked shortlist of topics with scores and one-line rationale.
- A calendar for the period requested.
- A status summary.

## Validation

- Every planned piece names its pillar, reader and takeaway.
- No planned topic duplicates a published one without a stated new angle.
- Every stage matches its evidence.
- The cadence fits the time the author gave.

## Failure handling and escalation

- No list of published pieces: say de-duplication is unverified and ask for the list or the site's sitemap.
- Too many candidates: present the top five with scores and ask the author to choose.
- A topic depends on unreleased or preview features: label it, and plan a refresh date.
- The author's time is unknown: propose one piece every two weeks and mark it as an assumption.

## Permissions and guardrails

Level 0 to plan, Level 1 to write the workboard and calendar. Installed alone, this skill never schedules, publishes or messages anyone. Do not record client names or unpublished employer plans on the workboard.

## Workflow connection

Feeds the producer's PLAN step. Format skills pick their piece from the workboard. source-verification-and-citation creates the ledger that moves a piece to drafting. independent-content-review produces the verdict that moves it to ready. publication-profile-and-handoff moves it to scheduled and published once the author approves.
