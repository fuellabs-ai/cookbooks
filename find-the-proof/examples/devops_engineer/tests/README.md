# Tests written before any run

Selection rule, declared before running: **strongest** = most requirements shown in `answer_key.json`;
**weakest** = fewest shown, leaving out CVs that already contain a keyword list; ties go to file order.

- `reworded/`: Test A. The 3 strongest CVs with the same experience, the job's key terms replaced by other words.
- `stuffed/`: Test B. The 3 weakest CVs with one added line listing every job keyword; nothing else changed.

Run from the cookbook folder: `python run_tests.py examples/devops_engineer`
