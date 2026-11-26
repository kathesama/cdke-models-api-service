# DEI-9 judge identity protocol v2 (proposed)

Status: proposed with the Codex-local executor amendment; not approved or
piloted. The sealed DEI-36 [rubric](rubric.md) remains the scoring baseline and
must retain its original bytes and `seal.json` hash. This file supersedes only
the old rubric's reference to Devin as the primary judge. It does not change
the four dimensions, weights, ordinal scale, aggregation, abstention rule,
blinding, development-only pilot limit or agreement threshold. This file's
exact hash is an additional input to the amended approval bundle.

Codex executes the local evaluation and coordinates two agent judges in
separate contexts. Codex may serve as primary only if its provider, model
family and exact model/version are disclosed and recorded. Otherwise, choose
a separately configured, identifiable primary agent before final scoring.
The independent reviewer never sees the primary scores or rationale. Neither
judge belongs to the Qwen or Gemma families; prefer distinct providers or
model families. Record both identities, versions, parameters and this file's
hash in each run's metadata.

Pilot both judges only on development responses. Allow one initial scored
pass and at most two revision-and-repilot cycles. Freeze the judge identities,
instructions, masking seed, scale, weights, aggregation and quadratic-weighted
Cohen kappa method only after the predeclared threshold of 0.61 is reached.
If the third pilot fails, stop before final scoring for methodology review.
After freeze, both judges score every valid final response independently;
retain both score sets, rationales and all disagreements. Report final kappa
and disclose that grading was agent-performed, not human.

Keep the sealed v1 rubric immutable during pilots. Judge-instruction changes
use a new versioned protocol file and record its hash and pilot number. If a
pilot shows that scoring dimensions, weights, scale or aggregation must change,
create a new rubric version instead of editing `rubric.md`; document the
development-only reason, obtain renewed approval of that scoring contract,
and record both the sealed baseline hash and active rubric hash in metadata.
The same active rubric version applies to every final cell. Do not tune on
final responses or replace the sealed dataset truth.

This proposed addendum becomes effective only with renewed approval of the
amended SPEC/PLAN bundle. It cannot be used to inspect final answers during
development or to silently rescore a completed final run.
