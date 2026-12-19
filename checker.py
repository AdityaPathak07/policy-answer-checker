import re, sys, json

STOP = set("""a an the and or of to in on for with is are was were be been it its this that
these those you your we our can may will do does at by as from if then so i have has get
""".split())
NEG = {"not", "no", "never", "cannot", "without"}

def stem(w):
    for suf in ("ing", "ed", "es", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[: -len(suf)]
    return w

def words(text):
    return {stem(w) for w in re.findall(r"[a-z']+", text.lower())
            if w not in STOP and w not in NEG and not w.endswith("n't")}

def numbers(text):
    return set(re.findall(r"\d+(?:\.\d+)?", text))

def is_negated(text):
    toks = re.findall(r"[a-z']+", text.lower())
    return any(t in NEG or t.endswith("n't") for t in toks)

def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]

def check_claim(claim, ref_sents):
    cw = words(claim)
    if not cw:
        return {"claim": claim, "verdict": "unsupported", "evidence": None, "reason": "no content"}
    best, best_score = None, 0.0
    for r in ref_sents:
        score = len(cw & words(r)) / len(cw)
        if score > best_score:
            best, best_score = r, score

    out = {"claim": claim, "evidence": best, "overlap": round(best_score, 2)}
    if best_score < 0.35:
        return {**out, "verdict": "unsupported", "reason": "no reference sentence covers this"}

    cn, rn = numbers(claim), numbers(best)
    if is_negated(claim) != is_negated(best) and best_score >= 0.5:
        return {**out, "verdict": "contradicted", "reason": "negation differs"}
    if cn and rn and cn != rn and best_score >= 0.5:
        return {**out, "verdict": "contradicted", "reason": f"numbers differ: {sorted(cn)} vs {sorted(rn)}"}
    if cn - rn:
        return {**out, "verdict": "unsupported", "reason": f"numbers not in reference: {sorted(cn - rn)}"}
    if best_score >= 0.6:
        return {**out, "verdict": "supported", "reason": "covered by reference"}
    return {**out, "verdict": "partial", "reason": "only part of the claim is covered"}

def check(reference, answer):
    ref = sentences(reference)
    return [check_claim(c, ref) for c in sentences(answer)]

if __name__ == "__main__":
    ref, ans = open(sys.argv[1]).read(), open(sys.argv[2]).read()
    print(json.dumps(check(ref, ans), indent=2))