# technical-content-producer 1.1.0: artifact catalog

Every file in this pack, with its purpose and location. Contents are in the files themselves.

| ARTIFACT NAME | PURPOSE | LOCATION |
|---|---|---|
| technical-content-producer.agent.md | Canonical agent: Technical content producer that writes blog posts, editorials, product and service reviews, newsletters and podcast episode transcripts in the author's own voice, plans them on a content workboard, verifies every technical claim against a primary source and prepares each piece for the author's publication. | .apm/agents/technical-content-producer.agent.md |
| technical-content-reviewer.agent.md | Canonical agent: Independent read-only reviewer that checks a technical content draft's claims against primary sources, its voice against the author's profile, its format against the publication profile, and its safety and disclosure, then returns located findings and a sign-off verdict without editing anything. | .apm/agents/technical-content-reviewer.agent.md |
| content-workspace-files.instructions.md | Canonical instruction: Handling rules for the Technical Content Producer pack's working files in .content-studio/: keep the voice profile in the author's own words, keep the workboard current, keep ledgers and reviews tied to one piece, and keep secrets and other people's data out. | .apm/instructions/content-workspace-files.instructions.md |
| technical-content-producer-contract.instructions.md | Canonical instruction: Approval levels, content workspace layout, reviewer handoff rules and the completion report format for content work done with the Technical Content Producer pack. Always on; the pack's agents, skills and prompts rely on it. | .apm/instructions/technical-content-producer-contract.instructions.md |
| assemble-newsletter.prompt.md | Canonical prompt: Assemble a newsletter issue with a lead story, curated links in the author's words and a teaching tip | .apm/prompts/assemble-newsletter.prompt.md |
| capture-voice-profile.prompt.md | Canonical prompt: Build or refresh the author's voice profile from writing samples and the author's own words | .apm/prompts/capture-voice-profile.prompt.md |
| clean-podcast-transcript.prompt.md | Canonical prompt: Clean a recorded episode's raw transcript into an accurate, readable transcript with chapters and show notes | .apm/prompts/clean-podcast-transcript.prompt.md |
| draft-blog-post.prompt.md | Canonical prompt: Draft a technical blog post in the author's voice with verified claims, code and teaching elements | .apm/prompts/draft-blog-post.prompt.md |
| plan-content-calendar.prompt.md | Canonical prompt: Choose what to write next and build or refresh the content calendar and workboard | .apm/prompts/plan-content-calendar.prompt.md |
| prepare-for-publication.prompt.md | Canonical prompt: Package a reviewed piece for the author's publication and prepare the handoff for publishing | .apm/prompts/prepare-for-publication.prompt.md |
| repurpose-content.prompt.md | Canonical prompt: Turn a reviewed piece into a newsletter item, podcast transcript, social posts, talk outline or handout | .apm/prompts/repurpose-content.prompt.md |
| review-draft.prompt.md | Canonical prompt: Get an independent third-party review and sign-off verdict on a draft before it is published | .apm/prompts/review-draft.prompt.md |
| verify-claims.prompt.md | Canonical prompt: Build or refresh the claim ledger for a draft and check each claim against a primary source | .apm/prompts/verify-claims.prompt.md |
| write-editorial.prompt.md | Canonical prompt: Write an editorial or opinion piece that states the author's position fairly and backs it with verified facts | .apm/prompts/write-editorial.prompt.md |
| write-podcast-episode.prompt.md | Canonical prompt: Write a podcast episode as a speaker-labelled transcript script with show notes | .apm/prompts/write-podcast-episode.prompt.md |
| write-product-review.prompt.md | Canonical prompt: Write an honest hands-on review of a product, service, tool, book or course from the author's own evidence | .apm/prompts/write-product-review.prompt.md |
| SKILL.md | Canonical skill: Turn one finished, reviewed piece into other formats for the same author, such as a newsletter item, a podcast episode transcript, short social posts, a talk outline or a lab handout, keeping every claim from the source piece's ledger and adapting length, structure and voice to each format without adding unverified material. Use when the author wants to reuse a post in a newsletter, turn it into an episode, write social posts or a talk from it, or get more out of published work. | .apm/skills/content-repurposing/SKILL.md |
| SKILL.md | Canonical skill: Plan an author's technical content as pillars, a calendar and a workboard that tracks every piece from idea to published, with topic scoring, de-duplication against what is already published, cadence that fits the author's time and evidence-based stage changes. Use when choosing what to write next, building or refreshing a content calendar or editorial plan, checking whether a topic was already covered, or reporting where each piece stands. | .apm/skills/content-strategy-and-workboard/SKILL.md |
| workboard-template.md | Canonical skill | .apm/skills/content-strategy-and-workboard/workboard-template.md |
| SKILL.md | Canonical skill: Run the self-edit and readiness gate on a content draft before review, covering structure and takeaway, the voice check against the author's profile, a scan for phrases and patterns that make writing read as machine-generated, the publication's banned phrases, punctuation rules and limits, readability, link and code checks, and a read-aloud pass. Use when a draft is finished and before it goes to review, when a draft sounds generic or like AI, or when a piece must meet a site's quality score or format rules. | .apm/skills/editorial-quality-gate/SKILL.md |
| ai-tell-catalog.md | Canonical skill | .apm/skills/editorial-quality-gate/ai-tell-catalog.md |
| SKILL.md | Canonical skill: Write editorials, opinion pieces and analysis for a technical audience that take a clear position, back it with verified facts and the author's experience, give the strongest opposing view a fair hearing, separate fact from opinion and disclose interests. Use when the author wants to argue a position, react to an industry announcement or trend, write a perspective or column, or explain why a common practice should change. | .apm/skills/editorials-and-opinion/SKILL.md |
| SKILL.md | Canonical skill: Review a technical content draft as an independent third party, checking each claim against its primary source, code and commands for correctness and safety, voice against the author's profile, format against the publication profile, and integrity, disclosure, privacy and copyright, then return located findings with severities and one sign-off verdict. Use when a draft needs a third-party check or sign-off before publishing, when the author asks for a fact-check or technical review, or when a piece returns from corrections for a second look. | .apm/skills/independent-content-review/SKILL.md |
| review-rubric.md | Canonical skill | .apm/skills/independent-content-review/review-rubric.md |
| SKILL.md | Canonical skill: Assemble newsletter issues for a technical audience with a lead story, curated links each summarised in the author's own words, the author's new pieces, a teaching tip and a clear close, with a subject line and preview text, plain-text-safe formatting and verified links. Use when the author wants a newsletter issue, a weekly or monthly roundup, a digest of their recent posts, or an email to subscribers drafted. | .apm/skills/newsletter-issues/SKILL.md |
| SKILL.md | Canonical skill: Produce podcast episodes as text only, either by writing an episode as a speaker-labelled transcript script for the author and clearly generic co-hosts, or by cleaning a recorded episode's raw transcript into an accurate, readable transcript with speaker labels, timestamps and show notes, without ever inventing what a real person said. Use when the author asks for a podcast episode, episode script, transcript, transcript cleanup, show notes or chapter markers. | .apm/skills/podcast-transcripts/SKILL.md |
| SKILL.md | Canonical skill: Write honest hands-on reviews of technical products, cloud services, tools, books and courses from evidence the author actually gathered, with a stated method, criteria and scoring, pros and cons, who it suits, current pricing and version from official pages, and full disclosure of any sponsorship, gift, affiliate or employment tie. Use when the author wants to review, rate, compare or recommend a product, service, tool, book, course or certification. | .apm/skills/product-and-service-reviews/SKILL.md |
| SKILL.md | Canonical skill: Record how the author's publication formats, limits and gates content in a publication profile, built from the site's own writing guide, templates and code, then package a reviewed piece for it with correct front matter, module grammar, cover brief and readiness checks, and prepare the handoff to the CMS, site admin or repository for the author to publish. Use when content must match a specific site or newsletter format, when a publication profile is missing or out of date, or when a reviewed piece is ready to hand off for publishing or scheduling. | .apm/skills/publication-profile-and-handoff/SKILL.md |
| publication-profile-template.md | Canonical skill | .apm/skills/publication-profile-and-handoff/publication-profile-template.md |
| SKILL.md | Canonical skill: Build a claim ledger for a technical piece, verify each claim against a primary source such as official documentation, a specification, source code, release notes or the author's own test output, check versions, preview status and dates, run code snippets where it is safe, and cite sources so readers can check them. Use when a draft makes technical or factual claims, contains code or commands, cites numbers, describes a preview or new feature, or must pass an independent review. | .apm/skills/source-verification-and-citation/SKILL.md |
| claim-ledger-template.md | Canonical skill | .apm/skills/source-verification-and-citation/claim-ledger-template.md |
| SKILL.md | Canonical skill: Write technical blog posts such as tutorials, how-tos, explainers, comparisons and field notes that teach one clear idea to practitioners, using a chosen layout, a strong hook, runnable code, teaching boxes and a short summary, in the author's voice and the publication's format. Use when the author asks for a blog post, tutorial, how-to, walkthrough, explainer, comparison or lab write-up, or when a workboard item with format blog post is next. | .apm/skills/technical-blog-posts/SKILL.md |
| layout-catalog.md | Canonical skill | .apm/skills/technical-blog-posts/layout-catalog.md |
| SKILL.md | Canonical skill: Add the elements that make technical content teach, such as complete code blocks, Mermaid diagrams, comparison tables, number boards, callouts, "Did you know" boxes, step lists, images with alt text and cover image briefs, each chosen because it replaces words and each mapped to the publication's own module format. Use when a draft needs code, a diagram, a table, a callout, a fact box, an image, alt text or a cover image brief, or when a piece reads as a wall of text. | .apm/skills/visual-and-teaching-elements/SKILL.md |
| SKILL.md | Canonical skill: Capture how an author writes and who the author is to the reader, from the author's own samples and words, into a voice profile that drafts and reviews can be checked against; then apply it so content reads like the author and not like a language model. Use when starting content work for an author, when a draft sounds generic or machine-written, when the author corrects tone, or when a reviewer must judge whether a piece matches the author's voice. | .apm/skills/voice-and-author-profile/SKILL.md |
| voice-profile-template.md | Canonical skill | .apm/skills/voice-and-author-profile/voice-profile-template.md |
| DESCRIPTION.md | What the pack is for and who uses it. | DESCRIPTION.md |
| LICENSE | License terms. | LICENSE |
| PORTABLE_AGENT_SKILL_PACK_AUTHORING_PROMPT.md | The master prompt this pack was built to. | PORTABLE_AGENT_SKILL_PACK_AUTHORING_PROMPT.md |
| README.md | How to install and use the pack. | README.md |
| VALIDATION_REPORT.md | Executed checks and what remains unverified. | VALIDATION_REPORT.md |
| apm.yml | APM manifest: name, version, targets. | apm.yml |
| capability-map.yml | Vendor compatibility metadata | compatibility/capability-map.yml |
| compatibility-matrix.yml | Vendor compatibility metadata | compatibility/compatibility-matrix.yml |
| optional-skills.yml | Vendor compatibility metadata | compatibility/optional-skills.yml |
| tool-permissions.yml | Vendor compatibility metadata | compatibility/tool-permissions.yml |
| vendor-sources.yml | Vendor compatibility metadata | compatibility/vendor-sources.yml |
| AGENT_INVENTORY.md | Pack contract or inventory | docs/AGENT_INVENTORY.md |
| APPROVAL_MATRIX.md | Pack contract or inventory | docs/APPROVAL_MATRIX.md |
| DESIGN_DECISIONS.md | Pack contract or inventory | docs/DESIGN_DECISIONS.md |
| EVALUATION_PLAN.md | Pack contract or inventory | docs/EVALUATION_PLAN.md |
| HANDOFF_CONTRACT.md | Pack contract or inventory | docs/HANDOFF_CONTRACT.md |
| MAINTENANCE.md | Pack contract or inventory | docs/MAINTENANCE.md |
| PROMPT_INVENTORY.md | Pack contract or inventory | docs/PROMPT_INVENTORY.md |
| SECURITY_AND_DATA_HANDLING.md | Pack contract or inventory | docs/SECURITY_AND_DATA_HANDLING.md |
| SKILL_INVENTORY.md | Pack contract or inventory | docs/SKILL_INVENTORY.md |
| SOURCE_TRACEABILITY.md | Pack contract or inventory | docs/SOURCE_TRACEABILITY.md |
| TOOL_PERMISSION_MATRIX.md | Pack contract or inventory | docs/TOOL_PERMISSION_MATRIX.md |
| blog-post-workflow.md | Worked example | examples/blog-post-workflow.md |
| editorial-workflow.md | Worked example | examples/editorial-workflow.md |
| newsletter-workflow.md | Worked example | examples/newsletter-workflow.md |
| podcast-transcript-workflow.md | Worked example | examples/podcast-transcript-workflow.md |
| product-review-workflow.md | Worked example | examples/product-review-workflow.md |
| publication-blocked-workflow.md | Worked example | examples/publication-blocked-workflow.md |
| voice-profile-capture-workflow.md | Worked example | examples/voice-profile-capture-workflow.md |
| README.md | Hook helper script | hooks/README.md |
| post-content-draft.ps1 | Hook helper script | hooks/post-content-draft.ps1 |
| post-content-draft.sh | Hook helper script | hooks/post-content-draft.sh |
| pre-content-session.ps1 | Hook helper script | hooks/pre-content-session.ps1 |
| pre-content-session.sh | Hook helper script | hooks/pre-content-session.sh |
| README.md | Reusable template | templates/README.md |
| blog-post.md | Reusable template | templates/blog-post.md |
| completion-report.md | Reusable template | templates/completion-report.md |
| editorial.md | Reusable template | templates/editorial.md |
| handoff.md | Reusable template | templates/handoff.md |
| newsletter-issue.md | Reusable template | templates/newsletter-issue.md |
| podcast-episode-transcript.md | Reusable template | templates/podcast-episode-transcript.md |
| product-review.md | Reusable template | templates/product-review.md |
| review-report.md | Reusable template | templates/review-report.md |
| capability-coverage.yml | Local test or recorded evidence | tests/capability-coverage.yml |
| invalid-completion.json | Local test or recorded evidence | tests/fixtures/invalid-completion.json |
| valid-completion.json | Local test or recorded evidence | tests/fixtures/valid-completion.json |
| good-post.md | Local test or recorded evidence | tests/fixtures/workspace/.content-studio/ledgers/good-post.md |
| publication-profile.md | Local test or recorded evidence | tests/fixtures/workspace/.content-studio/publication-profile.md |
| bad-post.md | Local test or recorded evidence | tests/fixtures/workspace/drafts/bad-post.md |
| good-post.md | Local test or recorded evidence | tests/fixtures/workspace/drafts/good-post.md |
| report-contract.yml | Local test or recorded evidence | tests/report-contract.yml |
| skill-coverage.yml | Local test or recorded evidence | tests/skill-coverage.yml |
| test_behavior.py | Local test or recorded evidence | tests/test_behavior.py |
| trigger-cases.yml | Local test or recorded evidence | tests/trigger-cases.yml |
| completion_contract.py | Pack-specific helper code | tooling/completion_contract.py |
| content_lint.py | Pack-specific helper code | tooling/content_lint.py |

## Build outputs (dist/, not committed)

- copilot-technical-content-producer.zip: 37 files generated by `apm install --target copilot`
- claude-technical-content-producer.zip: 37 files generated by `apm install --target claude`
- codex-technical-content-producer.zip: 23 files generated by `apm install --target codex`
- kiro-technical-content-producer.zip: 37 files generated by `apm install --target kiro`
- gemini-technical-content-producer.zip: 33 files generated by `apm install --target gemini`
- agent-skills-technical-content-producer.zip: 21 files generated by `apm install --target agent-skills`
- technical-content-producer-canonical.zip, technical-content-producer-prompt.zip, technical-content-producer-validation.zip, technical-content-producer-skills.zip, technical-content-producer-full-pack.zip, SHA256SUMS.txt
