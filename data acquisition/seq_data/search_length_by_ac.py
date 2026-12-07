import csv
from pathlib import Path

# 1. Set folder path, file name, and target Accession(s)
folder_path = Path(r"E:\HKU\Jarel\seq_data")
raw_csv = folder_path / "merbecovirus_raw_metadata.csv"

# You can add more Accessions to this list if needed, e.g., ["NC_034440.1", "OQ405399.1"]
target_accessions = ["NC_034440.1"]


def search_length(csv_path, targets):
  if not csv_path.exists():
    print(f"Error: File not found at {csv_path}")
    return

  target_set = {acc.strip() for acc in targets}
  found_records = {}

  with open(csv_path, mode="r", newline="", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    for row in reader:
      acc = row.get("Accession", "").strip()
      if acc in target_set:
        found_records[acc] = {
            "Length": row.get("Length", "N/A"),
            "Strain-name": row.get("Strain-name", "N/A"),
        }

  # Print results to console
  for acc in targets:
    acc = acc.strip()
    if acc in found_records:
      info = found_records[acc]
      print(
          f"Accession: {acc} | Length: {info['Length']} bp | Strain:"
          f" {info['Strain-name']}"
      )
    else:
      print(f"Accession: {acc} | Not found in {csv_path.name}")


if __name__ == "__main__":
  search_length(raw_csv, target_accessions)