# DocChat: GitHub Models Integration Guide

## Overview

DocChat has been updated to use **GitHub Models API** (free, OpenAI-compatible) instead of IBM WatsonX for all LLM operations. This replaces the requirement for IBM Cloud credentials with a simple GitHub Personal Access Token.

**Key Benefits:**

- ✅ **Free**: No cost for API calls
- ✅ **No Complex Setup**: Just need a GitHub token
- ✅ **Same Interface**: Uses the familiar OpenAI SDK
- ✅ **Same Quality**: Access to gpt-4o, gpt-4o-mini, and open-source models

---

## What Changed

### 1. Configuration (`config/settings.py`)

**Before:**

```python
OPENAI_API_KEY: str  # Required at startup
```

**After:**

```python
GITHUB_TOKEN: str  # GitHub Personal Access Token instead
```

The settings now require `GITHUB_TOKEN` instead of `OPENAI_API_KEY`.

---

### 2. Research Agent (`agents/research_agent.py`)

**Before:** Used IBM WatsonX `ModelInference`

```python
from ibm_watsonx_ai.foundation_models import ModelInference
credentials = Credentials(url="https://us-south.ml.cloud.ibm.com")
self.model = ModelInference(model_id="meta-llama/llama-3-2-90b-vision-instruct", ...)
response = self.model.chat(messages=[...])
```

**After:** Uses OpenAI-compatible GitHub Models API

```python
from openai import OpenAI
self.client = OpenAI(
    base_url="https://models.inference.ai.azure.com",
    api_key=settings.GITHUB_TOKEN
)
self.model_id = "gpt-4o-mini"
response = self.client.chat.completions.create(model=self.model_id, messages=[...])
```

**Changes:**

- Removed IBM WatsonX imports and Credentials setup
- Uses OpenAI SDK with GitHub Models endpoint
- Uses `gpt-4o-mini` for speed/cost balance (can be changed to `gpt-4o`, `Llama-3.1-70B-Instruct`, etc.)
- API call response structure changed from dict-style (`response['choices'][0]`) to object-style (`response.choices[0]`)

---

### 3. Verification Agent (`agents/verification_agent.py`)

**Before:** Used IBM WatsonX `ModelInference` with Granite model

```python
from ibm_watsonx_ai.foundation_models import ModelInference
self.model = ModelInference(model_id="ibm/granite-4-h-small", ...)
response = self.model.chat(messages=[...])
```

**After:** Uses GitHub Models API

```python
from openai import OpenAI
self.client = OpenAI(
    base_url="https://models.inference.ai.azure.com",
    api_key=settings.GITHUB_TOKEN
)
self.model_id = "gpt-4o-mini"
response = self.client.chat.completions.create(model=self.model_id, messages=[...])
```

**Changes:**

- Removed IBM imports and Credentials
- Uses OpenAI SDK with GitHub Models endpoint
- Uses `gpt-4o-mini` for verification
- Updated response parsing to use object-style access

---

### 4. Relevance Checker (`agents/relevance_checker.py`)

**Before:** Used IBM WatsonX Granite model for classification

```python
from ibm_watsonx_ai.foundation_models import ModelInference
self.model = ModelInference(model_id="ibm/granite-3-3-8b-instruct", ...)
response = self.model.chat(messages=[...])
```

**After:** Uses GitHub Models API

```python
from openai import OpenAI
self.client = OpenAI(
    base_url="https://models.inference.ai.azure.com",
    api_key=settings.GITHUB_TOKEN
)
self.model_id = "gpt-4o-mini"
response = self.client.chat.completions.create(model=self.model_id, messages=[...])
```

**Changes:**

- Removed IBM WatsonX dependencies
- Uses OpenAI SDK with GitHub endpoints
- Updated response parsing to use object-style access

---

## How to Set Up

### Step 1: Create GitHub Personal Access Token

