# Lead-3 Baseline Results

## Dataset
- **Corpus**: XL-Sum French
- **Split**: Test set
- **Number of articles**: 1,086

## Methodology
- **Method**: Lead-3 extractive summarization
- **Implementation**: Select the first 3 sentences from each article
- **Sentence segmentation**: spaCy French model (fr_core_news_md)

## ROUGE Scores

| Metric | F-measure |
|--------|-----------|
| ROUGE-1 | 0.2370 |
| ROUGE-2 | 0.0809 |
| ROUGE-L | 0.1626 |

## Interpretation

### ROUGE-1 (0.2370)
- Measures unigram overlap between generated and reference summaries
- 23.7% of unigrams in the reference appear in the Lead-3 summary
- This is a reasonable baseline for news articles where key information often appears early

### ROUGE-2 (0.0809)
- Measures bigram overlap
- 8.09% bigram overlap indicates moderate phrase-level similarity
- Lower than ROUGE-1, which is expected (bigrams are more specific)

### ROUGE-L (0.1626)
- Measures longest common subsequence
- 16.26% indicates partial sentence structure preservation
- Between ROUGE-1 and ROUGE-2, as expected

## Baseline Status
✅ Lead-3 baseline established successfully

This baseline will be used to compare against:
- TF-IDF extractive method (Phase 4)
- TextRank extractive method (Phase 4)
- Abstractive summarization with pretrained models (Phase 5)

## Date
Generated: 2026-12-19

## Notes
- Lead-3 is a simple but effective baseline for news articles
- Results are within expected range for French news summarization
- Performance may vary significantly on academic documents (longer, different structure)
