from pathlib import Path

from adapters.oda_converter import convert_dwg_to_dxf


def normalize_input_file(file_path: str) -> str:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"No existe el archivo: {file_path}")

    suffix = path.suffix.lower()

    if suffix == ".dxf":
        return str(path)

    if suffix == ".dwg":
        return convert_dwg_to_dxf(str(path))

    raise ValueError("Solo se aceptan archivos .dxf o .dwg")
