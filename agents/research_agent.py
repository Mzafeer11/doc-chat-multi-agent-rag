from openai import OpenAI
from typing import Dict, List
from langchain.schema import Document
from config.settings import settings
import json


class ResearchAgent:
    def __init__(self):
        """
        Initialize the research agent with GitHub Models API (free, OpenAI-compatible).
        """
        # Initialize GitHub Models client
        print("Initializing ResearchAgent with GitHub Models API...")
        self.client = OpenAI(
            base_url="https://models.inference.ai.azure.com",
            api_key=settings.GITHUB_TOKEN
        )
        self.model_id = "gpt-4o-mini"  # Free model, good balance of speed/quality
        print(f"ResearchAgent initialized with {self.model_id}")

    def sanitize_response(self, response_text: str) -> str:
        """
        Sanitize the LLM's response by stripping unnecessary whitespace.
        """
        return response_text.strip()

    def generate_prompt(self, question: str, context: str) -> str:
        """
        Generate a structured prompt for the LLM to generate a precise and factual answer.
        """
        prompt = f"""
        You are an AI assistant designed to provide precise and factual answers based on the given context.

        **Instructions:**
        - Answer the following question using only the provided context.
        - Be clear, concise, and factual.
        - Return as much information as you can get from the context.
        
        **Question:** {question}
        **Context:**
        {context}

        **Provide your answer below:**
        """
        return prompt

    def generate(self, question: str, documents: List[Document]) -> Dict:
        """
        Generate an initial answer using the provided documents via GitHub Models.
        """
        print(f"ResearchAgent.generate called with question='{question}' and {len(documents)} documents.")

        # Combine the top document contents into one string
        context = "\n\n".join([doc.page_content for doc in documents])
        print(f"Combined context length: {len(context)} characters.")

        # Create a prompt for the LLM
        prompt = self.generate_prompt(question, context)
        print("Prompt created for the LLM.")

        # Call the GitHub Models API
        try:
            print(f"Sending prompt to GitHub Models ({self.model_id})...")
            response = self.client.chat.completions.create(
                model=self.model_id,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                max_tokens=500
            )
            print("LLM response received.")
        except Exception as e:
            print(f"Error during model inference: {e}")
            err = str(e).lower()
            if "models permission" in err or "unauthorized" in err or "401" in err:
                raise RuntimeError(
                    "GitHub token is missing 'Models' permission. Generate a new token with Models access and update GITHUB_TOKEN in Kaggle Secrets."
                ) from e
            raise RuntimeError("Failed to generate answer due to a model error.") from e

        # Extract and process the LLM's response
        try:
            llm_response = response.choices[0].message.content.strip()
            print(f"Raw LLM response:\n{llm_response}")
        except (IndexError, AttributeError) as e:
            print(f"Unexpected response structure: {e}")
            llm_response = "I cannot answer this question based on the provided documents."

        # Sanitize the response
        draft_answer = self.sanitize_response(llm_response) if llm_response else "I cannot answer this question based on the provided documents."

        print(f"Generated answer: {draft_answer}")

        return {
            "draft_answer": draft_answer,
            "context_used": context
        }
