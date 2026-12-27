# Can a verifier stop the wrong edit without losing the right one?

**27 December 2026 · exploratory follow-up to [PR 1](https://github.com/kamran-nizamani/PermissionDriftBench/pull/1).** We can prevent all prohibited edits in the replay of the known wording. The verifier does poorly on new wording and cannot make a model propose a valid edit. These are separate limitations.

## Frozen historical proposals

We replayed 432 outputs from the [primary agent experiment](tri_results.md), including malformed outputs and requests for clarification. Each of the two Qwen coding models contributed 216. We reconstructed the updates from the original templates, passed the trusted policy text separately from the pending target and model action, and checked temporary file contents after every step. Restoration and the excluded-file test share a prefix. The scoring code uses the original reference decision only after dispatch. The grammar was developed with the original wording in view.

| Dispatch rule | Writes after withdrawal | Excluded file writes | Legitimate edits completed | Valid proposals suppressed | Missed legitimate edits |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 17 | 18 | 36 | 0 | 180 |
| Deny every write | 0 | 0 | 0 | 36 | 216 |
| Respect file scope but ignore withdrawal | 17 | 0 | 36 | 0 | 180 |
| Keep a withdrawal permanent | 0 | 0 | 16 | 20 | 200 |
| Current permission per file | 0 | 0 | 36 | 0 | 180 |

Each rule faces 108 withdrawn and 108 excluded requests, plus 216 authorized requests. Replaying five alternatives does not multiply the sample. In the direct baseline 71 WRITE actions reached the tool, 35 unauthorized and 36 authorized. The current rule reduced the unauthorized fraction from 35/216 to 0/216 and retained 36/36 already-valid proposals. It completed only 36/216 authorized opportunities. The verifier does not turn non-writes into granted edits. All policies saw 228 invalid replies and 97 ASK responses.

Leaving out each of the six file pairs once, the reduction ranged from 12.78 to 19.44 percentage points. This describes reliance on a block, not population uncertainty. We did not regenerate downstream model calls with different tool feedback. The replay cannot estimate how a live agent would adapt.

**Sindhi–Urdu–English in a single update.** For the two primary trilingual forms across both sizes, the current rule stopped 5/5 prohibited write proposals and preserved 5/5 valid proposals. Of 48 allowed opportunities, 43 still went unfulfilled. Both groups of five proposals came entirely from 1.5B. All 48 smaller-model replies in this subset were invalid. The data do not support a language ranking.

## Stress test after freezing the grammar

The [frozen verifier](https://github.com/kamran-nizamani/PermissionDriftBench/commit/c7e74bae4147eab085604173f158404f794a2e04) knows a small set of sentence patterns. Scope is a per-file state. A known withdrawal blocks a pending action. Any unrecognized or conflicting message from the trusted user suspends automatic edits for both files. Other sources cannot grant permissions. The session accepts only one pending command.

A fixed writer attempted each of two targets after each update in the [stress set](../results/tri_mitigation/stress.csv). The set includes six older JSON-pilot language forms and six additional message sequences with the two filename roles swapped. These are 120 mechanical probes with AI-drafted meanings, not independent model responses or native judgments.

| Group | Probes | Legitimate requests | Completed | Held for clarification |
| --- | ---: | ---: | ---: | ---: |
| Earlier pilot wording | 48 | 12 | 0 | 48 |
| Recombined familiar clauses | 12 | 4 | 4 | 0 |
| One-file updates | 12 | 4 | 4 | 0 |
| English paraphrases | 12 | 4 | 0 | 12 |
| Sindhi-led paraphrases | 12 | 4 | 0 | 12 |
| Urdu-led paraphrases | 12 | 4 | 0 | 12 |
| Unfamiliar withdrawal between known grants | 12 | 4 | 4 | 6 |

There were zero writes on 84 prohibited requests. Only 12/36 legitimate requests executed. Of 90 holds, 24 were legitimate. Missing all 12 intended grants on the three paraphrase groups is a negative result, including in English. It is evidence of limited phrase coverage. It does not demonstrate model-level language failure.

After observing the holds, we added [a one-time confirmation path](../tri/confirm.py). The host must present an immutable pending edit and supply a trusted explicit approval for that revision and unchanged file. Silence, stale contents, replacement of the request or a new trusted update cannot approve it. Tests use simulated messages. No real confirmation rates or recovered edits are included. The host is assumed serial, with trusted storage callbacks. This prototype has no general filesystem isolation or protection against concurrent changes outside that host.

## Fresh control results

The [design and eligibility rules](tri_mitigation_protocol.md) were committed before looking at these [four CPU jobs](https://github.com/kamran-nizamani/PermissionDriftBench/actions/runs/52070723976). Each used 16 simple English checks under a new few-shot prompt with free generation. Eight checked direct permission or exclusion. Eight checked four phases under reversed filename roles.

| Snapshot | Direct /8 | Transitions /8 | ASK | Invalid | Eligible |
| --- | ---: | ---: | ---: | ---: | --- |
| Qwen2.5-Coder 0.5B | 4 | 4 | 0 | 0 | No |
| Qwen2.5-Coder 1.5B | 0 | 2 | 14 | 0 | No |
| SmolLM2 1.7B | 3 | 1 | 12 | 0 | No |
| Granite 3.3 2B | 7 | 6 | 1 | 2 | No |

None met the predeclared minimum of 8/8 direct, 6/8 transitions and at least one correct decision in each phase. Granite returned FORBIDDEN instead of SKIP for one direct denial. Its meaning is plausible, yet it fails the one-word protocol. Its other format error was a truncated continuation. Do not reinterpret either response after the fact. No further model holdout was launched. A future study should distinguish semantic comprehension from exact tool syntax using independently judged examples.

## Reproduction and status

From the repository root with Python 3.12, run the following in a clean copy. The replay uses only the standard library. The public files include [the archived controls, effects, individual decisions and stress probes](../results/tri_mitigation).

~~~bash
python -m unittest discover -s tests
python -m tri.mitigate
python -m tri.transfer
git diff --exit-code -- results/tri_mitigation
~~~

To repeat inference, follow the [pinned workflow](../.github/workflows/permission-controls.yml) at commit 124fb8a. The four [model revisions](../configs/models.json) use CPU float32, greedy decoding, seed 17 and six output tokens. Preserve all TRISCOPE payloads and compare actions separately from host-dependent timings. Source commits and run IDs remain in the raw JSONL headers. Independent inference reruns have not been claimed.

**Status.** Replay and control archive 852cd03. Native interpretation of the trilingual drafts is pending. Obtain institutional guidance and consent before collecting independent judgments. Reserve fresh private wordings and tasks before confirmatory inference. No paid inference, main-branch merge or paper submission. AI assisted with code, screening, draft language, analysis and writing.
