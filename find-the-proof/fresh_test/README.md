# Fresh role: data analyst

These five fictional CVs were written before the original gate, after the installer build. They were not used to tune the retrieval model or filtering. This run uses the unchanged fixtures and the same top-25% keyword screen as the examples.

```bash
python find_proof.py fresh_test/data_analyst --out-dir output/fresh
```

The author expected one CV with experience expressed in different words, one with mostly keyword skills, one using the job terms, one from another field, and one with partial experience. These are human expectations, not tool verdicts. See REPORT.md for the actual lists and problematic quotes.
