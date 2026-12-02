"""Shared deterministic input-span checks; no changes to atomic-claim semantics."""


def offset_failure(response, input_text):
    previous = 0
    for claim in response.claims:
        if (
            claim.start < previous
            or claim.end <= claim.start
            or claim.end > len(input_text)
            or not claim.text.strip()
            or input_text[claim.start : claim.end] != claim.text
            or input_text[previous : claim.start].strip()
        ):
            return "invalid_decomposition"
        previous = claim.end
    if input_text[previous:].strip():
        return "incomplete_decomposition"
    return None
