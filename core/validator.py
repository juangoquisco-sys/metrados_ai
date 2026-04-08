from typing import List, Optional


class Validator:
    def validate(self, elements: list, cad_data: dict, pdf_data: Optional[dict] = None) -> List[str]:
        observations: List[str] = []

        if not cad_data.get("lines") and not cad_data.get("polylines") and not cad_data.get("inserts"):
            observations.append("No se encontraron entidades CAD utilizables.")

        if not elements:
            observations.append("No se clasificó ningún elemento del plano.")

        unknown_count = sum(1 for item in elements if item.element_type == "desconocido")
        if unknown_count:
            observations.append(f"Se detectaron {unknown_count} elementos con tipo desconocido.")

        zero_geom = sum(
            1
            for item in elements
            if item.geometry_type in {"line", "polyline"} and (item.length == 0 and item.area == 0)
        )
        if zero_geom:
            observations.append(f"Se detectaron {zero_geom} elementos geométricos con medida cero.")

        if pdf_data is not None:
            page_count = int(pdf_data.get("page_count", 0))
            if page_count == 0:
                observations.append("El PDF no contiene páginas legibles.")
            else:
                observations.append(f"Se leyó PDF de apoyo con {page_count} página(s).")

        engine = cad_data.get("engine")
        if engine == "simple_dxf":
            observations.append(
                "Se usó el lector DXF básico. Para proyectos más complejos conviene instalar ezdxf."
            )

        return observations
