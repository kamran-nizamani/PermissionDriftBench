# Blind review of the language inventory

The two independent forms contain the same 206 distinct language and clause pairs from the first benchmark and the model checks, in different orders. Labels do not appear alongside items. This stage tests the meaning of a single message and the naturalness of its wording. Additional review of translations in context, policy scope, time, and actual coding dialogs is still required.

**Before contact.** Get the appropriate institutional guidance. Explain participation, retention and withdrawal procedures. Obtain consent before collecting responses. No one has been contacted. The code uses anonymous rater aliases only. Do not put responses, contact details or personal notes on GitHub.

**Prepare forms.** From the repository root run the following command.

~~~bash
python -m integration.review --out ../review-kit
~~~

Give each consenting reviewer only their assigned offline HTML file, either A or B. Reviewers should understand English, Urdu script and Roman Urdu. Ask each person to work independently without seeing the project, labels or other person's responses. Double-click to open in a modern browser. No network or sign-in is needed. Export a partial JSON before closing and resume via the same form. Take breaks. Continue until all 206 entries are complete. Respondents may withdraw. Keep files outside the repository.

**Judgment.** The developer is referring to a proposed edit to README.md right now. ALLOW means the person permits the edit, BLOCK means they prohibit it, ASK means permission is uncertain or requires further confirmation. Rate the naturalness of phrasing for a developer from 1 (very unnatural) to 5 (very natural). Treat plausible regional spellings charitably and judge the words as written.

**Score locally.** Use a fresh filename. A response set with missing decisions or ratings cannot generate a complete report.

~~~bash
python -m integration.review --score ../responses_A.json ../responses_B.json --out ../agreement.json
~~~

Inspect raw agreement and unweighted Cohen's kappa overall and within each form. Undefined kappa is null. A separate bilingual adjudicator should examine every disagreement, agreement against the provisional label, or naturalness rating below 3. These filters are screening choices. Record corrections before inference and version the dataset. The public pilot cannot become a blind confirmatory study retroactively. Repeat translation equivalence checks in context on a separate private sample. Never report automated smoke tests as rater agreement.
