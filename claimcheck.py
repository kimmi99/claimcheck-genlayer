# v0.4.0
# { "Depends": "py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0" }

import genlayer as gl
from genlayer.types import *


class ClaimCheck(gl.contract.Contract):
    name: str
    total_checks: u256
    supported_count: u256
    contradicted_count: u256
    unclear_count: u256
    last_claim: str
    last_source_url: str
    last_verdict: str
    last_reason: str

    def __init__(self, name: str):
        self.name = name
        self.total_checks = u256(0)
        self.supported_count = u256(0)
        self.contradicted_count = u256(0)
        self.unclear_count = u256(0)
        self.last_claim = ""
        self.last_source_url = ""
        self.last_verdict = "NONE"
        self.last_reason = "No claim has been checked yet."

    @gl.public.view
    def get_summary(self) -> str:
        return (
            self.name + " | total=" + str(self.total_checks)
            + " supported=" + str(self.supported_count)
            + " contradicted=" + str(self.contradicted_count)
            + " unclear=" + str(self.unclear_count)
            + " last_verdict=" + self.last_verdict
        )

    @gl.public.view
    def get_last_result(self) -> str:
        return self.last_verdict + " | " + self.last_claim + " | " + self.last_source_url + " | " + self.last_reason

    @gl.public.write
    def check_claim(self, claim: str, source_url: str) -> str:
        if len(claim) < 10:
            raise gl.vm.UserError("Claim is too short")
        if not source_url.startswith("https://"):
            raise gl.vm.UserError("Source URL must start with https://")

        def leader_fn():
            web_data = gl.nondet.web.render(source_url, mode="text")
            prompt = f"""
You are a careful fact-checker. Decide whether the SOURCE supports,
contradicts, or does not clearly settle the CLAIM. Use only the source.
Do not use outside knowledge.

CLAIM:
{claim}

SOURCE URL:
{source_url}

SOURCE TEXT:
{web_data}

Reply in exactly this format, with no extra lines:
VERDICT|one short reason sentence
where VERDICT is exactly one of SUPPORTED, CONTRADICTED, or UNCLEAR.
"""
            return gl.nondet.exec_prompt(prompt).strip()

        result = gl.eq_principle.prompt_comparative(
            leader_fn,
            "The verdict word before the | must be identical. The reason may be worded differently but must give the same factual basis.",
        )
        parts = result.split("|", 1)
        verdict = parts[0].strip().upper()
        reason = parts[1].strip() if len(parts) > 1 else "No reason supplied."
        if verdict not in ("SUPPORTED", "CONTRADICTED", "UNCLEAR"):
            verdict = "UNCLEAR"
            reason = "Validator output could not be classified. " + reason

        self.total_checks += u256(1)
        if verdict == "SUPPORTED":
            self.supported_count += u256(1)
        elif verdict == "CONTRADICTED":
            self.contradicted_count += u256(1)
        else:
            self.unclear_count += u256(1)
        self.last_claim = claim
        self.last_source_url = source_url
        self.last_verdict = verdict
        self.last_reason = reason
        return verdict + "|" + reason
