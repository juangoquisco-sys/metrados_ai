from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional


@dataclass
class PlanSummary:
    project_name: str = "SIN_NOMBRE"
    source_file: str = ""
    layers_detected: List[str] = field(default_factory=list)
    texts_detected: List[str] = field(default_factory=list)
    element_samples: List[Dict[str, Any]] = field(default_factory=list)
    pdf_clues: List[str] = field(default_factory=list)


@dataclass
class InterpretedElement:
    source_layer: str
    suggested_type: str
    suggested_partida: str
    confidence: float
    probable_height: Optional[float] = None
    probable_width: Optional[float] = None
    probable_thickness: Optional[float] = None
    notes: List[str] = field(default_factory=list)


@dataclass
class InterpretationResult:
    interpreted_elements: List[InterpretedElement] = field(default_factory=list)
    observations: List[str] = field(default_factory=list)
    raw_response: Dict[str, Any] = field(default_factory=dict)