# Quote retrieval tests: hr_advisor

Keyword ATS passes the top 25%, rounded up (unless overridden). Each case swaps only that CV.

### Test A: corresponding sentence, including its reworded version

| CV | BM25 before | after | Keyword ATS before | after | Corresponding quotes | Share |
|---|---:|---:|---|---|---:|---:|
| amira_hassan.txt | 5.557 | 3.984 | screened out | screened out | 6/7 | 0.857 |
| claire_whitmore.txt | 30.611 | 7.004 | passed | passed | 5/7 | 0.714 |
| dev_sharma.txt | 2.383 | 2.383 | screened out | screened out | 6/7 | 0.857 |
| **average** | 12.850 | 4.457 | 1/3 passed | 1/3 passed | 17/21 | 0.810 |

### Test B: identical quoted text

| CV | BM25 before | after | Keyword ATS before | after | Corresponding quotes | Share |
|---|---:|---:|---|---|---:|---:|
| emily_turner.txt | 5.601 | 24.235 | screened out | passed | 7/7 | 1.000 |
| faisal_ahmed.txt | 5.310 | 24.127 | screened out | passed | 7/7 | 1.000 |
| grace_okafor.txt | 5.743 | 24.870 | screened out | passed | 7/7 | 1.000 |
| **average** | 5.551 | 24.411 | 0/3 passed | 3/3 passed | 21/21 | 1.000 |

The stuffed line is excluded by design. Unchanged quotes therefore measure the filter as well as retrieval.
