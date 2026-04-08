from app.config import ensure_directories
from app.runner import run_pipeline


def main():
    ensure_directories()

    ruta_plano = input("Ruta del archivo DWG/DXF: ").strip().strip('"')
    ruta_pdf = input("Ruta del PDF (opcional, Enter si no hay): ").strip().strip('"')
    ruta_excel = input("Ruta del Excel modelo (opcional, Enter si no hay): ").strip().strip('"')

    ruta_pdf = ruta_pdf if ruta_pdf else None
    ruta_excel = ruta_excel if ruta_excel else None

    resultado = run_pipeline(
        plano_path=ruta_plano,
        pdf_path=ruta_pdf,
        excel_modelo_path=ruta_excel
    )

    print("\n=== RESULTADO ===")
    print(f"Excel generado: {resultado['excel_salida']}")
    print(f"JSON de depuración: {resultado['debug_json']}")
    print(f"Observaciones: {resultado['observaciones_count']}")
    print(f"Elementos: {resultado['elementos_count']}")
    print(f"Partidas: {resultado['partidas_count']}")
    print(f"Modo IA: {resultado['llm_mode']}")


if __name__ == "__main__":
    raise SystemExit(main())