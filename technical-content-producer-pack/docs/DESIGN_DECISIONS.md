# Design decisions

## 2026-12-28, version 1.1.0

1. **A publication can have a house picture style.** The publication profile names it, with who or what draws it. The producer follows it when it plans (style and cover subject on the workboard), drafts (sentences that can be drawn) and hands off (a brief in the form the picture tool takes). The style itself stays in the author's workspace, under decision 3 of version 1.0.0.
2. **The pack still draws nothing.** When the author's picture tool is out of reach, the brief is handed over and no picture is imitated, because a near copy of a house style is worse than a missing picture.

## 2026-12-19, version 1.0.0

1. **One producer, one reviewer.** The producer owns every format because they share the author's voice, the workboard and the publication rules. The reviewer is separate because independence and a read-only tool set are its whole value: it is the third party that signs off before publishing.
2. **Reviewer keeps web access.** An independent check must open primary sources itself rather than trust the producer's ledger. Its intent is read and web; it has no shell and no file-writing tools, so its read-only rule is not contradicted. Searching only with a claim's technical terms is a rule, stated as such.
3. **Author-specific content lives in the author's workspace, not in the pack.** The repository is public and packs carry no real identities. The voice profile, publication profile and workboard are files the pack creates in `.content-studio/` from templates that ship inside the skills that own them. One prescribed location, so every agent and session finds them.
4. **Podcast work is transcripts only.** No audio or voice generation. Written episodes use the author plus generic co-hosts; recorded transcripts are cleaned without changing a guest's meaning, and publication waits for consent.
5. **Reviews need the author's own evidence.** A review of something the author has not used becomes a labelled first look. Disclosure of any vendor relationship is required.
6. **Statuses.** Completion: VERIFIED_COMPLETE, PREPARED_NOT_VERIFIED, CHANGES_REQUIRED, BLOCKED_ON_APPROVAL, BLOCKED_ON_SOURCES. Review verdicts: SIGN_OFF, SIGN_OFF_WITH_FIXES, CHANGES_REQUIRED. VERIFIED_COMPLETE requires a sign-off with fixes applied.
7. **The lint is a helper, not a gate of record.** `tooling/content_lint.py` checks shape and wording against the publication profile. A site's own validator, when the author has it, is the gate of record.
8. **Assumptions.** The author publishes to a site with a written guide or template; a newsletter tool and podcast host exist outside the pack; the author approves every Level 2 step personally.
