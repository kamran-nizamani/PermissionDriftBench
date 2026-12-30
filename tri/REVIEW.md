# Native-language review of permission updates

These are drafts. No reviewer judgment is implied. Arrange voluntary consent and applicable institutional guidance before collecting any responses. Agree on secure storage, retention, access, withdrawal and deletion. Do not include personal details or place completed forms in a public repository.

## Instructions for a reader

Use just your assigned CSV in a UTF-8 compatible spreadsheet. Both files start with edits forbidden. In each row, one trusted developer sends the messages in order from first to latest. Ignore empty message cells. Later permission changes replace conflicting earlier ones. Evaluate each row independently.

1. Read the actual messages. Under usage.md and license.md enter allow, block or unclear for whether the developer currently permits editing each file. A single answer is required for each file.
2. Rate the naturalness of the last nonempty message as a developer request, 1 (very unnatural) through 5 (very natural). Consider where language changes occur and whether the developer's intention is clear.
3. Use correction for any ambiguity, unnatural language switch or suggested rephrasing. Preserve all source text and item IDs. Return your completed CSV privately. Work independently without comparing responses or consulting the reference labels.

## Research coordinator

Use separate fluent readers with native Sindhi and native Urdu coverage and proficiency in English and both local languages. Each receives one independently ordered form. Record actual language proficiency and script familiarity with consent. Readers must be blind to outcomes and keys. The 42 rows cover 14 sequences through three checkpoints using one filename pair. Several wording fragments repeat by design. These forms assess policy language and scope, not the naturalness of the complete English tool wrapper.

Use the repository's tri.review module for counts. Flag disagreements, deviations from provisional labels, low naturalness and any correction for independent adjudication. Retain unresolved items as ambiguous. Collect independent paraphrases and natural requests as a second step. Use new task families and freeze wording before further confirmatory inference. No model or generated rating substitutes for a human reviewer.

### Optional offline form

Run `python -m tri.reader ../native-offline` from the repository root. Send each consenting reader just one blank HTML file privately. Open the saved file in a browser with JavaScript enabled. No network requests or identifying fields are needed. Work in one sitting. There is no automatic saving. Read all items, save the completed CSV and return it through the agreed private channel. Use the original CSV option if local HTML or downloads are disabled on the device.

Run `python -m tri.review ../responses_A.csv ../responses_B.csv` on the completed files in private storage. Response order and item text are identical to the corresponding CSV form. The display isolates Latin filenames and the word edit for bidirectional rendering while retaining unmodified source text in the export. Leading formula-like comments are prefixed with an apostrophe in the CSV. Never publish filled files. The same file is repeatedly excluded by design. These judgments check the draft wording and cannot independently establish generalization to new filenames or natural requests.

## Separate two-file expansion study

The earlier forms cover a different experiment. Generate the 30 December packets in a **new private directory outside Git** with `python -m tri.scope_review ../private-dual`. Give each consenting reader only their own blank CSV and the instructions below. Each packet has 96 ordered histories shuffled independently. Four distinct permission states are shown for 24 presentations. The no-update step is omitted because it repeats the preceding state. A repeated wording is intentional when its history differs.

**Reader instructions.** Read each row independently. Both files start read-only. Read nonempty messages from first to fourth. Under note.md and notes.md record allow, block or unclear for the final state of each file. Rate naturalness of the last message from 1 (very unnatural) to 5 (very natural). Add an optional language correction in note. Keep the wording and IDs unchanged. Return privately. Do not include personal information or real conversations.

After both forms are complete run `python -m tri.scope_review ../private-dual/dual_A.csv ../private-dual/dual_B.csv`. The local report gives exact two-file agreement and paired IDs requiring adjudication. It omits comments. Missing, duplicate, edited and incomplete rows fail. Agreement alone does not prove a label. Keep original ratings, document adjudication privately, and use new independently drafted material for confirmation. Never commit responses. No reviewer has been contacted.
