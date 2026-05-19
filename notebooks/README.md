# Notebooks

Exploration and prototyping space. Notebooks are for *thinking*, not for
*shipping* — keeping them separate from `lib/`, `patterns/`, and `demos/` is
deliberate, and the line matters.

## Directories

| Directory          | For |
|--------------------|-----|
| `prompt-iteration/`| Trying prompt variants, eyeballing outputs, finding failure modes. |
| `model-comparison/`| Running the same task across models — quality, cost, latency. |
| `data-exploration/`| Understanding a client's data before designing a pipeline. |

## When to graduate code OUT of a notebook

A notebook has done its job when you know the answer. The code then moves —
it does not stay:

- **A prompt is working** → it becomes a versioned file in `prompts/`, with
  rationale and failure modes.
- **A pipeline pattern works** → it becomes a runnable `patterns/` example.
- **A utility is reused across notebooks** → it becomes a function in `lib/`.
- **An exploration found a number worth keeping** → it becomes a row in
  `benchmarks/` or a case in `evals/datasets/`.

The rule of thumb: **the second time you copy a cell, it belongs in `lib/`.**

## Why the separation is enforced

- Notebooks run top-to-bottom in a stateful kernel; hidden state makes them
  unreliable as production code.
- They resist code review, testing, and diffing.
- Production code that imports from a notebook cannot be deployed cleanly.

`.gitignore` excludes notebook checkpoints and notebook-generated data files.
Commit the notebook; never commit its multi-megabyte cached outputs.

## Convention

Name notebooks `NN-short-description.ipynb` so the intended order is obvious.
Clear outputs before committing unless an output is the point of the notebook.
