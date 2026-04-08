import json
from collections import defaultdict
from typing import Dict, List


class MetradoEngine:
    def __init__(self, partidas_file: str):
        with open(partidas_file, "r", encoding="utf-8") as f:
            partidas = json.load(f)

        self.partidas_master = partidas
        self.orden = {
            item["descripcion"]: idx
            for idx, item in enumerate(self.partidas_master)
        }
        self.meta = {
            item["descripcion"]: item
            for item in self.partidas_master
        }

    def consolidate(self, rule_results: List[dict]) -> List[dict]:
        grouped: Dict[str, dict] = defaultdict(lambda: {"unidad": "", "cantidad": 0.0})

        for item in rule_results:
            partida = item["partida"]
            grouped[partida]["unidad"] = item["unidad"]
            grouped[partida]["cantidad"] += float(item["cantidad"])

        consolidated = []
        for partida, data in grouped.items():
            meta = self.meta.get(partida, {})
            consolidated.append(
                {
                    "codigo": meta.get("codigo", ""),
                    "partida": partida,
                    "unidad": data["unidad"],
                    "cantidad": round(data["cantidad"], 2),
                    "categoria": meta.get("categoria", ""),
                }
            )

        consolidated.sort(key=lambda row: (self.orden.get(row["partida"], 10**9), row["partida"]))
        return consolidated
