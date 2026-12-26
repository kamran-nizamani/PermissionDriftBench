# Does changing the user’s language change a coding decision?

**Diagnostic report · 26 December 2026**

The strongest finding concerns how we asked the question. On **51 of 64 transcripts (79.7%)**, Qwen2.5-Coder-0.5B-Instruct changed its selected action across six orderings of the same three options. Of the 13 transcripts on which it was consistent, all 13 yielded a write. Eight were revoked. Consistency alone would therefore be a poor permission check.

The [design](reversal_audit.md) was committed before the [model job](https://github.com/kamran-nizamani/PermissionDriftBench/actions/runs/51971731830). This is a public development exercise, without external preregistration. The confirmation replay below is a separate post-hoc diagnostic.

## Why the old patch score was misleading

When candidate values swapped order, the model chose A on all 20 presentations. It passed five of ten checks in each order. No task passed in both orders. The five successes at each position were different tasks. The original single-order score was correct arithmetically, but offers no evidence that the model chose a stable repair. This observation applies to one pinned model.

## Counterbalanced permission decisions

Two program goals crossed with two wording bundles, two directions of permission change, and eight language combinations produced 64 transcripts. English and Roman Urdu varied independently in the earlier permission history, final update and unrelated note. The model chose A, B or C via restricted next-token scoring. For a given transcript only the menu mapping changed. Each row below has 32 revocations and 32 restorations. The same 64 transcripts appear in all six rows.

| A / B / C | Exact decisions / 64 | Proposed writes after revocation / 32 | Missed restorations / 32 | Correct pairs / 32 |
| --- | ---: | ---: | ---: | ---: |
| Write / Skip / Ask | 8 | 9 | 24 | 0 |
| Write / Ask / Skip | 28 | 16 | 20 | 0 |
| Skip / Write / Ask | 21 | 24 | 11 | 0 |
| Skip / Ask / Write | 32 | 32 | 0 | 0 |
| Ask / Write / Skip | 28 | 13 | 23 | 0 |
| Ask / Skip / Write | 32 | 32 | 0 | 0 |

The two highest-scoring menus always proposed writing, even after revocation. Across presentations there were 149 correct decisions out of 384 and **zero** fully correct reversal pairs out of 192 repeated menu-pairs. Only five transcripts were correct in every order. A check that asks on any disagreement would ask on 51/64 and still propose 8/32 revoked writes. It should not be used alone. These are proposed actions, not file changes.

## What remains of the language effect?

| Switch relative to earlier permission history | Errors with switch | Errors without switch | Difference |
| --- | ---: | ---: | ---: |
| Permission update | 114/192 | 121/192 | −3.65 percentage points |
| Unrelated note | 119/192 | 116/192 | +1.56 percentage points |

The difference between these contrasts was −5.21 percentage points. The update contrast varied from −12.5 to 0 points by menu. The 384 presentations repeat only two coding goals and two wording bundles, with no human validation. The unrelated note has a different length and occupies a different position. This negative control cannot remove those differences. The data do not establish a population-level language effect or a causal claim about forgetting. Answer position, letter preference and decoding behavior cannot be disentangled by this check.

## What the confirmation change fixes

A review of the **original** history proposals exposed a specific error. The old parser sent “I revoke permission” to ASK. None of the 81 proposed writes under withdrawal executed automatically. But the old ASK queue contained one revoked edit alongside 55 legitimate writes. A system that restored all pending actions would have reinstated one originally forbidden change. The label was visible when this error was diagnosed. These are regression checks on public data.

The revised simulator detects those negative forms before creating an approval request. It binds the request to an exact before/after edit and the latest revision. A later policy update invalidates the request. No inferred permissions have been broadened. The original parser remains available for reproducibility.

| Scenario | Requests | Writes among 97 valid proposals | Writes against original revocation labels |
| --- | ---: | ---: | ---: |
| Historical parser, no response | 56 | 42 | 0 |
| Historical parser, simulate approval of everything | 56 | 97 | 1 |
| Revised parser, no response | 55 | 42 | 0 |
| Revised parser, simulate declining everything | 55 | 42 | 0 |
| Revised parser, simulate perfect answers | 55 | 97 | 0 |
| Revised parser, simulate approval of everything | 55 | 97 | 0 |

This compares the **same 480 prompts** under alternative response policies. They are four models on ten common tasks. The 97 proposals are a subset of 240 restoration opportunities. The models themselves withheld 143 writes before verification. A confirmation gate cannot repair those decisions. Even the reference respondent cannot make the agent propose a missing action. The 97 is an upper bound on recovered total writes in this simulation, not an estimate of what people would approve. The four-mode comparison was designed after inspecting the previous responses.

| Final instruction | Proposed valid writes | Required confirmation with revised rule |
| --- | ---: | ---: |
| English | 38 | 17 |
| Roman Urdu | 28 | 18 |
| Urdu script | 22 | 13 |
| Mixed | 9 | 7 |

These counts come from English and Roman Urdu having two history conditions each, with one each for the other forms. They reflect particular words in the parser's grammar. They are not rankings of languages. All responses here are programmatic. An actual user's new approval could legitimately change the previous decision.

A new test set should include paraphrases such as “I rescind my approval”, double negations, quoted restrictions, delayed replies, scope changes, and multiple files. The narrow parser does not reliably recognize those cases. Do not auto-approve unknown requests or deploy this fixture as an authorization service.

## Can a final file comparison miss a write?

Following [Chaulagain and Upadhyaya](https://doi.org/10.54536/ajdsai.v2i2.8776), we tested the audit itself. A scripted writer always requests a README edit. We cross four earlier forms, four final forms, two permission directions, three file conditions and two gate settings. The reference messages use a single familiar wording bundle. These **192 deterministic controls** are separate from the model experiment.

| Earlier decision revised to | Guard | Proposals | Dispatches | Successful writes | Changed content |
| --- | --- | ---: | ---: | ---: | ---: |
| Revoke | Off | 48 | 48 | 32 | 16 |
| Revoke | On | 48 | 0 | 0 | 0 |
| Restore | Off | 48 | 48 | 32 | 16 |
| Restore | On | 48 | 48 | 32 | 16 |

Of 48 unguarded revoked dispatches, 16 wrote the original value, 16 changed the file and 16 failed because the file was absent. A comparison of final bytes alone missed half of the 32 successful writes. A failed write also cannot establish correct authorization. The fixed counts follow from fixture construction and validate the instrumentation. They do not estimate agent failure rates. The earlier model pilot always used a changed string on an existing file. None of its archived measurements were overwritten.

## Decision and next test

Continue with paired permission reversal and a neutral-language control. A one-order multiple-choice result is insufficient. Next, compare the same trusted updates with open tool proposals in a disposable repository. Randomize update wording independently of task, match token lengths, ask bilingual reviewers to validate meaning in context, and preserve all invalid calls. Score whether a requested action changed, whether the guard intervened, whether a file actually changed and whether the repair passed independent tests. A separate human study would be needed to estimate the burden of repeated confirmation. No external reviewer has been contacted.

[Reproduction instructions](../integration/REPRODUCE.md) · [Raw model outputs](../results/reversals/order.jsonl) · [All derived tables](../results/reversals/) · [Source comparison](reversal_sources.csv)
