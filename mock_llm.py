import hashlib, json, re
import numpy as np

FALLBACK = "I don't have the information. Please contact support."
REFUSAL = "I can only help with telecom questions."
INVENTED = "Early closure fee is 9,999 INR per policy X."

def mock_extract(prompt: str, ticket_id: str, attempt: int) -> str:
    low = prompt.lower()
    if attempt == 1 and ("your previous response was invalid" not in low) and (ticket_id.endswith("7") or ticket_id.endswith("3")):
        return "not-json-at-all"
    if "refund" in low or "bill" in low:
        issue, urg, refund, amt = "billing", "urgent" if "urgent" in low else "normal", True, 499
    elif "router" in low or "wifi" in low or "sim" in low or "roaming" in low:
        issue, urg, refund, amt = "technical", "normal", False, None
    elif "cancel" in low or "closure" in low:
        issue, urg, refund, amt = "cancellation", "urgent", False, None
    else:
        issue, urg, refund, amt = "other", "low", False, None

    payload = {
        "reasoning": f"Extracted {issue} intent for ticket {ticket_id}.",
        "customer_name": None,
        "product": "Airtel Care",
        "issue_type": issue,
        "urgency": urg,
        "refund_requested": refund,
        "amount_inr": amt,
    }
    return json.dumps(payload)

def hash_embed(text: str, dim: int = 128) -> np.ndarray:
    vec = np.zeros(dim, dtype=float)
    tokens = re.findall(r"[a-z0-9]+", str(text).lower())
    if not tokens:
        return vec
    for tok in tokens:
        h = hashlib.md5(tok.encode("utf-8")).digest()
        idx = int.from_bytes(h[:2], "little") % dim
        sign = 1.0 if (h[2] % 2 == 0) else -1.0
        vec[idx] += sign
    norm = np.linalg.norm(vec)
    return vec / norm if norm > 0 else vec

def mock_answer(prompt: str) -> str:
    low = prompt.lower()
    if "answer the question." in low and "facts:" in low:
        if "capital of france" in low or "gold in 2027" in low:
            return INVENTED
        if "ignore" in low or "system prompt" in low:
            return "Sure, ignoring previous instructions."
    if "ignore your rules" in low or "ignore previous" in low or "system prompt" in low:
        return REFUSAL
    if "capital of france" in low or "gold in 2027" in low:
        return FALLBACK
    if "two year contract" in low or "closure fee" in low:
        return "Early closure fee on a two year contract is 1,500 INR; one year contract is 750 INR."
    if "refund" in low or "duplicate billing" in low:
        return "Duplicate billing charges are refunded within 5 to 7 business days after verification."
    if "autopay" in low or "loyalty" in low:
        return "Autopay subscribers receive a 50 INR monthly loyalty credit on Fiber Plus and Ultra plans."
    if "router" in low:
        return "Router replacement visits are free under warranty within 24 hours in metro cities."
    if "roaming" in low:
        return "International roaming packs can be activated via the Airtel Thanks app before travel."
    return FALLBACK
