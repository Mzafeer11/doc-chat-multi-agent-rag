# DocChat Multi-Agent RAG (GitHub Models Edition)

This repository contains my portfolio version of DocChat, a multi-agent Retrieval-Augmented Generation application for asking questions over uploaded documents.

Attribution
- This project was learned from an IBM Skills Network course project and then adapted by me with additional implementation changes for deployment and provider integration.
- My version focuses on running with GitHub Models and improving cloud runtime behavior.

## What this app does

- Upload documents in PDF, DOCX, TXT, and MD formats
- Build a hybrid retriever (BM25 + vector search)
- Run a LangGraph workflow with 3 stages:
  - Relevance checker
  - Research answer generation
  - Verification report
- Return both:
  - Draft answer
  - Verification summary

## Key improvements in this version

- GitHub Models integration for agent calls
- Better runtime handling for hosted environments
- Example/document path handling improvements
- Chunking and embedding request-size fixes for large documents
- Clearer provider error messages for permission and auth issues

## Project structure

- app.py: Gradio app entrypoint
- agents/: LangGraph workflow and agent logic
- retriever/: Hybrid retriever builder
- document_processor/: Parsing, chunking, and caching
- config/: Settings and constants
- utils/: Logging utilities

## Requirements

- Python 3.11 or newer
- A GitHub token in environment variable GITHUB_TOKEN

Install dependencies:

pip install -r requirements.txt

Run locally:

python app.py

## Kaggle setup

### Step 1: Add secret in Kaggle

In Kaggle notebook Settings, add a secret:
- Name: GITHUB_TOKEN
- Value: your GitHub token

### Step 2: Run this notebook cell

```python
import os
import shutil

# Set GitHub Models token from Kaggle secret
# First, get the token from Kaggle secrets
from kaggle_secrets import UserSecretsClient

try:
    github_token = UserSecretsClient().get_secret("GITHUB_TOKEN")
    os.environ["GITHUB_TOKEN"] = github_token
    print("✅ GitHub token loaded from Kaggle Secrets")
except Exception as e:
    print(f"⚠️  Warning: Could not load GitHub token: {e}")
    print("   Add GITHUB_TOKEN to Kaggle Secrets in Settings")

# Copy project to working directory
src = "/kaggle/input/datasets/muhammadxafeer/doc-chat/docchat"
dst = "/kaggle/working/docchat"

if os.path.exists(dst):
    shutil.rmtree(dst)
shutil.copytree(src, dst)

%cd /kaggle/working/docchat

# Install dependencies
#!pip -q install -r requirements.txt

# Run app with GitHub token available
!python app.py
```

### Step 3: Open the app

- Use the public Gradio share link in Kaggle output
- The localhost URL is not reachable from your machine when running on Kaggle VMs

## Notes

- This repository intentionally excludes course handout content file named DocChat Instructions.md.
- Do not commit secrets or tokens to source code.
