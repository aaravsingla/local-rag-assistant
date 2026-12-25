# Local RAG Documentation Assistant

Ask questions about your own documents and get answers with citations, **without anything leaving your machine**.
Before you see an answer, each factual sentence is checked against the retrieved text. Sentences that can't be
supported trigger a retry, are removed, or lead the assistant to say it doesn't know.

Built with LangChain, Ollama (Llama 3.1 8B), FAISS, LettuceDetect and Streamlit.

## How it works

```mermaid
flowchart LR
    D[PDF, Markdown,<br>text and code] --> C[Chunk and embed]
    C --> F[(FAISS index)]
    Q[Question] --> R[Retrieve top 4]
    F --> R
    R -->|relevant| L[Llama 3.1 8B<br>through Ollama]
    R -->|nothing relevant| N[Not found]
    L --> V{Check every<br>sentence}
    V -->|supported| A[Cited answer]
    V -->|not supported| T[Retry once]
    T --> V
    V -->|still not supported| X[Remove the sentence<br>or abstain]
```

- **Two-level grounding check.** Each sentence is compared with the text it cites, then with everything that was
  retrieved. This separates a wrong citation, which gets corrected, from an unsupported claim.
- **Offline by design.** Only loopback addresses are accepted for model calls, and telemetry is turned off. Tests run
  the app behind a network guard that blocks every outside connection. See [docs/NETWORK.md](docs/NETWORK.md).
- **Exact sources.** Citations point to the file with its page or line numbers, and show the matching excerpt.
- **A baseline to compare with.** `keyword_app.py` is a separate BM25 keyword-search assistant that uses the same prompt
  and model, without the grounding checks.

## Measured so far

Measured on the development split of a question set about the [uv](https://github.com/astral-sh/uv) documentation, on a
laptop with an RTX 4050 (6 GB). Each number comes from a file in [`results/`](results).

| What | Result | Source |
|---|---|---|
| Right passage in the top 4 | 27 of 28 answerable questions (96.4%) | `retrieval_dev.json` |
| Unsupported answers caught | 33 of 33 | `grounding_calibration.json` |
| Good answers wrongly rejected | 2 of 25 (8%) | `grounding_calibration.json` |
| Median time per answer, Llama 3.2 3B | 1.6 s without a retry | `latency_PROD_fast_*.md` |
| Median time per answer, Llama 3.1 8B | 4.0 s without a retry | `latency_PROD_default_*.md` |

The two grounding numbers come from the same examples used to choose the thresholds, so expect lower scores on new
data. Median times include questions answered "not found" without calling the model.

**Not measured yet:** whether this assistant hallucinates less than the keyword baseline. The blind, multi-judge
evaluation is built ([eval/PROTOCOL.md](eval/PROTOCOL.md)), but its 60-question test split hasn't been run.

## Quick start

You need Python 3.12 and [Ollama](https://ollama.com).

```bash
git clone https://github.com/aaravsingla/local-rag-assistant.git
cd local-rag-assistant
python3.12 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

ollama pull llama3.1:8b
ollama pull llama3.2:3b
ollama pull nomic-embed-text
python scripts/check_env.py --download   # downloads the grounding model once
```

Start the app, then add your documents in the browser:

```bash
streamlit run app.py
```

Or use the command line. Sample documents are in `data/docs`:

```bash
python -m rag_assistant.cli ingest
python -m rag_assistant.cli ask "Which version added the export command?" --profile fast
```

Models, chunk sizes and grounding thresholds are set in [config.yaml](config.yaml).

## Tests

```bash
pip install -e ".[dev,eval]"
pytest -q                    # unit tests; no Ollama or model downloads needed
pytest -q -m integration     # needs Ollama and the downloaded models
```

## Project layout

```
app.py                  Streamlit app
keyword_app.py          BM25 baseline app
src/rag_assistant/      ingestion, chunking, index, retrieval, generation, privacy
  grounding/            sentence checks, thresholds and retry policy
src/keyword_assistant/  baseline pipeline
eval/                   question set, blind protocol, judges, statistics
results/                measurements
docs/                   design decisions, network access, manual UI checklist
tests/                  unit and integration tests
```

Comments that mention "PRD" refer to the project's internal specification, which isn't included here.
[docs/DECISIONS.md](docs/DECISIONS.md) records the main design choices.

## License

The code is under the [MIT license](LICENSE). The evaluation corpus in `eval/corpus/` comes from the uv documentation by
Astral and keeps its own MIT and Apache 2.0 licenses.