1. Go to: [https://github.com/settings/tokens](https://github.com/settings/tokens)
2. Click "Generate new token (classic)"
3. Name it: `DocChat`
4. Select any scope (default is fine)
5. Click "Generate token"
6. Copy the token (starts with `ghp_`)

### Step 2: Add Token to Environment

Create a `.env` file in your project root:

```bash
GITHUB_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

Replace `ghp_xxx...` with your actual token.

### Step 3: Install Dependencies

```bash
pip install openai
```

(OpenAI SDK is already in requirements.txt, but ensure it's installed)

### Step 4: Run DocChat

```bash
python app.py
```

The app will automatically use GitHub Models for all LLM operations.

---

## Available Models

All these models are free through GitHub:

| Model                    | Speed  | Quality   | Use Case                                     |
| ------------------------ | ------ | --------- | -------------------------------------------- |
| `gpt-4o`                 | Medium | Excellent | Best overall, recommended for critical tasks |
| `gpt-4o-mini`            | Fast   | Good      | Default (document Q&A)                       |
| `Llama-3.1-70B-Instruct` | Medium | Very Good | Open source alternative                      |
| `Llama-3.1-8B-Instruct`  | Fast   | Good      | Resource-constrained environments            |

To use a different model, edit agent files:

```python
# In research_agent.py, verification_agent.py, or relevance_checker.py
self.model_id = "gpt-4o"  # or another model
```

---

## API Response Structure Difference

### IBM WatsonX (Old)

```python
response = self.model.chat(messages=[...])
llm_response = response['choices'][0]['message']['content']  # Dict-style access
```

### GitHub Models (New)

```python
response = self.client.chat.completions.create(model=..., messages=[...])
llm_response = response.choices[0].message.content  # Object-style access
```

This change is automatically handled in all three agent files.

---

## Troubleshooting

### "GITHUB_TOKEN not set"

- Ensure `.env` file exists in project root with `GITHUB_TOKEN=ghp_...`
- Restart Python/Jupyter kernel after creating/updating `.env`
- On Kaggle: Use Secrets instead of `.env` (See Kaggle section below)

### "401 Unauthorized"

- Double-check your GitHub token is correct
- Token should start with `ghp_`
- Generate a new token if unsure

### "Model not found"

- GitHub Models use exact model names (case-sensitive)
- Valid names: `gpt-4o`, `gpt-4o-mini`, `Llama-3.1-70B-Instruct`, `Llama-3.1-8B-Instruct`
- Check https://github.com/marketplace/models for available models

### Slow Response or Timeouts

- GitHub Models API can be rate-limited
- Try a faster model: `gpt-4o-mini` or `Llama-3.1-8B-Instruct`
- Add a small delay between calls if needed

---

## Using on Kaggle

### Step 1: Add Secret

1. Click **Settings** in your Kaggle notebook
2. Under **Secrets**, add:
   - Name: `GITHUB_TOKEN`
   - Value: Your GitHub personal access token

### Step 2: Load Secret in Notebook

```python
import os
from kaggle_secrets import UserSecretsClient

github_token = UserSecretsClient().get_secret("GITHUB_TOKEN")
os.environ["GITHUB_TOKEN"] = github_token
```

### Step 3: Run DocChat

```bash
python app.py
```

---

## Cost Comparison

| Provider             | Cost                      | Setup Time                     |
| -------------------- | ------------------------- | ------------------------------ |
| **GitHub Models** ✅ | FREE                      | 2 minutes                      |
| OpenAI API           | $0.003-0.03 per 1K tokens | 10 minutes (needs credit card) |
| IBM WatsonX          | Free trial + charges      | 20 minutes (IBM Cloud account) |

---

## Code Summary

### Files Modified

1. **config/settings.py** - Changed `OPENAI_API_KEY` → `GITHUB_TOKEN`
2. **agents/research_agent.py** - IBM WatsonX ➜ GitHub Models OpenAI client
3. **agents/verification_agent.py** - IBM WatsonX ➜ GitHub Models OpenAI client
4. **agents/relevance_checker.py** - IBM WatsonX ➜ GitHub Models OpenAI client

### Key Pattern (Used in All Three Agents)

```python
# All agents now follow this pattern

from openai import OpenAI
from config.settings import settings

class SomeAgent:
    def __init__(self):
        self.client = OpenAI(
            base_url="https://models.inference.ai.azure.com",
            api_key=settings.GITHUB_TOKEN  # Uses GitHub token
        )
        self.model_id = "gpt-4o-mini"  # Free model

    def some_method(self):
        response = self.client.chat.completions.create(
            model=self.model_id,
            messages=[...],
            temperature=0.3,
            max_tokens=500
        )
        result = response.choices[0].message.content
```

---

## Migration from WatsonX

If you need to switch back to IBM WatsonX:

1. Revert the four modified files from git history
2. Update `config/settings.py` to require IBM credentials
3. Set IBM environment variables instead of `GITHUB_TOKEN`

---

## Next Steps

1. Create `.env` file with your `GITHUB_TOKEN`
2. Run the app: `python app.py`
3. Open browser to `http://127.0.0.1:5000`
4. Upload documents and test!

For support, refer to:

- GitHub Models: https://github.com/marketplace/models
- OpenAI SDK: https://platform.openai.com/docs/api-reference
