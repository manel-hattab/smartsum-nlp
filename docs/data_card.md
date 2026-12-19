
# Data Card — XL-Sum French

## 1. Identification

- Dataset: XL-Sum
- Configuration: french
- Source: BBC News
- Hugging Face: csebuetnlp/xlsum
- Task: Abstractive Text Summarization
- Language: French

## 2. Dataset Structure

The dataset contains three official splits:

| Split | Number of examples |
|---|---:|
| Train | 8,697 |
| Validation | 1,086 |
| Test | 1,086 |

Each example contains:
- id: Article identifier
- url: Original article URL
- title: Article title
- summary: Human-written reference summary
- text: Original article text

## 3. Test Split Exploration

Number of articles: 1,086

### Article length (words)
- Mean: 363.67
- Median: 251.5
- Minimum: 65
- Maximum: 1,440

### Summary length (words)
- Mean: 23.68
- Median: 23
- Minimum: 9
- Maximum: 48

## 4. Data Quality

| Check | Result |
|---|---:|
| Empty articles | 0 |
| Empty summaries | 0 |
| Duplicate IDs | 0 |
| Duplicate texts | 0 |

## 5. Intended Use

The corpus will be used to:
- Evaluate extractive summarization methods.
- Evaluate the pretrained abstractive model.
- Compare generated summaries with human-written references.
- Calculate ROUGE-1, ROUGE-2 and ROUGE-L.

## 6. Limitations

- The corpus contains news articles, not academic courses.
- Results on news articles may not generalize to long educational PDFs.
- ROUGE does not fully measure factual consistency or readability.

## 7. License and Ethics

Dataset license: CC BY-NC-SA 4.0.

Attribution and license conditions must be respected.
Redistribution of original articles requires checking
the applicable rights and dataset terms.
