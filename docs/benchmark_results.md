# IsmailReview feedback benchmark

**15 December 2026 · Issue #31 · OpenAI baseline**

All 45 requests succeeded. **41 of 45 scores (91.11%)** fell within the predefined ranges for 15 submissions. 2 of those submissions accounted for all four misses. Each miss was one point below the lower bound.

[Evaluation dataset](../data/evaluation_dataset.json) · [Recorded run](../data/benchmark_results/benchmark_20261215_120313_788527.json) · [Benchmark runner](../app/benchmark.py) · [Metric definitions](../app/evaluation_engine.py)

## Results by category

Agreement counts individual scores within range. Lower normalized standard deviation (SD) indicates less variation across repeats.

| Category | In range | Lexical coverage | Action verb rate | Mean normalized SD |
|---|---:|---:|---:|---:|
| Resume bullet | 9/9 | 17.49% | 72.41% | 2.14% |
| Activity description | 6/6 | 16.58% | 46.94% | 3.21% |
| Short answer | 3/6 | 31.57% | 62.50% | 0.00% |
| Essay paragraph | 6/6 | 18.93% | 66.07% | 0.00% |
| Full resume | 8/9 | 20.61% | 75.40% | 2.14% |
| Job matching | 9/9 | 30.74% | 80.00% | 1.72% |
| **Overall** | 41/45 | 22.71% | 68.96% | 1.63% |

Nine of 15 submissions received identical scores on all three attempts. The short answer case SA002 illustrates why agreement and consistency need separate measures.

| Case | Reference range | Three scores | Interpretation |
|---|---:|---|---|
| SA002 · Strong short answer | 8–10 | 7, 7, 7 | Perfectly repeatable, consistently below the reference |
| FR003 · Strong full resume | 8–10 | 8, 7, 8 | One of three scores fell below the reference |

For the same analyst job description, the weak, moderate and strong candidates averaged **13.33**, **44.33** and **95.67** out of 100 respectively. All nine scores fell within their assigned ranges. These three examples provide an initial check of ranking behavior.

## Method

The runner used the known category of each submission to choose its prompt, bypassing the writing classifier. It evaluated each case three times. The report records the model label as `gpt-5.6`. The runner sets this label in code. The two pilot requests are excluded. The full run took 373.21 seconds, or 8.29 seconds of elapsed time per attempt including processing overhead.

For each metric, the runner excludes unavailable values and retains zeroes. It averages response metrics over eligible successful attempts and consistency over eligible cases. Categories with more submissions therefore contribute more to the overall response averages.

- **Agreement** is the mean of the indicator $I(L \leq S \leq U)$ for score $S$ and inclusive reference bounds $L,U$.
- **Consistency** uses the sample SD $s=\sqrt{\sum_i(x_i-\bar{x})^2/(n-1)}$ within each case. Divide by 9 for the 1–10 scale or 100 for the 0–100 scale, then average across cases with at least two valid scores.
- **Lexical coverage** takes the highest word-frequency cosine similarity for each reference item against generated items in its section. It averages these values within each section, then equally weights sections with references. Job matching combines skills and experience for the strengths section.
- **Numerical integrity** measures $|A \cap B|/|B|$, where $A$ and $B$ contain the distinct numerical values in the input and generated revision. All **12 eligible revisions** scored 100%. The other 33 contained no extracted numbers. Reusing an existing value for a different accomplishment can escape detection.
- **Action verb rate** measures the fraction of suggestions starting with a verb in the evaluation dictionary. The table averages those fractions across responses.

## Interpretation and next experiment

The 45 attempts represent 15 distinct submissions. Three repeats give a preliminary estimate of variability. Reference ranges reflect provisional human judgments. Agreement measures alignment with those judgments.

Word overlap can undervalue paraphrases and overlook unrelated extra advice. The action verb check can miss useful suggestions beginning with “You could” and reward vague suggestions beginning with “Improve.” The saved metrics omit response text, so the reasons for the four misses remain open.

For the next comparison, preserve this dataset, rubric, prompts and metric definitions. Record the Git commit and model configuration alongside the new report. Review SA002 and FR003 against the original rubric before revising any ranges. Retain synthetic-case responses for a blinded human review of factual support, relevance and usefulness. Report any revised metrics separately so the original baseline remains comparable.

## Reproduce the run

From the repository root, activate the project environment and run the offline checks.

```powershell
python -m pytest app/test_evaluation_engine.py app/test_benchmark.py -v
```

With `OPENAI_API_KEY` configured, the following command schedules 45 paid model requests and writes a timestamped JSON report under `data/benchmark_results/`.

```powershell
python app/benchmark.py
```
