# HW3 Q1: RAG, LoRA Fine-Tuning, and an MCP Server

This repository contains our solution to HW3 Question 1. It gives hands-on experience with open-source Large Language Models through three techniques:

1. **Retrieval-Augmented Generation (RAG)**: grounding a chat model's answers in an external knowledge base.
2. **Parameter-efficient fine-tuning (LoRA)**: adapting a small chat model to a domain-specific dataset.
3. **Model Context Protocol (MCP)**: a Python MCP server exposing weather tools to an LLM client.

**Team members:** <Name 1>, <Name 2>, <Name 3>, <Name 4>
**Course:** <Course name / number>

---

## Repository Structure

```
llm-assignment-hw3/
├── README.md
├── .gitignore
├── part1_rag/
│   ├── rag_pipeline.ipynb
│   └── data/knowledge_base/
│       ├── company.txt
│       └── policies.txt
├── part2_finetuning/
│   ├── lora_finetuning.ipynb
│   └── data/
├── part3_mcp/
│   ├── weather_server.py
│   ├── mcp_client.py
│   ├── requirements.txt
│   └── screenshots/
│       ├── demo.png
│       └── inspector.png
└── report/
    ├── rag_pipeline.pdf
    └── lora_finetuning.pdf
```

---

## Models and Tools Used

| Part | Component | Choice |
|---|---|---|
| 1 (RAG) | Chat model | `Qwen/Qwen2.5-1.5B-Instruct` |
| 1 (RAG) | Embedding model | `sentence-transformers/all-MiniLM-L6-v2` |
| 1 (RAG) | Vector index | FAISS (`IndexFlatIP`, cosine similarity on normalized vectors) |
| 2 (LoRA) | Base model | `Qwen/Qwen2.5-0.5B-Instruct` |
| 2 (LoRA) | Method | LoRA via Hugging Face PEFT |
| 2 (LoRA) | Dataset | `medalpaca/medical_meadow_medical_flashcards` (1,000-example subset) |
| 3 (MCP) | Server | Python MCP SDK (`FastMCP`), stdio transport |
| 3 (MCP) | Data source | [Open-Meteo](https://open-meteo.com/) geocoding and forecast APIs (no API key) |
| 3 (MCP) | Test LLM | Google Gemini (`gemini-2.5-flash`) via Google AI Studio |

---

## Part 1: RAG Pipeline

**Notebook:** `part1_rag/rag_pipeline.ipynb`

**Knowledge base:** <Describe your documents, e.g., a fictional company's product and policy documents>. We chose content the base model cannot know, so the effect of retrieval is clearly visible.

**Pipeline:**
1. Load `.txt` files and split them into overlapping chunks (500 characters, 100 overlap).
2. Embed each chunk with `all-MiniLM-L6-v2`.
3. Store the embeddings in a FAISS index.
4. For each question, retrieve the top-k chunks (k = 3).
5. Insert the chunks into the prompt and generate an answer with Qwen2.5-1.5B-Instruct.
6. Compare answers **with** and **without** RAG, and print the retrieved sources.

**Key observations:** <Summarize where RAG helped, where it failed, and how chunk size and k affected results.>

## Part 2: LoRA Fine-Tuning

**Notebook:** `part2_finetuning/lora_finetuning.ipynb`

**Setup:**
- LoRA config: `r=16`, `lora_alpha=32`, `lora_dropout=0.05`, target modules `q_proj`, `k_proj`, `v_proj`, `o_proj`
- Training: 2 epochs, learning rate 2e-4, effective batch size 16, 1,000 examples (90% train, 10% eval)
- Trainable parameters: <fill in from `print_trainable_parameters()`>

**Results:**

| Metric | Before | After |
|---|---|---|
| Eval loss | <value> | <value> |

The notebook also shows the training loss curve and before/after answers on held-out questions.

**Key observations:** <Summarize how the answers changed and the limits of a small dataset.>

## Part 3: MCP Server

**Files:** `part3_mcp/weather_server.py`, `part3_mcp/mcp_client.py`

The server exposes three tools:

| Tool | Description | Source |
|---|---|---|
| `get_current_weather(city)` | Current temperature, humidity, wind, and conditions | Open-Meteo API |
| `get_forecast(city, days)` | Daily min/max temperature and precipitation (1 to 7 days) | Open-Meteo API |
| `convert_temperature(value, from_unit, to_unit)` | Converts between Celsius, Fahrenheit, and Kelvin | Local utility |

`mcp_client.py` connects Gemini to the server, so the model decides when to call the tools.

**Screenshots:** `part3_mcp/screenshots/demo.png` (Gemini calling the tools) and `inspector.png` (MCP Inspector).

---

## How to Run

### Parts 1 and 2 (Google Colab, T4 GPU)

1. Open [Google Colab](https://colab.research.google.com/) and choose **File, Upload notebook**.
2. Set **Runtime, Change runtime type, T4 GPU**.
3. For Part 1, the first cell clones this repo so the `data/knowledge_base` folder is available.
4. Choose **Runtime, Run all**.

### Part 3 (local machine)

```bash
cd part3_mcp
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
echo "GEMINI_API_KEY=your_key_here" > .env   # get a free key at aistudio.google.com
```

Test the server with the MCP Inspector (requires Node.js):

```bash
npx @modelcontextprotocol/inspector python weather_server.py
```

Run the full demo with Gemini:

```bash
python mcp_client.py
```

> The `.env` file is git-ignored. Never commit API keys.

---

## Resources Used

**Documentation and libraries**
- Hugging Face Transformers: https://huggingface.co/docs/transformers
- Hugging Face PEFT (LoRA): https://huggingface.co/docs/peft
- Hugging Face Datasets: https://huggingface.co/docs/datasets
- Sentence-Transformers: https://www.sbert.net/
- FAISS: https://github.com/facebookresearch/faiss
- Model Context Protocol docs: https://modelcontextprotocol.io/
- MCP Python SDK: https://github.com/modelcontextprotocol/python-sdk
- Open-Meteo API docs: https://open-meteo.com/en/docs
- Google AI Studio / Gemini API: https://ai.google.dev/

**Models and datasets**
- Qwen2.5 models: https://huggingface.co/Qwen
- all-MiniLM-L6-v2: https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2
- medalpaca/medical_meadow_medical_flashcards: https://huggingface.co/datasets/medalpaca/medical_meadow_medical_flashcards

**Papers**
- Lewis et al., *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks* (2020)
- Hu et al., *LoRA: Low-Rank Adaptation of Large Language Models* (2021)

**LLM assistance**
- Claude (Anthropic) was used for step-by-step guidance, code scaffolding, and setup help. All code was run, tested, and reviewed by the team.

**People**
- <Teammates / TAs / classmates who helped>