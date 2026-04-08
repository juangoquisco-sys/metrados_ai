import subprocess
from pathlib import Path

from app.config import ODA_EXE_PATH


def convert_dwg_to_dxf(dwg_path: str) -> str:
    dwg_file = Path(dwg_path)
    input_dir = dwg_file.parent
    output_dir = input_dir / "dxf_convertido"
    output_dir.mkdir(parents=True, exist_ok=True)

    oda_path = Path(ODA_EXE_PATH)
    if not oda_path.exists():
        raise FileNotFoundError(
            "No se encontró ODA File Converter.\n"
            f"Revisa esta ruta en app/config.py:\n{ODA_EXE_PATH}"
        )

    cmd = [
        str(oda_path),
        str(input_dir),
        str(output_dir),
        "ACAD2018",
        "DXF",
        "0",
        "1",
        dwg_file.name,
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        raise RuntimeError(
            "Error convirtiendo DWG a DXF.\n"
            f"STDOUT:\n{result.stdout}\n\nSTDERR:\n{result.stderr}"
        )

    dxf_file = output_dir / f"{dwg_file.stem}.dxf"
    if not dxf_file.exists():
        raise FileNotFoundError(f"No se generó el archivo esperado: {dxf_file}")

    return str(dxf_file)
