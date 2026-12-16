# ClaimCheck for GenLayer

ClaimCheck is an original GenLayer Intelligent Contract that fact-checks a claim against a live web source and stores the validator-agreed verdict on-chain.

- Website: https://kimmi99.github.io/claimcheck-genlayer/
- Contract: `claimcheck.py`
- Builder video: https://x.com/kimmi_id/status/2132372701876809782
- Portal agent: 3376

## How it works

1. `check_claim(claim, source_url)` rejects short claims and non-HTTPS sources.
2. `gl.nondet.web.render(source_url, mode='text')` fetches the source.
3. `gl.nondet.exec_prompt(...)` judges the claim using only that source and returns `SUPPORTED`, `CONTRADICTED` or `UNCLEAR` with a reason.
4. `gl.eq_principle.prompt_comparative(...)` requires validators to agree on the verdict and the factual basis for the reason.
5. Contract state stores the latest claim, source, verdict and reason, plus total/supported/contradicted/unclear counters.

## Methods

- Constructor: `__init__(name: str)`
- Write: `check_claim(claim: str, source_url: str) -> str`
- View: `get_summary() -> str`
- View: `get_last_result() -> str`

## Try it

Open the website to prepare the arguments, deploy `claimcheck.py` in GenLayer Studio with a name such as `ClaimCheck`, call `check_claim`, then read `get_summary` and `get_last_result`.

## Fix after steward review (16 Dec 2026)
Deterministic evidence gate inside the compared function: SUPPORTED/CONTRADICTED is stored only if the model's quoted evidence is a verbatim substring of the fetched source, and SUPPORTED additionally requires every number/date in the claim to literally appear in the source. Otherwise the verdict is downgraded to UNCLEAR before validator comparison.
