from pathlib import Path
from shutil import copyfile
from typing import List

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


class ExcelWriter:
    def __init__(self, template_path: str):
        self.template_path = template_path

    def _create_blank_template(self, target_path: str) -> None:
        wb = Workbook()
        ws = wb.active
        ws.title = "METRADO"
        wb.create_sheet("OBSERVACIONES")
        wb.create_sheet("TRAZABILIDAD")
        wb.save(target_path)

    def _ensure_template(self, output_path: str) -> None:
        template = Path(self.template_path)
        if template.exists():
            copyfile(template, output_path)
        else:
            self._create_blank_template(output_path)

    @staticmethod
    def _style_headers(ws, row: int, headers: List[str]) -> None:
        fill = PatternFill("solid", fgColor="1F4E78")
        font = Font(color="FFFFFF", bold=True)
        border = Border(bottom=Side(style="thin", color="1F1F1F"))
        alignment = Alignment(horizontal="center", vertical="center")

        for col_idx, header in enumerate(headers, start=1):
            cell = ws.cell(row=row, column=col_idx, value=header)
            cell.fill = fill
            cell.font = font
            cell.border = border
            cell.alignment = alignment

    @staticmethod
    def _autosize(ws) -> None:
        widths = {}
        for row in ws.iter_rows():
            for cell in row:
                if cell.value is None:
                    continue
                value = str(cell.value)
                widths[cell.column] = max(widths.get(cell.column, 0), len(value) + 2)

        for col_idx, width in widths.items():
            ws.column_dimensions[get_column_letter(col_idx)].width = min(max(width, 12), 42)

    def write(
        self,
        output_path: str,
        consolidated_data: List[dict],
        observations: List[str],
        trace_data: List[dict],
    ) -> None:
        self._ensure_template(output_path)
        wb = load_workbook(output_path)

        # Hoja principal
        ws = wb["METRADO"] if "METRADO" in wb.sheetnames else wb.active
        ws.title = "METRADO"
        ws.delete_rows(1, ws.max_row)

        ws["A1"] = "METRADOS AI"
        ws["A1"].font = Font(size=14, bold=True)
        ws["A2"] = "Resultado consolidado"
        self._style_headers(ws, 4, ["Código", "Partida", "Unidad", "Cantidad", "Categoría"])

        start_row = 5
        for idx, item in enumerate(consolidated_data, start=start_row):
            ws.cell(row=idx, column=1, value=item.get("codigo", ""))
            ws.cell(row=idx, column=2, value=item["partida"])
            ws.cell(row=idx, column=3, value=item["unidad"])
            qty = ws.cell(row=idx, column=4, value=float(item["cantidad"]))
            qty.number_format = '#,##0.00'
            ws.cell(row=idx, column=5, value=item.get("categoria", ""))

        # Hoja observaciones
        if "OBSERVACIONES" in wb.sheetnames:
            ws_obs = wb["OBSERVACIONES"]
            ws_obs.delete_rows(1, ws_obs.max_row)
        else:
            ws_obs = wb.create_sheet("OBSERVACIONES")

        ws_obs["A1"] = "OBSERVACIONES DEL PROCESO"
        ws_obs["A1"].font = Font(size=14, bold=True)
        self._style_headers(ws_obs, 3, ["N°", "Observación"])
        for idx, obs in enumerate(observations, start=4):
            ws_obs.cell(row=idx, column=1, value=idx - 3)
            ws_obs.cell(row=idx, column=2, value=obs)

        # Hoja trazabilidad
        if "TRAZABILIDAD" in wb.sheetnames:
            ws_trace = wb["TRAZABILIDAD"]
            ws_trace.delete_rows(1, ws_trace.max_row)
        else:
            ws_trace = wb.create_sheet("TRAZABILIDAD")

        ws_trace["A1"] = "TRAZABILIDAD DE CÁLCULO"
        ws_trace["A1"].font = Font(size=14, bold=True)
        self._style_headers(
            ws_trace,
            3,
            ["Código", "Partida", "Unidad", "Cantidad", "Elemento", "Capa", "Geometría", "Fórmula", "Notas"],
        )

        for idx, item in enumerate(trace_data, start=4):
            ws_trace.cell(row=idx, column=1, value=item.get("codigo", ""))
            ws_trace.cell(row=idx, column=2, value=item["partida"])
            ws_trace.cell(row=idx, column=3, value=item["unidad"])
            qty = ws_trace.cell(row=idx, column=4, value=float(item["cantidad"]))
            qty.number_format = '#,##0.000'
            ws_trace.cell(row=idx, column=5, value=item["elemento"])
            ws_trace.cell(row=idx, column=6, value=item["fuente_capa"])
            ws_trace.cell(row=idx, column=7, value=item["geometria"])
            ws_trace.cell(row=idx, column=8, value=item["formula"])
            ws_trace.cell(row=idx, column=9, value=" | ".join(item.get("notas", [])))

        for sheet_name in ["METRADO", "OBSERVACIONES", "TRAZABILIDAD"]:
            self._autosize(wb[sheet_name])

        wb.save(output_path)
