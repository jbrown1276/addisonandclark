import anthropic
import os


MODEL = "claude-sonnet-4-6"


class BaseAgent:
    """Base class for all marketing team agents."""

    def __init__(self, name: str, persona: str, model: str = MODEL):
        self.name = name
        self.persona = persona
        self.model = model
        self._client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    def call(self, user_message: str, max_tokens: int = 4096) -> str:
        """Send a message to Claude and return the text response."""
        response = self._client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            system=self.persona,
            messages=[{"role": "user", "content": user_message}],
        )
        return response.content[0].text

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} name={self.name!r}>"
