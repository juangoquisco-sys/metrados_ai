from pathlib import Path
import json
from datetime import datetime

from app.config import (
    OUTPUT_METRADOS_DIR,
    OUTPUT_DEBUG_DIR,
    LAYER_MAP_FILE,
    RULES_FILE,
    PLANTILLA_EXCEL,
    LLM_MODE,
    LLM_MODEL_NAME,
)
from adapters.file_loader import normalize_input_file
from core.cad_reader import CadReader
from core.pdf_reader import PdfReader
from core.classifier import Classifier
from core.rules_engine import RulesEngine
from core.metrado_engine import MetradoEngine
from core.validator import Validator
from core.excel_writer import ExcelWriter

from ai.plan_interpreter import PlanInterpreter
from ai.observaciones_ai import ObservacionesAI


def run_pipeline(plano_path: str, pdf_path: str | None = None, excel_modelo_path: str | None = None):
    plano_normalizado = normalize_input_file(plano_path)

    cad_reader = CadReader(plano_normalizado)
    cad_data = cad_reader.read()

    pdf_data = None
    if pdf_path:
        pdf_reader = PdfReader(pdf_path)
        pdf_data = pdf_reader.read()

    # IA: resumen + interpretación
    interpreter = PlanInterpreter(llm_mode=LLM_MODE, model_name=LLM_MODEL_NAME)
    plan_summary = interpreter.build_summary(plano_normalizado, cad_data, pdf_data)
    ai_result = interpreter.interpret(plan_summary)

    classifier = Classifier(str(LAYER_MAP_FILE))
    elements = classifier.classify(cad_data, pdf_data, ai_result=ai_result)

    validator = Validator()
    validation_observations = validator.validate(elements, cad_data, pdf_data)

    rules_engine = RulesEngine(str(RULES_FILE))
    rule_results, rule_observations = rules_engine.apply(elements)

    metrado_engine = MetradoEngine()
    consolidated = metrado_engine.consolidate(rule_results)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = OUTPUT_METRADOS_DIR / f"{Path(plano_normalizado).stem}_metrado_{timestamp}.xlsx"
    debug_file = OUTPUT_DEBUG_DIR / f"{Path(plano_normalizado).stem}_metrado_{timestamp}.json"

    template_to_use = excel_modelo_path if excel_modelo_path else str(PLANTILLA_EXCEL)

    obs_ai = ObservacionesAI()
    final_observations = obs_ai.generate(
        elements,
        ai_result.observations + validation_observations + rule_observations
    )

    writer = ExcelWriter(template_to_use)
    writer.write(
        output_path=str(output_file),
        consolidated_data=consolidated,
        observations=final_observations
    )

    debug_payload = {
        "summary": {
            "source_file": plan_summary.source_file,
            "layers_detected": plan_summary.layers_detected,
            "texts_detected": plan_summary.texts_detected[:50],
            "element_samples": plan_summary.element_samples[:50],
            "pdf_clues": plan_summary.pdf_clues[:10],
        },
        "ai_result": ai_result.raw_response,
        "elements": [
            {
                "source_layer": e.source_layer,
                "element_type": e.element_type,
                "geometry_type": e.geometry_type,
                "length": e.length,
                "area": e.area,
                "height": e.height,
                "thickness": e.thickness,
                "source_notes": e.source_notes,
            }
            for e in elements
        ],
        "rule_results": rule_results,
        "consolidated": consolidated,
        "observations": final_observations,
        "llm_mode": LLM_MODE,
        "llm_model_name": LLM_MODEL_NAME,
    }

    with open(debug_file, "w", encoding="utf-8") as f:
        json.dump(debug_payload, f, ensure_ascii=False, indent=2)

    return {
        "excel_salida": str(output_file),
        "debug_json": str(debug_file),
        "observaciones_count": len(final_observations),
        "elementos_count": len(elements),
        "partidas_count": len(consolidated),
        "llm_mode": LLM_MODE,
    }