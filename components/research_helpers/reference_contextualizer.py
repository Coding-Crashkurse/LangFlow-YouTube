from __future__ import annotations

from langflow.custom import Component
from langflow.io import DropdownInput, MultilineInput, Output, StrInput
from langflow.schema import Data, Message


class ReferenceContextualizer(Component):
    """Bundle research claims with structured references for downstream chains."""

    display_name = "Reference Contextualizer"
    description = "Normalizes raw references and surfaces a cite-ready message."
    icon = "square-library"
    name = "ReferenceContextualizer"
    group_outputs = True

    inputs = [
        StrInput(
            name="claim",
            display_name="Research Claim",
            info="Sentence that should be backed by evidence.",
            value="Transformer-based agents speed up curriculum design.",
        ),
        MultilineInput(
            name="sources",
            display_name="Raw Sources",
            info="Add one reference per line. URLs, DOIs, or short notes all work.",
        ),
        DropdownInput(
            name="style",
            display_name="Citation Style",
            options=["APA", "MLA", "Chicago"],
            value="APA",
        ),
    ]

    outputs = [
        Output(
            name="reference_packet",
            display_name="Reference Packet",
            method="build_packet",
            info="Structured payload for custom logic or storage.",
        ),
        Output(
            name="citation_message",
            display_name="Citation Message",
            method="build_citation_message",
            info="Readable string you can feed into chat chains.",
        ),
    ]

    def _build_payload(self) -> dict:
        rows = []
        for idx, raw_line in enumerate((self.sources or "").splitlines(), start=1):
            line = raw_line.strip().lstrip("-*")
            if not line:
                continue
            rows.append(
                {
                    "key": f"ref_{idx}",
                    "raw": line,
                    "citation_style": self.style or "APA",
                }
            )
        return {
            "claim": self.claim.strip(),
            "style": self.style or "APA",
            "references": rows,
            "reference_count": len(rows),
        }

    def build_packet(self) -> Data:
        payload = self._build_payload()
        self.ctx["reference_payload"] = payload
        status_suffix = "s" if payload["reference_count"] != 1 else ""
        self.status = f"Normalized {payload['reference_count']} reference{status_suffix}."
        return Data(data=payload, text=self.claim)

    def build_citation_message(self) -> Message:
        payload = self.ctx.get("reference_payload") or self._build_payload()
        refs = payload.get("references", [])
        if not refs:
            text = f"Claim: {payload.get('claim') or 'No claim provided.'}\n(No references available)"
        else:
            entries = "\n".join(
                f"[{row['key']}] {row['raw']}" for row in refs
            )
            text = (
                f"Claim ({payload['style']} style): {payload['claim']}\n"
                f"References:\n{entries}"
            )
        return Message(text=text, sender=self.display_name)
