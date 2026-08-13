import os
from typing import Optional


class CloudLLMClient:
    def __init__(self, model: str = "gpt-4o-mini", base_url: Optional[str] = None):
        self.model = model
        self.base_url = base_url or os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.client = None

        if self.api_key:
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)
            except Exception:
                self.client = None

    def generate_email_draft(self, user_query: str, context: str, style: str = "professional") -> str:
        if not self.api_key or self.client is None:
            return (
                "OPENAI_API_KEY is not set.\n"
                "Set it in your shell or environment before using cloud LLM generation.\n"
                f"Query: {user_query}\n\n"
                f"Context preview:\n{context[:1500]}"
            )

        system_prompt = (
            "You are a personal email drafting assistant. "
            "Use the provided context from the user's documents and email history to write a polished reply. "
            "Keep the tone natural, warm, concise, and professional. "
            "Do not invent facts. Only use what the user provided. "
            f"Preferred tone/style: {style}."
        )

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Goal: {user_query}\n\nRelevant context:\n{context}"},
                ],
                temperature=0.7,
            )
            return response.choices[0].message.content.strip()
        except Exception as exc:
            return f"Cloud LLM generation failed: {exc}"
