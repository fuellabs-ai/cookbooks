# HobbyLM-Embed cookbooks

Six small cookbooks and a fine-tuning guide for the [HobbyLM-Embed](https://huggingface.co/harims95/hobbylm-embed-140m) embedding model. Each folder holds a script, sample data and a walkthrough notebook. Everything runs locally on CPU. Most recipes use embeddings only; paper-says-that optionally calls a local LLM.

## The cookbooks

| Cookbook | What it does | Who it's for | Embedding task | Try it |
|---|---|---|---|---|
| [What really changed in v2?](what-changed/) | Compares two versions of a document clause by clause and reports only the changes that altered meaning. | Marketers, store owners, account managers | Semantic similarity | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/fuellabs-ai/cookbooks/blob/main/what-changed/walkthrough.ipynb) |
| [No more "trust me bro"](show-me-where/) | Checks an answer against your own documents and points to the section that backs it up, or says the answer is not there. | Support leads, RAG developers, security reviewers | Retrieval, with a "not found" answer | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/fuellabs-ai/cookbooks/blob/main/show-me-where/walkthrough.ipynb) |
| [Show a few, it sorts the rest](sort-from-a-handful/) | Sorts new items into labels from about five examples per label and sends the ones it is unsure about to a person. | Recruiters, admissions offices, open source maintainers | Few-shot classification | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/fuellabs-ai/cookbooks/blob/main/sort-from-a-handful/walkthrough.ipynb) |
| [What are users really asking for?](what-people-ask-for/) | Groups a feedback export into named piles and similar groups, and counts how often each ask repeats. | Product managers, product owners, support leads | Clustering and near-duplicate grouping | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/fuellabs-ai/cookbooks/blob/main/what-people-ask-for/walkthrough.ipynb) |
| [Coverage checklist](coverage-checklist/) | For each loss in a home or auto claim, finds the policy sections that decide coverage, for a human to sign off. | Claims adjusters, intake specialists, claims supervisors | Retrieval | [Run locally](coverage-checklist/) |
| [Seen this failure before?](seen-this-failure/) | Finds past work orders that describe the same fault in different words, with the recorded fix beside each one. | Maintenance techs, reliability engineers, fleet mechanics | Retrieval | [Run locally](seen-this-failure/) |
| [Semantic search in Postgres](postgres-semantic-search/) | Adds meaning-based search to the Postgres app you already run, with pgvector and a 140M CPU model. | Backend and app developers, support engineers | Retrieval | [Run locally](postgres-semantic-search/) |
| [No results? Search by meaning](no-results-search/) | Finds store products for everyday shopper words when keyword search returns nothing. | Store owners, e-commerce managers, search engineers | Retrieval | [Run locally](no-results-search/) |
| [Type it once, the filters fill in](type-it-once/) | Fills a site's search filters from one typed sentence: rules handle numbers, prices, sizes, guest counts and dates, negation is checked before matching, and the model matches the remaining phrases to the catalog's own values. | Online stores, hotel booking, travel search | Matching phrases to a fixed list of values | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/fuellabs-ai/cookbooks/blob/main/type-it-once/walkthrough.ipynb) |
| [Say no to ATS](find-the-proof/) | Retrieves the closest CV sentence for each job requirement, showing keyword-screened-out CVs before keyword passes. A person judges the quotes. | Recruiters, job seekers, hiring managers | Requirement-to-sentence retrieval | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/fuellabs-ai/cookbooks/blob/main/find-the-proof/walkthrough.ipynb) |

| [Does the paper actually say that?](paper-says-that/) | Finds source passages for claims in arXiv papers or fictional local drafts; includes a CPU quickstart and smoke test. | Researchers, reviewers, writers | Passage retrieval | [Open in Colab](https://colab.research.google.com/github/fuellabs-ai/cookbooks/blob/main/paper-says-that/walkthrough.ipynb) |
| [Case folder](show-me-where/examples/case-folder/) | Search fictional case files and retain file-qualified evidence. | Researchers and case reviewers | Multi-file retrieval | [Read the example](show-me-where/examples/case-folder/) |

## Fine-tuning guide

| Guide | What it does | Who it's for | Embedding task | Try it |
|---|---|---|---|---|
| [Fine-tune on your own data](fine-tune-on-your-data/) | How to fine-tune the model on your own question and passage pairs on CPU, save it, and compare it against the base model on your own held-out data before switching. | Search engineers, support teams, ML engineers | Fine-tuning for retrieval | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/fuellabs-ai/cookbooks/blob/main/fine-tune-on-your-data/walkthrough.ipynb) |

## The model

`harims95/hobbylm-embed-140m`: 140M total parameters, 36M active (excluding embeddings), 512-dimensional vectors, English. See [AGENTS.md](AGENTS.md) for load settings and tested thresholds, and each folder's README for its quickstart.

## License

[Apache-2.0](LICENSE)
