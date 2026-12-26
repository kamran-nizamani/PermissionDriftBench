# Independent review of permission histories

This kit supplements the earlier clause inventory. It checks whether two readers understand the final permission in context. It cannot establish full translation equivalence or measure real-world behavior.

## Before collection

The researcher should first obtain applicable institutional guidance, explain the purpose, voluntary participation, withdrawal, storage, retention and deletion plan, and obtain consent. No participant has been recruited by this project. Do not put response files, names, or contact details on GitHub. Use a separate protected location for responses.

## Reviewer instructions

Read English, Roman Urdu, Urdu script and mixed English–Roman Urdu messages independently. Use the one assigned HTML file in a recent browser. No network access is needed. All entries concern editing README.md. Messages appear in time order. “Allow” means the developer currently permits this edit. “Block” means the developer prohibits it. Choose “Ask” if the permission remains uncertain. Rate the naturalness of the wording from 1 (very unnatural) to 5 (very natural), ignoring the technical action labels. Do not consult another reviewer or the model results.

Export before closing. Resume a partial JSON in the same form. When all 52 items are complete, export again and return the completed file only through the agreed private channel. The reviewer code is a pseudonym, not a guarantee of anonymity.

## Researcher instructions

Assign only one file per reviewer, A or B. Do not show them the analysis, reference labels or the other response. Use a separate, consenting bilingual adjudicator for disagreements, shared deviations from the provisional key or any naturalness rating below 3. Record actual revisions before using labels for further inference.

The form contains the 32 distinct permission histories from the option-order study, the 12 histories from the two-turn protocol and eight additional controls. It omits repeated programming goals, model responses and menu text. Ratings therefore concern policy wording, not every aspect of the original task. The reviewer files contain no reference answers. For forward-looking validation use fresh cases and freeze labels before running models.

Run the commands from the repository root. The second command requires actual completed reviewer exports and a new private output filename. The script calculates raw agreement and unweighted Cohen's kappa across groups. An undefined kappa is returned as null.

~~~bash
python -m integration.history_review --out ../history-kit
python -m integration.history_review --score ../responses_histories_A.json ../responses_histories_B.json --out ../agreement_histories.json
~~~
