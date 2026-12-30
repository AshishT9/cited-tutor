from pathlib import Path

from google.adk.models import LlmResponse
from google.genai import types

from evals.scripted_model import ScriptedLlm
from src.config.config import Settings

NOTES = Path(__file__).resolve().parent.parent / "notes"
GOOD = "Cloud Run can scale to zero when there is no traffic [deployment-2]."
BAD = "Cloud Run was launched in 2019 [deployment-2]."


def make_settings(**changes):
    return Settings(app_env="test", notes_path=NOTES, **changes)


class DraftingLlm(ScriptedLlm):
    """Search once, then return each draft in turn."""

    drafts: list[str]

    async def generate_content_async(self, llm_request, stream=False):
        if self.step < len(self.calls):
            async for response in super().generate_content_async(llm_request, stream):
                yield response
            return
        self.seen.append(llm_request.model_dump_json(include={"contents"}))
        position = min(self.step - len(self.calls), len(self.drafts) - 1)
        self.step += 1
        part = types.Part(text=self.drafts[position])
        yield LlmResponse(content=types.Content(role="model", parts=[part]))


def drafting(*drafts):
    return DraftingLlm(
        calls=[("search_notes", {"query": "cloud run scale to zero"})], drafts=list(drafts)
    )
