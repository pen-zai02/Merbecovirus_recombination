import csv
from pathlib import Path
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

# 1. Set folder path and file names (Absolute Path)
folder_path = Path(r"E:\HKU\Jarel\my_Merbecovirus_recombination_github\data acquisition\faster_seq_data")
paper_xlsx = folder_path / "metadata_from_Jarel_paper.xlsx"
filtered_csv = folder_path / "merbecovirus_faster_raw_metadata.csv"
output_xlsx = folder_path / "marked_matched_faster_metadata_with_missing_ac.xlsx"
selected_output_xlsx = folder_path / "selected_matched_faster_metadata.xlsx"


def load_paper_accessions(xlsx_path):
  """Read all unique, non-empty Accessions from the paper's Excel file."""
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

  paper_accs = set()
  for r_idx in range(header_row_idx + 1, ws.max_row + 1):
    val = ws.cell(row=r_idx, column=acc_col_idx).value
    if val is not None and str(val).strip():
      paper_accs.add(str(val).strip())

  return paper_accs


def main():
  if not paper_xlsx.exists():
    print(f"Error: Paper metadata file not found at {paper_xlsx}")
    return
  if not filtered_csv.exists():
    print(f"Error: Filtered CSV file not found at {filtered_csv}")
    return

  # Step 1: Load target Accessions from Jarel's paper
  paper_accessions = load_paper_accessions(paper_xlsx)

  # Step 2: Read the metadata CSV
  with open(filtered_csv, mode="r", newline="", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    fieldnames = reader.fieldnames
    if not fieldnames or "Accession" not in fieldnames:
      print(
          "Error: 'Accession' column not found in"
          " merbecovirus_faster_raw_metadata.csv."
      )
      return
    rows = list(reader)

  # Step 3: Compare Accessions and calculate matched vs missing counts
  matched_accessions = set()
  matched_rows = []
  for row in rows:
    acc = row.get("Accession", "").strip()
    if acc in paper_accessions:
      matched_accessions.add(acc)
      matched_rows.append(row)

  matched_count = len(matched_accessions)
  missing_list = sorted(paper_accessions - matched_accessions)
  missing_count = len(missing_list)
  missing_str = ", ".join(missing_list) if missing_list else "None"

  # Define shared styles
  light_green_fill = PatternFill(
      start_color="C6EFCE", end_color="C6EFCE", fill_type="solid"
  )
  light_red_fill = PatternFill(
      start_color="FFC7CE", end_color="FFC7CE", fill_type="solid"
  )
  header_fill = PatternFill(
      start_color="D9E1F2", end_color="D9E1F2", fill_type="solid"
  )
  summary_fill = PatternFill(
      start_color="F2F2F2", end_color="F2F2F2", fill_type="solid"
  )
  bold_font = Font(bold=True)
  thin_border = Border(
      left=Side(style="thin", color="BFBFBF"),
      right=Side(style="thin", color="BFBFBF"),
      top=Side(style="thin", color="BFBFBF"),
      bottom=Side(style="thin", color="BFBFBF"),
  )

  # =========================================================================
  # Step 4A: Create full marked Excel workbook
  # =========================================================================
  wb_out = openpyxl.Workbook()
  ws_out = wb_out.active
  ws_out.title = "Matched_Metadata"

  ws_out["A1"] = "matched:"
  ws_out["B1"] = matched_count
  ws_out["A2"] = "missing:"
  ws_out["B2"] = missing_count
  ws_out["A3"] = "missing list:"
  ws_out["B3"] = missing_str

  for coord in ["A1", "B1", "A2", "B2", "A3", "B3"]:
    cell = ws_out[coord]
    cell.fill = summary_fill
    cell.border = thin_border
    if coord != "B3":
      cell.font = bold_font
    if coord.startswith("B"):
      cell.alignment = Alignment(horizontal="left", wrap_text=True)

  header_row = 5
  for col_idx, col_name in enumerate(fieldnames, start=1):
    cell = ws_out.cell(row=header_row, column=col_idx, value=col_name)
    cell.font = bold_font
    cell.fill = header_fill
    cell.border = thin_border

  acc_col_index = fieldnames.index("Accession") + 1
  for row_offset, row_data in enumerate(rows, start=1):
    current_row = header_row + row_offset
    acc_val = row_data.get("Accession", "").strip()
    is_matched = acc_val in paper_accessions

    for col_idx, col_name in enumerate(fieldnames, start=1):
      val = row_data.get(col_name, "")
      if col_name == "Length" and str(val).isdigit():
        val = int(val)

      cell = ws_out.cell(row=current_row, column=col_idx, value=val)
      cell.border = thin_border

      if col_idx == acc_col_index and is_matched:
        cell.fill = light_green_fill

  for col in ws_out.columns:
    max_len = 0
    col_letter = col[0].column_letter
    for cell in col:
      if cell.coordinate == "B3":
        continue
      val_str = str(cell.value or "")
      if len(val_str) > max_len:
        max_len = len(val_str)
    ws_out.column_dimensions[col_letter].width = min(max_len + 4, 60)

  if len(missing_str) > 35:
    ws_out.row_dimensions[3].height = max(22, (len(missing_str) // 35 + 1) * 16)

  ws_out.freeze_panes = "A6"
  wb_out.save(output_xlsx)

  # =========================================================================
  # Step 4B: Create selected columns Excel workbook
  # =========================================================================
  selected_cols = [
      "Strain-name",
      "Accession",
      "Host",
      "Sampling Location",
      "Group",
  ]
  wb_sel = openpyxl.Workbook()
  ws_sel = wb_sel.active
  ws_sel.title = "Selected_Matched"

  for col_idx, col_name in enumerate(selected_cols, start=1):
    cell = ws_sel.cell(row=1, column=col_idx, value=col_name)
    cell.font = bold_font
    cell.fill = header_fill
    cell.border = thin_border

  for row_offset, row_data in enumerate(matched_rows, start=1):
    current_row = 1 + row_offset
    for col_idx, col_name in enumerate(selected_cols, start=1):
      raw_val = row_data.get(col_name, "")
      clean_val = str(raw_val).strip() if raw_val is not None else ""

      cell = ws_sel.cell(row=current_row, column=col_idx, value=clean_val)
      cell.border = thin_border

      if not clean_val or clean_val.upper() in {"NA", "N/A", "NONE", "NULL"}:
        cell.fill = light_red_fill

  for col in ws_sel.columns:
    max_len = 0
    col_letter = col[0].column_letter
    for cell in col:
      val_str = str(cell.value or "")
      if len(val_str) > max_len:
        max_len = len(val_str)
    ws_sel.column_dimensions[col_letter].width = min(max_len + 4, 50)

  ws_sel.freeze_panes = "A2"
  wb_sel.save(selected_output_xlsx)

  # Step 5: Print summary to console
  print("Matching complete!")
  print(f"Total unique Accessions in paper: {len(paper_accessions)}")
  print(f"Matched in dataset: {matched_count}")
  print(f"Missing from dataset: {missing_count}")
  if missing_list:
    print(f"Missing Accessions list: {missing_str}")
  print(f"Full output saved to: {output_xlsx}")
  print(f"Selected output saved to: {selected_output_xlsx}")


if __name__ == "__main__":
  main()