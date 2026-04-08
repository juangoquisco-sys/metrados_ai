import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from core.entities import InsertEntity, LineEntity, PolylineEntity, TextEntity


def _distance(p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
    return math.dist(p1, p2)


def _polyline_length(points: List[Tuple[float, float]], closed: bool) -> float:
    if len(points) < 2:
        return 0.0
    total = 0.0
    for idx in range(len(points) - 1):
        total += _distance(points[idx], points[idx + 1])
    if closed:
        total += _distance(points[-1], points[0])
    return total


def _polygon_area(points: List[Tuple[float, float]]) -> float:
    if len(points) < 3:
        return 0.0
    area = 0.0
    for idx in range(len(points)):
        x1, y1 = points[idx]
        x2, y2 = points[(idx + 1) % len(points)]
        area += (x1 * y2) - (x2 * y1)
    return abs(area) / 2.0


def _bbox_size(points: List[Tuple[float, float]]) -> Tuple[float, float]:
    if not points:
        return 0.0, 0.0
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    return abs(max(xs) - min(xs)), abs(max(ys) - min(ys))


class SimpleDXFParser:
    """
    Parser mínimo para DXF ASCII.
    Soporta: LINE, LWPOLYLINE, TEXT, MTEXT, INSERT.
    Sirve como respaldo cuando ezdxf no está instalado.
    """

    def __init__(self, file_path: str):
        self.file_path = file_path

    def _pair_lines(self) -> List[Tuple[str, str]]:
        raw = Path(self.file_path).read_bytes()
        if raw.startswith(b"AutoCAD Binary DXF"):
            raise ValueError(
                "El DXF parece binario. Convierte a ASCII DXF o instala 'ezdxf' para una lectura más robusta."
            )
        text = raw.decode("utf-8", errors="ignore")
        lines = [line.rstrip("\r") for line in text.splitlines()]
        if len(lines) % 2 != 0:
            lines.append("")
        pairs = []
        for idx in range(0, len(lines), 2):
            code = lines[idx].strip()
            value = lines[idx + 1].strip()
            pairs.append((code, value))
        return pairs

    def _parse_line(self, body: List[Tuple[str, str]]) -> Optional[LineEntity]:
        layer = "0"
        x1 = y1 = x2 = y2 = 0.0
        for code, value in body:
            if code == "8":
                layer = value
            elif code == "10":
                x1 = float(value)
            elif code == "20":
                y1 = float(value)
            elif code == "11":
                x2 = float(value)
            elif code == "21":
                y2 = float(value)
        return LineEntity(
            layer=layer,
            entity_type="LINE",
            start=(x1, y1),
            end=(x2, y2),
            length=_distance((x1, y1), (x2, y2)),
        )

    def _parse_lwpolyline(self, body: List[Tuple[str, str]]) -> Optional[PolylineEntity]:
        layer = "0"
        closed = False
        points: List[Tuple[float, float]] = []
        pending_x: Optional[float] = None

        for code, value in body:
            if code == "8":
                layer = value
            elif code == "70":
                try:
                    closed = bool(int(value) & 1)
                except ValueError:
                    closed = False
            elif code == "10":
                pending_x = float(value)
            elif code == "20":
                if pending_x is not None:
                    points.append((pending_x, float(value)))
                    pending_x = None

        width, height = _bbox_size(points)
        area = _polygon_area(points) if closed else 0.0
        length = _polyline_length(points, closed=closed)
        return PolylineEntity(
            layer=layer,
            entity_type="LWPOLYLINE",
            points=points,
            closed=closed,
            area=area,
            length=length,
            width=width,
            height=height,
        )

    def _parse_text(self, body: List[Tuple[str, str]], entity_type: str) -> Optional[TextEntity]:
        layer = "0"
        x = y = 0.0
        text_parts: List[str] = []

        for code, value in body:
            if code == "8":
                layer = value
            elif code == "10":
                x = float(value)
            elif code == "20":
                y = float(value)
            elif code in {"1", "3"}:
                text_parts.append(value)

        text_value = " ".join(part for part in text_parts if part).strip()
        return TextEntity(
            layer=layer,
            entity_type=entity_type,
            text=text_value,
            insert=(x, y),
        )

    def _parse_insert(self, body: List[Tuple[str, str]]) -> Optional[InsertEntity]:
        layer = "0"
        block_name = ""
        x = y = 0.0
        xscale = yscale = 1.0

        for code, value in body:
            if code == "8":
                layer = value
            elif code == "2":
                block_name = value
            elif code == "10":
                x = float(value)
            elif code == "20":
                y = float(value)
            elif code == "41":
                xscale = float(value)
            elif code == "42":
                yscale = float(value)

        return InsertEntity(
            layer=layer,
            entity_type="INSERT",
            block_name=block_name,
            insert=(x, y),
            xscale=xscale,
            yscale=yscale,
        )

    def read(self) -> Dict[str, list]:
        pairs = self._pair_lines()

        lines: List[LineEntity] = []
        polylines: List[PolylineEntity] = []
        texts: List[TextEntity] = []
        inserts: List[InsertEntity] = []

        in_entities = False
        idx = 0

        while idx < len(pairs):
            code, value = pairs[idx]

            if code == "0" and value == "SECTION":
                if idx + 1 < len(pairs) and pairs[idx + 1] == ("2", "ENTITIES"):
                    in_entities = True
                    idx += 2
                    continue

            if code == "0" and value == "ENDSEC" and in_entities:
                in_entities = False
                idx += 1
                continue

            if not in_entities:
                idx += 1
                continue

            if code == "0" and value in {"LINE", "LWPOLYLINE", "TEXT", "MTEXT", "INSERT"}:
                entity_type = value
                idx += 1
                body: List[Tuple[str, str]] = []
                while idx < len(pairs):
                    next_code, next_value = pairs[idx]
                    if next_code == "0":
                        break
                    body.append((next_code, next_value))
                    idx += 1

                if entity_type == "LINE":
                    parsed = self._parse_line(body)
                    if parsed:
                        lines.append(parsed)
                elif entity_type == "LWPOLYLINE":
                    parsed = self._parse_lwpolyline(body)
                    if parsed:
                        polylines.append(parsed)
                elif entity_type in {"TEXT", "MTEXT"}:
                    parsed = self._parse_text(body, entity_type)
                    if parsed:
                        texts.append(parsed)
                elif entity_type == "INSERT":
                    parsed = self._parse_insert(body)
                    if parsed:
                        inserts.append(parsed)
                continue

            idx += 1

        return {
            "engine": "simple_dxf",
            "lines": lines,
            "polylines": polylines,
            "texts": texts,
            "inserts": inserts,
        }


class CadReader:
    def __init__(self, cad_path: str):
        self.cad_path = cad_path

    def _read_with_ezdxf(self) -> Dict[str, list]:
        import ezdxf  # type: ignore

        doc = ezdxf.readfile(self.cad_path)
        msp = doc.modelspace()

        lines: List[LineEntity] = []
        polylines: List[PolylineEntity] = []
        texts: List[TextEntity] = []
        inserts: List[InsertEntity] = []

        for entity in msp:
            dxftype = entity.dxftype()

            if dxftype == "LINE":
                try:
                    x1, y1, *_ = entity.dxf.start
                    x2, y2, *_ = entity.dxf.end
                    lines.append(
                        LineEntity(
                            layer=entity.dxf.layer,
                            entity_type="LINE",
                            start=(float(x1), float(y1)),
                            end=(float(x2), float(y2)),
                            length=_distance((float(x1), float(y1)), (float(x2), float(y2))),
                        )
                    )
                except Exception:
                    continue

            elif dxftype in {"LWPOLYLINE", "POLYLINE"}:
                try:
                    if dxftype == "LWPOLYLINE":
                        points = [(float(p[0]), float(p[1])) for p in entity.get_points()]
                        closed = bool(entity.closed)
                    else:
                        points = [
                            (float(v.dxf.location.x), float(v.dxf.location.y))
                            for v in entity.vertices
                        ]
                        closed = bool(entity.is_closed)

                    width, height = _bbox_size(points)
                    polylines.append(
                        PolylineEntity(
                            layer=entity.dxf.layer,
                            entity_type=dxftype,
                            points=points,
                            closed=closed,
                            area=_polygon_area(points) if closed else 0.0,
                            length=_polyline_length(points, closed=closed),
                            width=width,
                            height=height,
                        )
                    )
                except Exception:
                    continue

            elif dxftype in {"TEXT", "MTEXT"}:
                try:
                    if dxftype == "TEXT":
                        text_value = entity.dxf.text
                        insert = (float(entity.dxf.insert.x), float(entity.dxf.insert.y))
                    else:
                        text_value = entity.text
                        insert = (float(entity.dxf.insert.x), float(entity.dxf.insert.y))

                    texts.append(
                        TextEntity(
                            layer=entity.dxf.layer,
                            entity_type=dxftype,
                            text=str(text_value).strip(),
                            insert=insert,
                        )
                    )
                except Exception:
                    continue

            elif dxftype == "INSERT":
                try:
                    inserts.append(
                        InsertEntity(
                            layer=entity.dxf.layer,
                            entity_type="INSERT",
                            block_name=str(entity.dxf.name),
                            insert=(float(entity.dxf.insert.x), float(entity.dxf.insert.y)),
                            xscale=float(getattr(entity.dxf, "xscale", 1.0) or 1.0),
                            yscale=float(getattr(entity.dxf, "yscale", 1.0) or 1.0),
                        )
                    )
                except Exception:
                    continue

        return {
            "engine": "ezdxf",
            "lines": lines,
            "polylines": polylines,
            "texts": texts,
            "inserts": inserts,
        }

    def read(self) -> Dict[str, list]:
        ext = Path(self.cad_path).suffix.lower()
        if ext != ".dxf":
            raise ValueError("CadReader solo procesa DXF. Los DWG deben convertirse antes.")

        try:
            import ezdxf  # noqa: F401  # type: ignore
            return self._read_with_ezdxf()
        except Exception:
            parser = SimpleDXFParser(self.cad_path)
            return parser.read()
