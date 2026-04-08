from ai.schemas import PlanSummary, InterpretationResult, InterpretedElement
from ai.prompt_builder import PromptBuilder
from ai.llm_client import LLMClient


class PlanInterpreter:
    def __init__(self, llm_mode: str = "heuristic", model_name: str = "qwen2.5:7b"):
        self.prompt_builder = PromptBuilder()
        self.llm_client = LLMClient(mode=llm_mode, model_name=model_name)

    def build_summary(self, plano_path: str, cad_data: dict, pdf_data: dict | None = None) -> PlanSummary:
        layers = sorted({
            *[e.layer for e in cad_data.get("lines", [])],
            *[e.layer for e in cad_data.get("polylines", [])],
            *[e.layer for e in cad_data.get("texts", [])],
        })

        texts = [t.text for t in cad_data.get("texts", [])[:200]]

        samples = []
        for poly in cad_data.get("polylines", [])[:50]:
            samples.append({
                "entity_type": poly.entity_type,
                "layer": poly.layer,
                "length": round(poly.length, 4),
                "area": round(poly.area, 4),
                "closed": poly.closed,
            })

        for line in cad_data.get("lines", [])[:50]:
            samples.append({
                "entity_type": line.entity_type,
                "layer": line.layer,
                "length": round(line.length, 4),
            })

        pdf_clues = []
        if pdf_data:
            for page in pdf_data.get("pages", [])[:10]:
                txt = page.get("text", "").strip().replace("\n", " ")
                if txt:
                    pdf_clues.append(txt[:500])

        return PlanSummary(
            project_name="PROYECTO_METRADOS",
            source_file=plano_path,
            layers_detected=layers,
            texts_detected=texts,
            element_samples=samples,
            pdf_clues=pdf_clues,
        )

    def interpret(self, summary: PlanSummary) -> InterpretationResult:
        prompt = self.prompt_builder.build_plan_interpretation_prompt(summary)

        response = self.llm_client.ask_json(prompt, context={
            "layers_detected": summary.layers_detected,
            "texts_detected": summary.texts_detected,
            "element_samples": summary.element_samples,
            "pdf_clues": summary.pdf_clues,
        })

        interpreted_elements = []
        for item in response.get("interpreted_elements", []):
            interpreted_elements.append(
                InterpretedElement(
                    source_layer=item.get("source_layer", ""),
                    suggested_type=item.get("suggested_type", "desconocido"),
                    suggested_partida=item.get("suggested_partida", "REVISAR"),
                    confidence=float(item.get("confidence", 0.0)),
                    probable_height=item.get("probable_height"),
                    probable_width=item.get("probable_width"),
                    probable_thickness=item.get("probable_thickness"),
                    notes=item.get("notes", []),
                )
            )

        return InterpretationResult(
            interpreted_elements=interpreted_elements,
            observations=response.get("observations", []),
            raw_response=response,
        )