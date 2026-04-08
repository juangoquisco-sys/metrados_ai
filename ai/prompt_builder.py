import json
from ai.schemas import PlanSummary


class PromptBuilder:
    def build_plan_interpretation_prompt(self, summary: PlanSummary) -> str:
        payload = {
            "project_name": summary.project_name,
            "source_file": summary.source_file,
            "layers_detected": summary.layers_detected[:100],
            "texts_detected": summary.texts_detected[:100],
            "element_samples": summary.element_samples[:100],
            "pdf_clues": summary.pdf_clues[:50],
        }

        prompt = f"""
Eres un asistente técnico especialista en metrados de edificaciones.

Analiza el siguiente resumen de plano CAD/PDF y devuelve una interpretación técnica
en formato JSON válido.

Debes identificar:
- tipo sugerido del elemento (muro, columna, viga, losa, zapata, sobrecimiento, piso, tarrajeo, desconocido)
- partida sugerida
- confianza entre 0 y 1
- altura probable si se puede inferir
- espesor probable si se puede inferir
- observaciones técnicas

Responde SOLO JSON con esta estructura:

{{
  "interpreted_elements": [
    {{
      "source_layer": "ARQ_MUROS",
      "suggested_type": "muro",
      "suggested_partida": "MURO DE LADRILLO",
      "confidence": 0.92,
      "probable_height": 2.60,
      "probable_width": null,
      "probable_thickness": 0.15,
      "notes": ["texto 'e=0.15' detectado"]
    }}
  ],
  "observations": [
    "Se detectaron posibles alturas desde cortes."
  ]
}}

Resumen técnico:
{json.dumps(payload, ensure_ascii=False, indent=2)}
"""
        return prompt.strip()