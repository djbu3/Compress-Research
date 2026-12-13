# Learning memory structures · study 7

Private follow-up to the six studies in Compress-Research, 13 December 2026.

**[Read the research decision](FINDING.md)** · [Complete numerical results](RESULTS.md) · [Natural text validation](research/NATURAL.md) · [Reproduce](REPRODUCE.md)

A tiny learned writer can preserve a relationship name and use it as a join key even if the encoder has no embedding for it. On 336 questions over eight new graph instances, exact paths fell from 330 with consistent labels to 14 with ungrounded aliases and three with new wording. The natural direction check also failed. The main recommendation is to keep raw evidence recoverable and test whether the writer can bind the correct participants on natural language before enlarging the model.

## Reading order for a reviewer

1. [Prior work and all six studies](research/LITERATURE.md), [closely related binding methods](research/COPY-RELATED.md) and [prospective review](research/REVIEW.md).
2. [Experimental design](EXPERIMENTS.md), [controls](BASELINES.md), [rules](PROTOCOL.md), [final freeze](FINAL.md), [ledger](LEDGER.csv), [job costs](tables/jobs.csv) and [lab notebook](LOG.md).
3. [Mathematics and counterexamples](MATH.md), [held-out results](RESULTS.md), [synthetic trace verification](research/TRACE.md), [independent transfer check](research/NATURAL.md) and [research decision](FINDING.md).
4. [Exact commands](logs/commands), [models](models/), [plans](plans/), [verification scripts](checks/), [raw numerical output](results/) and [CSV tables](tables/). Download and open [REPORT.html](REPORT.html) for the offline interactive version.

## How to inspect a claim

In [test.csv](tables/test.csv) select fit 17 and rate 0.012. Test means held-out graph structures with familiar syntax. Newlex replaces the role words. Renamed uses invented terms on both sides. Aliases preserves that state and changes the question terms. Filler adds “Foz.” to both sides. Newsyntax changes syntax and status wording together. Each score is a fraction. Timing fields end in ms. Population units are histories. Multiple perturbations of one graph are paired observations.

The gzipped JSON files in results/final-test contain the written tuples, complete state, six session counts, predicted programs and question-level outputs. The got field holds a preview of up to three edges. [Audit code](checks/audit.py) replays full routes. Regenerate identical observation text and questions with cases.getworld. For raw methods results/raw_final stores every ranked position. The natural test retains predictions by anonymized key. Instructions for the original public texts are in [transfer](transfer/README.md). Full external model weights and external corpus files are excluded. All learned small-model checkpoints are included.

A useful question to ask ChatGPT with this private branch attached is “Can the observed gains be explained by preserving lexical identity and retaining known kinship terms? Check the paired traces, derive the alias and punctuation counterexamples, and design a new natural-language test that could falsify that explanation.”
