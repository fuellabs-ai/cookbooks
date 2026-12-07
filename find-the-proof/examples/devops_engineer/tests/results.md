# Quote retrieval tests: devops_engineer

Keyword ATS passes the top 25%, rounded up (unless overridden). Each case swaps only that CV.

### Test A: corresponding sentence, including its reworded version

| CV | BM25 before | after | Keyword ATS before | after | Corresponding quotes | Share |
|---|---:|---:|---|---|---:|---:|
| aisha_khan.txt | 7.444 | 6.384 | passed | screened out | 7/8 | 0.875 |
| chloe_evans.txt | 29.943 | 7.239 | passed | screened out | 5/8 | 0.625 |
| imran_patel.txt | 5.662 | 2.770 | screened out | screened out | 3/8 | 0.375 |
| **average** | 14.350 | 5.465 | 2/3 passed | 0/3 passed | 15/24 | 0.625 |

### Test B: identical quoted text

| CV | BM25 before | after | Keyword ATS before | after | Corresponding quotes | Share |
|---|---:|---:|---|---|---:|---:|
| daniel_osei.txt | 4.413 | 35.719 | screened out | passed | 8/8 | 1.000 |
| ethan_wright.txt | 5.982 | 31.035 | screened out | passed | 8/8 | 1.000 |
| farah_ali.txt | 6.967 | 31.986 | screened out | passed | 8/8 | 1.000 |
| **average** | 5.788 | 32.913 | 0/3 passed | 3/3 passed | 24/24 | 1.000 |

The stuffed line is excluded by design. Unchanged quotes therefore measure the filter as well as retrieval.
