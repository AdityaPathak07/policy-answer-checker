# Grounded or Not

A small checker that takes a reference document (a support policy) and an AI
answer, and says which claims in the answer the document supports.

## Run it

```bash
python checker.py examples/policy.txt examples/answer_partial.txt
python -m unittest
```

No dependencies. Python 3.8+.

## Output

One entry per claim (sentence) in the answer:

```json
{
  "claim": "Refunds are issued within 10 business days.",
  "evidence": "Refunds are issued to the original payment method within 5 business days.",
  "overlap": 1.0,
  "verdict": "contradicted",
  "reason": "numbers differ: ['10'] vs ['5']"
}
```

Verdicts:

| Verdict | Meaning |
|---|---|
| `supported` | A reference sentence covers the claim's content words |
| `partial` | Some of the claim is covered, some is not |
| `unsupported` | Nothing in the reference covers it |
| `contradicted` | Matches a reference sentence but flips a negation or changes a number |

## How it works

1. Split the answer into sentences, treating each as one claim.
2. For each claim, find the reference sentence with the highest overlap of
   content words (stopwords removed, crude suffix stemming).
3. Apply rules in order:
   - overlap < 0.35 -> `unsupported`
   - negation differs from best match (overlap >= 0.5) -> `contradicted`
   - numbers differ from best match (overlap >= 0.5) -> `contradicted`
   - claim has numbers not in the reference -> `unsupported`
   - overlap >= 0.6 -> `supported`, otherwise `partial`

It is deterministic and uses no API.

## Example cases

Defined in `test_checker.py` against a short returns policy:

- Supported: "You can return items within 30 days of delivery for a full refund."
- Unsupported: "We offer free return shipping on all orders."
- In between: "Items can be returned within 30 days if unused, and a prepaid
  label is included." (the first half is in the policy, the label is not)
- Contradicted (bonus): "Refunds are issued within 10 business days."

## Where it gets things wrong

- **Paraphrase:** "send back" vs "return" shares no words, so a correct answer
  can look unsupported.
- **Word reuse:** a claim that reuses policy words but changes the meaning in a
  way the number and negation checks miss can pass as supported.
- **Multi-fact sentences** get one verdict, even if half is right and half wrong.
- **Negation is crude:** "not" anywhere in the sentence counts, regardless of
  what it modifies.
- **Thresholds** (0.35, 0.5, 0.6) were tuned by hand on a handful of examples.

## What I'd change

Split sentences into atomic claims (on "and", commas, "but") so each fact gets
its own verdict, and replace word overlap with a semantic matcher so
paraphrases are handled. I'd also build a larger labelled set to tune the
thresholds instead of guessing.

## Not done

Missing-fact detection, off-topic detection.