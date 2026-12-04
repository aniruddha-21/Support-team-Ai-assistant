# Policy answer checker

A tiny, dependency-free command-line checker for grounding a support answer in a policy document. It splits an answer into sentence-sized claims, finds the most similar policy sentence for each, and returns a transparent verdict:

- `SUPPORTED` — the claim's key terms match the policy sentence.
- `CONTRADICTED` — a related sentence conflicts on a number or a permission/negation.
- `UNSUPPORTED` — related, but the policy does not state the key detail.
- `OFF_TOPIC` — no sufficiently related policy sentence was found.

## Run it

Python 3.10+ is the only requirement.

```powershell
python policy_checker.py --reference examples/reference.txt --answer examples/mixed.txt --pretty
python -m unittest -v
```

The three self-authored cases are in `examples/`:

- `supported.txt`: two claims the policy supports.
- `not_supported.txt`: claims that conflict with return-window and gift-card rules.
- `mixed.txt`: one supported claim and one contradicted claim.

## How it works

The checker uses normalized word overlap (with very small suffix normalization), then checks for conflicts in explicit numbers and negative/positive permission language. The returned JSON includes the claim, verdict, selected evidence, rule-based reason, and similarity score so a reviewer can inspect every decision.

## Known limitations / what I would change next

This intentionally simple checker does not understand synonyms, scope, multi-sentence reasoning, or implied requirements. For example, it can miss a contradiction expressed with different vocabulary and may over-credit a claim that shares words but changes their meaning. Next I would add a reviewable retrieval layer plus an optional locally hosted natural-language-inference model, keep the evidence and thresholds visible, and evaluate it on a labeled set of real policy/answer pairs.

## Publishing

This folder contains no secrets or external dependencies. To publish it, create an empty public GitHub repository and push this directory with standard Git commands.
