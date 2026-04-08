import json
from core.entities import ClassifiedElement


class Classifier:
    def __init__(self, layer_map_file: str):
        with open(layer_map_file, "r", encoding="utf-8") as f:
            self.layer_map = json.load(f)

    def classify(self, cad_data: dict, pdf_data: dict | None = None, ai_result=None) -> list[ClassifiedElement]:
        ai_map = {}
        if ai_result:
            for item in ai_result.interpreted_elements:
                ai_map[item.source_layer] = item

        elements = []

        for poly in cad_data.get("polylines", []):
            base_type = self.layer_map.get(poly.layer, "desconocido")
            refined = ai_map.get(poly.layer)

            element_type = refined.suggested_type if refined and refined.confidence >= 0.60 else base_type

            el = ClassifiedElement(
                source_layer=poly.layer,
                element_type=element_type,
                geometry_type="polyline",
                length=poly.length,
                area=poly.area,
                height=refined.probable_height if refined else None,
                thickness=refined.probable_thickness if refined else None,
            )

            if refined:
                el.source_notes.extend(refined.notes)

            elements.append(el)

        for line in cad_data.get("lines", []):
            base_type = self.layer_map.get(line.layer, "desconocido")
            refined = ai_map.get(line.layer)

            element_type = refined.suggested_type if refined and refined.confidence >= 0.60 else base_type

            el = ClassifiedElement(
                source_layer=line.layer,
                element_type=element_type,
                geometry_type="line",
                length=line.length,
                height=refined.probable_height if refined else None,
                thickness=refined.probable_thickness if refined else None,
            )

            if refined:
                el.source_notes.extend(refined.notes)

            elements.append(el)

        return elements