from pathlib import Path
import openpyxl
from openpyxl.styles import Border, Font, PatternFill, Side

# 1. Set absolute folder path and file names
folder_path = Path(r"E:\HKU\Jarel\my_Merbecovirus_recombination_github\data acquisition\faster_seq_data")
paper_xlsx = folder_path / "metadata_from_Jarel_paper.xlsx"
target_xlsx = folder_path / "selected_matched_faster_metadata.xlsx"
output_xlsx = (
    folder_path / "sorted_selected_matched_faster_metadata.xlsx"
)


def get_accession_order(xlsx_path):
  """Read Accessions in exact top-to-bottom order from metadata_from_Jarel_paper.xlsx."""
  wb = openpyxl.load_workbook(xlsx_path, data_only=True)
  ws = wb.active

  acc_col_idx = None
  header_row_idx = None
  for r_idx in range(1, 6):
    for c_idx in range(1, ws.max_column + 1):
      val = ws.cell(row=r_idx, column=c_idx).value
      if val is not None and str(val).strip() == "Accession":
        acc_col_idx = c_idx
        header_row_idx = r_idx
        break
    if acc_col_idx is not None:
      break

  if acc_col_idx is None:
    raise ValueError(
        "Could not find 'Accession' column in metadata_from_Jarel_paper.xlsx."
    )

  order_map = {}
  idx = 0
  for r_idx in range(header_row_idx + 1, ws.max_row + 1):
    val = ws.cell(row=r_idx, column=acc_col_idx).value
    if val is not None and str(val).strip():
      acc = str(val).strip()
      if acc not in order_map:
        order_map[acc] = idx
        idx += 1

  return order_map


def main():
  if not paper_xlsx.exists():
    print(f"Error: Paper metadata file not found at {paper_xlsx}")
    return
  if not target_xlsx.exists():
    print(f"Error: Target file not found at {target_xlsx}")
    return

  # Step 1: Get reference order from Jarel's paper
  order_map = get_accession_order(paper_xlsx)

  # Step 2: Load partially_selected_matched_faster_metadata.xlsx
  wb_in = openpyxl.load_workbook(target_xlsx, data_only=True)
  ws_in = wb_in.active

  headers = [
      ws_in.cell(row=1, column=c_idx).value
      for c_idx in range(1, ws_in.max_column + 1)
  ]
  if "Accession" not in headers:
    print(
        "Error: 'Accession' column not found in"
        " partially_selected_matched_faster_metadata.xlsx."
    )
    return

  acc_col_idx = headers.index("Accession") + 1

  data_rows = []
  for r_idx in range(2, ws_in.max_row + 1):
    row_vals = [
        ws_in.cell(row=r_idx, column=c_idx).value
        for c_idx in range(1, ws_in.max_column + 1)
    ]
    # Skip completely empty rows
    if all(v is None or str(v).strip() == "" for v in row_vals):
      continue
    acc_val = str(ws_in.cell(row=r_idx, column=acc_col_idx).value or "").strip()
    data_rows.append((acc_val, row_vals))

  # Step 3: Sort rows according to paper's Accession order
  # Any Accession not found in paper is placed at the end (float('inf'))
  sorted_rows = sorted(
      data_rows,
      key=lambda item: (order_map.get(item[0], float("inf")), item[0]),
  )

  # Step 4: Write sorted data into a new Excel workbook and preserve red highlights for empty cells
  wb_out = openpyxl.Workbook()
  ws_out = wb_out.active
  ws_out.title = "Sorted_Selected"

  header_fill = PatternFill(
      start_color="D9E1F2", end_color="D9E1F2", fill_type="solid"
  )
  light_red_fill = PatternFill(
      start_color="FFC7CE", end_color="FFC7CE", fill_type="solid"
  )
  bold_font = Font(bold=True)
  thin_border = Border(
      left=Side(style="thin", color="BFBFBF"),
      right=Side(style="thin", color="BFBFBF"),
      top=Side(style="thin", color="BFBFBF"),
      bottom=Side(style="thin", color="BFBFBF"),
  )

  # Write headers
  for c_idx, col_name in enumerate(headers, start=1):
    cell = ws_out.cell(row=1, column=c_idx, value=col_name)
    cell.font = bold_font
    cell.fill = header_fill
    cell.border = thin_border

  # Write sorted rows
  for row_offset, (_, row_vals) in enumerate(sorted_rows, start=1):
    current_row = 1 + row_offset
    for c_idx, val in enumerate(row_vals, start=1):
      clean_val = str(val).strip() if val is not None else ""
      cell = ws_out.cell(row=current_row, column=c_idx, value=clean_val)
      cell.border = thin_border

      if not clean_val or clean_val.upper() in {"NA", "N/A", "NONE", "NULL"}:
        cell.fill = light_red_fill

  # Auto-adjust column widths & freeze header
  for col in ws_out.columns:
    max_len = 0
    col_letter = col[0].column_letter
    for cell in col:
      val_str = str(cell.value or "")
      if len(val_str) > max_len:
        max_len = len(val_str)
    ws_out.column_dimensions[col_letter].width = min(max_len + 4, 50)

  ws_out.freeze_panes = "A2"
  wb_out.save(output_xlsx)

  print("Sorting complete!")
  print(f"Total rows sorted: {len(sorted_rows)}")
  print(f"Output saved to: {output_xlsx}")


if __name__ == "__main__":
  main()