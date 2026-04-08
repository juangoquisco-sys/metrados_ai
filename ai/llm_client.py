import json
import re
from typing import Dict, Any


class LLMClient:
    def __init__(self, mode: str = "heuristic", model_name: str = "qwen2.5:7b"):
        self.mode = mode
        self.model_name = model_name

    def ask_json(self, prompt: str, context: Dict[str, Any] | None = None) -> Dict[str, Any]:
        if self.mode == "mock":
            return self._mock_response(context or {})
        elif self.mode == "heuristic":
            return self._heuristic_response(context or {})
        elif self.mode == "ollama":
            return self._ollama_response(prompt)
        else:
            raise ValueError(f"Modo LLM no soportado: {self.mode}")

    def _mock_response(self, context: Dict[str, Any]) -> Dict[str, Any]:
        layers = context.get("layers_detected", [])
        interpreted = []

        for layer in layers[:10]:
            interpreted.append({
                "source_layer": layer,
                "suggested_type": "desconocido",
                "suggested_partida": "REVISAR",
                "confidence": 0.50,
                "probable_height": None,
                "probable_width": None,
                "probable_thickness": None,
                "notes": ["respuesta mock"]
            })

        return {
            "interpreted_elements": interpreted,
            "observations": ["Respuesta simulada en modo mock."]
        }

    def _heuristic_response(self, context: Dict[str, Any]) -> Dict[str, Any]:
        layers = context.get("layers_detected", [])
        texts = context.get("texts_detected", [])
        interpreted = []
        observations = []

        all_text = " | ".join(texts).lower()

        probable_height = self._extract_height(all_text)
        probable_thickness = self._extract_thickness(all_text)

        for layer in layers:
            low = layer.lower()

            if "muro" in low:
                suggested_type = "muro"
                suggested_partida = "MURO DE LADRILLO"
                conf = 0.90
            elif "col" in low:
                suggested_type = "columna"
                suggested_partida = "CONCRETO EN COLUMNA"
                conf = 0.90
            elif "vig" in low:
                suggested_type = "viga"
                suggested_partida = "CONCRETO EN VIGA"
                conf = 0.88
            elif "losa" in low:
                suggested_type = "losa"
                suggested_partida = "CONCRETO EN LOSA"
                conf = 0.87
            elif "zapata" in low:
                suggested_type = "zapata"
                suggested_partida = "CONCRETO EN ZAPATA"
                conf = 0.87
            elif "sobre" in low:
                suggested_type = "sobrecimiento"
                suggested_partida = "CONCRETO EN SOBRECIMIENTO"
                conf = 0.88
            elif "piso" in low:
                suggested_type = "piso"
                suggested_partida = "PISO"
                conf = 0.85
            elif "tarraje" in low:
                suggested_type = "tarrajeo"
                suggested_partida = "TARRAJEO"
                conf = 0.84
            else:
                suggested_type = "desconocido"
                suggested_partida = "REVISAR"
                conf = 0.40

            notes = []
            if probable_height is not None:
                notes.append(f"altura probable detectada: {probable_height}")
            if probable_thickness is not None:
                notes.append(f"espesor probable detectado: {probable_thickness}")

            interpreted.append({
                "source_layer": layer,
                "suggested_type": suggested_type,
                "suggested_partida": suggested_partida,
                "confidence": conf,
                "probable_height": probable_height,
                "probable_width": None,
                "probable_thickness": probable_thickness,
                "notes": notes
            })

        if probable_height is not None:
            observations.append(f"Se detectó altura probable global: {probable_height} m")
        if probable_thickness is not None:
            observations.append(f"Se detectó espesor probable global: {probable_thickness} m")

        if not observations:
            observations.append("No se detectaron pistas técnicas fuertes en textos.")

        return {
            "interpreted_elements": interpreted,
            "observations": observations
        }

    def _ollama_response(self, prompt: str) -> Dict[str, Any]:
        import urllib.request

        url = "http://localhost:11434/api/generate"
        payload = json.dumps({
            "model": self.model_name,
            "prompt": prompt,
            "stream": False
        }).encode("utf-8")

        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urllib.request.urlopen(req, timeout=120) as resp:
            body = resp.read().decode("utf-8")

        data = json.loads(body)
        raw_text = data.get("response", "").strip()

        try:
            return json.loads(raw_text)
        except json.JSONDecodeError:
            fixed = self._extract_json_block(raw_text)
            if fixed:
                return json.loads(fixed)
            return {
                "interpreted_elements": [],
                "observations": ["La IA respondió, pero no devolvió JSON válido."],
                "raw_text": raw_text
            }

    def _extract_height(self, text: str):
        patterns = [
            r"altura\s*=?\s*(\d+(?:\.\d+)?)",
            r"h\s*=?\s*(\d+(?:\.\d+)?)",
            r"nivel\s*[:=]?\s*(\d+(?:\.\d+)?)",
            r"2\.60|2\.40|2\.80|3\.00"
        ]
        for p in patterns:
            m = re.search(p, text)
            if m:
                val = m.group(1) if m.groups() else m.group(0)
                try:
                    return float(val)
                except ValueError:
                    pass
        return None

    def _extract_thickness(self, text: str):
        patterns = [
            r"e\s*=?\s*(0\.\d+|\d+\.\d+|\d+)",
            r"espesor\s*=?\s*(0\.\d+|\d+\.\d+|\d+)",
            r"0\.15|0\.10|0\.20|0\.25"
        ]
        for p in patterns:
            m = re.search(p, text)
            if m:
                val = m.group(1) if m.groups() else m.group(0)
                try:
                    return float(val)
                except ValueError:
                    pass
        return None

    def _extract_json_block(self, text: str):
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            return text[start:end + 1]
        return None