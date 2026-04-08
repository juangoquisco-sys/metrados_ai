from dataclasses import dataclass, field
from typing import List, Optional, Tuple

Point2D = Tuple[float, float]


@dataclass
class CadEntity:
    layer: str
    entity_type: str


@dataclass
class LineEntity(CadEntity):
    start: Point2D
    end: Point2D
    length: float


@dataclass
class PolylineEntity(CadEntity):
    points: List[Point2D]
    closed: bool
    area: float = 0.0
    length: float = 0.0
    width: float = 0.0
    height: float = 0.0


@dataclass
class TextEntity(CadEntity):
    text: str
    insert: Point2D


@dataclass
class InsertEntity(CadEntity):
    block_name: str
    insert: Point2D
    xscale: float = 1.0
    yscale: float = 1.0


@dataclass
class ClassifiedElement:
    source_layer: str
    element_type: str
    geometry_type: str
    length: float = 0.0
    area: float = 0.0
    width: Optional[float] = None
    height: Optional[float] = None
    thickness: Optional[float] = None
    quantity: int = 1
    block_name: Optional[str] = None
    source_notes: List[str] = field(default_factory=list)
