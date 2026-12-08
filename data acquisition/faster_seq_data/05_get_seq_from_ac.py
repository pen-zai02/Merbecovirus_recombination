from pathlib import Path
import openpyxl

# 1. Set absolute folder path and file name
folder_path = Path(r"E:\HKU\Jarel\my_Merbecovirus_recombination_github\data acquisition\faster_seq_data")
target_xlsx = folder_path / "my_sorted_selected_matched_faster_metadata.xlsx"


def main():
  if not target_xlsx.exists():
    print(f"Error: File not found at {target_xlsx}")
    return

  # Step 1: Load the Excel workbook
  wb = openpyxl.load_workbook(target_xlsx, data_only=True)
  ws = wb.active

  # Step 2: Locate the 'Accession' column in the first 5 rows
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
    print(
        "Error: Could not find 'Accession' column in"
        " my_sorted_selected_matched_faster_metadata.xlsx."
    )
    return

  # Step 3: Extract all non-empty Accessions while preserving order and avoiding duplicates
  accessions = []
  seen = set()
  for r_idx in range(header_row_idx + 1, ws.max_row + 1):
    val = ws.cell(row=r_idx, column=acc_col_idx).value
    if val is not None and str(val).strip():
      acc = str(val).strip()
      if acc not in seen:
        seen.add(acc)
        accessions.append(acc)

  # Step 4: Join with " OR " and print to console
  query_str = " OR ".join(accessions)

  print(f"Total Accessions extracted: {len(accessions)}\n")
  print("--- Copy the query below for NCBI ---")
  print(query_str)
  print("-------------------------------------")


if __name__ == "__main__":
  main()