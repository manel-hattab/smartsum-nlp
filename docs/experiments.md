# SmartSum — Experimental Results

## Experiment 1: Lead-3 Baseline

### Configuration
- Dataset: XL-Sum
- Language: French
- Split: Test
- Number of evaluated articles: 1,086
- Method: Lead-3
- Sentence segmentation: spaCy (`fr_core_news_md`)
- Evaluation metrics: ROUGE-1, ROUGE-2, ROUGE-L
- ROUGE aggregation: Mean F-measure across articles

### Results

| Metric | Score |
|---|---:|
| ROUGE-1 | 0.2370 |
| ROUGE-2 | 0.0809 |
| ROUGE-L | 0.1626 |

### Execution
- Execution time: approximately 1 min 28 seconds
- Evaluation completed successfully.

### Observation
Lead-3 provides the first extractive baseline for SmartSum. It selects the first three sentences of each article without considering the content of the remaining sentences.

These results will serve as a reference for comparison with TF-IDF, TextRank and the abstractive model.