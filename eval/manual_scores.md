# Manual scores (baseline, 30 Dec 2026)
Graded against expected answers. Faithfulness and citation accuracy not yet checked.

- Correctness: 37/48 on 24 answerable questions
- Factual: 17 correct, 1 partial
- Multi-hop: 1 correct, 4 refused, 1 wrong
- Refusals on unanswerable: 6/6

## Failures
- Q1: counted one dataset twice (three instead of two)
- Q20-Q23: refused answerable multi-hop questions
- Q24: confused a study cited in the review with the land-cover paper

## Citation checks
- Q4, Q5, Q7: cited page differs from the gold page but supports the answer
- Q12: answer correct; cited p.11 does not mention Sentinel-2 or 2019 (citation error)
- Page-level retrieval metrics count only gold pages, so they may understate retrieval
- Other citations not yet checked

