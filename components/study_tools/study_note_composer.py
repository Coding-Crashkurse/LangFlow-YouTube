from __future__ import annotations

from datetime import datetime
from textwrap import dedent

from langflow.custom import Component
from langflow.io import DropdownInput, MessageTextInput, MultilineInput, Output, StrInput
from langflow.schema import Message


tone_examples = {
    "concise": "Key facts only",
    "inspiring": "Motivate the student to explore further",
    "critical": "Challenge assumptions and highlight gaps",
}


class StudyNoteComposer(Component):
    """Compose a structured study note that other Langflow nodes can reuse."""

    display_name = "Study Note Composer"
    description = "Transforms an initial idea into a structured brief for LLM prompts."
    icon = "notebook-pen"
    name = "StudyNoteComposer"

    inputs = [
        MessageTextInput(
            name="prompt",
            display_name="Prompt or Question",
            info="Provide the initial thought you want to expand into a note.",
        ),
        MultilineInput(
            name="context",
            display_name="Supporting Context",
            info="Paste any prior research that should influence the final note.",
        ),
        StrInput(
            name="learning_goal",
            display_name="Learning Goal",
            info="Describe what the student should be able to explain after reading the note.",
            value="Explain the central concept in plain language.",
        ),
        DropdownInput(
            name="tone",
            display_name="Tone",
            options=list(tone_examples.keys()),
            value="concise",
            info="Controls how the note is framed for downstream models.",
        ),
    ]

    outputs = [
        Output(
            name="study_note",
            display_name="Study Note",
            method="build_note",
            info="Well-structured message text that can feed LLM components.",
        )
    ]

    def build_note(self) -> Message:
        prompt = (self.prompt or "").strip()
        context = (self.context or "").strip()
        goal = (self.learning_goal or "").strip()
        tone = (self.tone or "concise").lower()
        tone_note = tone_examples.get(tone, "Focus on clarity.")

        timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")

        note_sections = [
            f"# Study Brief ({tone.title()} tone)\nGenerated: {timestamp}\n",
            f"## Core Prompt\n{prompt or 'No prompt supplied.'}\n",
            f"## Learning Outcome\n{goal or 'Clarify key insight for upcoming seminar.'}\n",
        ]

        if context:
            note_sections.append(f"## Context to Preserve\n{context}\n")

        note_sections.append(
            dedent(
                f"""
                ## Delivery Guidance
                - Style: {tone_note}
                - Audience: Graduate-level research seminar
                - Next Step: Use this brief as the system message before calling your favorite LLM.
                """
            ).strip()
        )

        note_text = "\n\n".join(note_sections)
        self.status = f"Study note ready with {len(note_text.split())} words."
        return Message(text=note_text, sender=self.display_name)
