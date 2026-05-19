# Accuracy benchmarks

Task accuracy and quality scores, by model.

## What to record

| Field | Notes |
|-------|-------|
| model | exact id + version |
| task / dataset | which standard task, which golden set |
| scorer | exact-match / semantic / LLM-judge / rubric |
| score | the number |
| n | dataset size — a score on 10 cases is not a benchmark |
| date | models change silently |

## Notes

- The score is meaningless without the **scorer** and the **dataset**. An
  exact-match score and an LLM-judge score on the same task are not comparable.
- Use a frozen golden set so scores compare across models and over time. Build
  it in `evals/datasets/`.
- 50+ cases minimum for a number you would put in a client deliverable.

Produced by `evals/` holding the prompt constant and varying the model.
