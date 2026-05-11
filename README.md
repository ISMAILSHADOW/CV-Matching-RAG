# Candidate Search RAG System

This repository contains a containerized Retrieval-Augmented Generation (RAG) system built with FastAPI, ChromaDB, and the Groq API. It ingests raw, unstructured CVs (PDFs) and allows users to query them via a web interface.

## Prerequisites
* Docker and Docker Compose installed on your system.
* A free [Groq API Key](https://console.groq.com/keys) or [Gemini Api Key](https://aistudio.google.com/api-keys) (required for the LLM inference).

## Installation & Deployment

This project utilizes a multi-step Docker deployment. The `docker-compose` command will automatically run the ingestion script to build the vector database from the raw PDFs before launching the FastAPI web server.

### Step 1: Add Raw Data
Ensure your raw unstructured CVs (`.pdf` files) are placed inside the `data/raw/` directory.
*(Note: A sample set of CVs should already be included in this repository).*

### Step 2: Environment Variables
Create a `.env` file in the root directory of the project. Add your API keys with exactly this formatting (no quotes):
```yaml
GROQ_API_KEY=gsk_your_actual_api_key_here
GEMINI_API_KEY=AIza_your_actual_api_key_here
```
### Step 3: Build and Run the Container
Open your terminal in the root directory of the project and execute:
```bash
docker-compose up --build
```

**What this command does:**
1. Builds the Python 3.11 environment and installs dependencies.
2. Executes `scripts/build_database.py` to parse the PDFs, chunk the text, and generate the embeddings using `intfloat/multilingual-e5-base`. The database is saved to `data/vector_db/`.
3. Launches the FastAPI application via Uvicorn.

### Step 4: Access the Interface
Once the terminal indicates the application is running, open your web browser and navigate to:

**http://localhost:8000**

You can now use the interface to query the ingested CV database.

## Evaluation & Error Analysis (Phase 4)

In accordance with the project requirements to keep the printed technical report concise, all detailed empirical evaluations and system logs have been documented and hosted within the evaluation/ directory of this repository.

This directory contains:
* **`system_execution.log`**: Full system execution logs demonstrating the Docker build process, successful database initialization, and server deployment.
* **`chunking_sample.md`**: A practical breakdown of our `140-word / 30-word overlap` chunking strategy, showcasing the Arabic NLP normalization process using `camel_tools`.
* **`error_analysis.md`**: An in-depth architectural analysis of three specific retrieval edge-cases encountered during testing (Cross-Lingual Bias, Deductive Hallucination, and Dense vs. Boolean Retrieval Limitations).
