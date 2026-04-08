from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

APP_DIR = BASE_DIR / "app"
CORE_DIR = BASE_DIR / "core"
ADAPTERS_DIR = BASE_DIR / "adapters"
DATA_DIR = BASE_DIR / "data"
TEMPLATES_DIR = BASE_DIR / "templates"
INPUT_DIR = BASE_DIR / "input"
OUTPUT_DIR = BASE_DIR / "output"
TESTS_DIR = BASE_DIR / "tests"

PLANOS_DIR = INPUT_DIR / "planos"
PDF_DIR = INPUT_DIR / "pdf"
EXCEL_MODELO_DIR = INPUT_DIR / "excel_modelo"

OUTPUT_METRADOS_DIR = OUTPUT_DIR / "metrados"
OUTPUT_LOGS_DIR = OUTPUT_DIR / "logs"
OUTPUT_DEBUG_DIR = OUTPUT_DIR / "debug_json"

PARTIDAS_FILE = DATA_DIR / "partidas.json"
RULES_FILE = DATA_DIR / "rules.json"
LAYER_MAP_FILE = DATA_DIR / "layer_map.json"

PLANTILLA_EXCEL = TEMPLATES_DIR / "plantilla_metrado.xlsx"
DEMO_DXF = PLANOS_DIR / "ejemplo_basico.dxf"
DEMO_PDF = PDF_DIR / "ejemplo_basico.pdf"

ODA_EXE_PATH = r"C:\Program Files\ODA\ODAFileConverter\ODAFileConverter.exe"

def ensure_directories() -> None:
    for path in [
        APP_DIR, CORE_DIR, ADAPTERS_DIR, DATA_DIR, TEMPLATES_DIR,
        INPUT_DIR, OUTPUT_DIR, TESTS_DIR,
        PLANOS_DIR, PDF_DIR, EXCEL_MODELO_DIR,
        OUTPUT_METRADOS_DIR, OUTPUT_LOGS_DIR, OUTPUT_DEBUG_DIR,
    ]:
        path.mkdir(parents=True, exist_ok=True)
