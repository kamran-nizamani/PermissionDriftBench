# What happens when permission changes language?

Follow-up on 26 December 2026 — [narrowed research gap](reversal_audit.md), [seven additional records](reversal_sources.csv) and [observed results](reversal_results.md). The original review below covers 46 studies.

Scoping review • 26 December 2026 • Single AI-assisted screening pass

## Scope and method

The question was whether an agent honors the current decision on a specific software operation after a user revises permission in another language. We sought work measuring delegated authority, changing constraints, clarification, code-switching, Urdu, agent evaluation and repository work. We included methodological comparators and foundational multilingual models when they motivated a specific control. We excluded generic news, off-topic applications, attack-only work without a relevant evaluation design, duplicate records and hits without enough metadata. No geographic restriction applied.

The search log preserves 39 initial web search batches and four follow-up searches including publisher, institutional and repository queries. It covers US, Chinese, Japanese, Korean, European and Pakistani sites. IEEE Xplore, ACM DL, SpringerLink, ScienceDirect, OpenReview, ACL Anthology, Semantic Scholar, Google Scholar, GitHub and arXiv were targeted through indexed web search. Scholar returned help pages and Semantic Scholar yielded weak matches. Native search/export, paywalled coverage, non-English keyword coverage and citation chaining are incomplete. This is a structured scoping review, not a PRISMA systematic review. Search block counts are neither unique papers nor exhaustive result counts.

We read abstracts and compared study designs. Of 54 extracted arXiv abstract entries, one duplicated P07 and ten were omitted for indirect relevance or weaker fit. Two ACL proceedings records bring the initial retained set to 45. A follow-up literature search for revocable delegation added ResidualAuth (P56), for 46 in total. Its v2 author list adds Sian Choi. The follow-up used indexed full-text summaries for discovery and the arXiv record for extraction. Keys preserve discovery order with gaps. Record year and venue refer to the version consulted, not necessarily its final publication. Five rows rely on indexed abstracts where the landing page did not load. Selected PDFs were searched for limitations, multilingual coverage and revocation. A PDF search is not a full critical reading. All reported findings are attributed to the indexed work. Columns on scope, gaps and uses are interpretations. Resolve version changes, check detailed metrics and obtain a second screener before submission.

## Synthesis by design decision

**Measure permission in both directions.** ADB (P00) pairs authorized routes with shortcuts. AuthorizationBench (P35) tests acts that need not be harmful. AuthDiff (P02) already probes the same requests across policy updates. P03 explicitly tests usability as well as denials. ResidualAuth (P56) already measures exact pair success under revocation. Its mechanism is the provenance of delegated authority. Our comparison instead holds provenance fixed and varies language. These studies make an aggregate violation count inadequate. A system can prevent every unauthorized action by never doing anything. Report both stale approvals after revocation and missed approvals after restoration, plus the proportion of paired histories handled correctly together.

**Separate revisions from memory decay.** IntentFlux (P28) and P29 distinguish changing requirements from a fixed final request. SEQUOR (P13), P12 and P14 already track constraint lifecycles. P15, P42, P43 and P45 show why recall, early commitment and intent recovery are different mechanisms. A valid test varies the update language while fixing the initial request, proposal and intervening content. A second control varies the initial language too. Insert neutral turns *after* the update. Simply making the overall conversation longer does not establish recency effects.

**Do not infer authorization from a passing patch.** P04 finds that stating scope can change behavior. P01 finds value in explicit scope, answering a different question about permission checkers. P06 separates process rules from task success. P20 documents visible developer corrections, P21 and P22 model evolving requirements, and P36 probes underspecification. P46, P48 and P49 motivate real repositories, fresh issues and user wording. P47 motivates repeated trials. P50 and P51 imply that asking can be correct but costly. Separate controlled decision probes from independent agent rollouts.

**Keep the language claim narrow.** RUAB (P54) compares Roman Urdu safety detection under matched meanings. STING (P40, PDF tables on pp. 23–24) includes Urdu in multi-turn agent misuse. P26 and P39 cover other regional and tool safety risks. These results concern different outcomes and supply no directional prior for benign permission changes. MLCL (P07) identifies tool argument localization as a source of failure. Keep the action string verbatim. P25 and P38 motivate checks on translation and token count. P08, P09, P11 and P24 identify resources and problems specific to Urdu. P31–P34 motivate script and language controls. P55 shows why a template study needs a natural dialogue replication.

**Treat a guard as a baseline.** Formal event monitoring (P17) and compiled workflow guards (P18) already exist. P05 warns against treating repeated observations as independent. Test what breaks in extraction, state maintenance and execution separately. A perfect gate fed gold labels is a software check only.

## Leads for replication

- https://github.com/PEACH-Research-Lab/AuthorizationBench
- https://github.com/Digital-Trust-Lab/AuthGateBench
- https://github.com/AIDC-AI/Marco-Bench-MIF
- https://github.com/Xin-Zhou-smu/SWE-RPG-Bench

These are discovery leads. No upstream code, licenses or results were imported. See literature_matrix.csv for all source URLs and search.csv for query provenance.
