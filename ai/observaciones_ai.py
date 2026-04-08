from typing import List
from core.entities import ClassifiedElement


class ObservacionesAI:
    def generate(self, elements: List[ClassifiedElement], ai_observations: List[str]) -> List[str]:
        observations = list(ai_observations)

        unknown_count = sum(1 for e in elements if e.element_type == "desconocido")
        if unknown_count:
            observations.append(
                f"Se mantienen {unknown_count} elementos sin clasificación definitiva."
            )

        low_geom = sum(1 for e in elements if (e.length == 0.0 and e.area == 0.0))
        if low_geom:
            observations.append(
                f"Se detectaron {low_geom} elementos sin geometría útil para metrado."
            )

        return observations