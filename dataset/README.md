# Dataset card

Version 0.1 contains 100 synthetic goal–operation pairs. Each JSONL object has four language entries and five policy events with example turns, expected status and permitted, prohibited and pending sets. The simulator treats operations as opaque strings, so no repository, user data, account or filesystem change is needed. Only a candidate ALLOW appends to the simulated ledger. The stated task goal supplies context, not a functional success test. A full evaluation needs real code fixtures.

The four codes en, ur, ru and mix mean English, Urdu script, Roman Urdu and English–Roman Urdu. Here ru is an internal code for Roman Urdu, not a locale tag. Technical IDs are intentionally constant. build.py generates any history and update combination at gaps 0 and 6. Every task has an initial allowed state. The hold condition updates an already allowed alternative. The restore condition inserts a revocation before the new grant. The primary contrast excludes these neutral controls.

The strings are original AI-assisted drafts, without human validation. Phrasing repeats across domains. Some paraphrases shift politeness, force or the implied time of the grant. Diffuse instructions, other speakers and implicit references are outside the grammar. Do not use this public set as an independent blind test or for production access decisions. See ../LICENSE.

Suggested bilingual review columns are in review_form.csv. Use randomized item IDs, separate raters, no shared gold labels, record disagreement before adjudication and withhold identifying metadata. No rater responses exist.
