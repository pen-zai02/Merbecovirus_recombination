import csv
from pathlib import Path

# 1. Set folder path and file names
folder_path = Path(r"E:\HKU\Jarel\seq_data")
input_csv = folder_path / "merbecovirus_raw_metadata.csv"
output_csv = folder_path / "merbecovirus_longer_than_29k_metadata.csv"

MIN_LENGTH = 29000


def filter_by_length(in_path, out_path, min_len):
  if not in_path.exists():
    print(f"Error: Input file not found at {in_path}")
    return

  total_count = 0
  kept_records = []

  # Read the raw metadata CSV (using utf-8-sig to handle Excel BOM properly)
  with open(in_path, mode="r", newline="", encoding="utf-8-sig") as f_in:
    reader = csv.DictReader(f_in)
    fieldnames = reader.fieldnames

    if not fieldnames or "Length" not in fieldnames:
      print("Error: 'Length' column not found in the input CSV.")
      return

    for row in reader:
      total_count += 1
      length_str = row.get("Length", "").strip()

      # Safely convert Length to integer and check if > 29000
      if length_str.isdigit() and int(length_str) > min_len:
        kept_records.append(row)

  # Write the filtered records to the new CSV file
  with open(out_path, mode="w", newline="", encoding="utf-8-sig") as f_out:
    writer = csv.DictWriter(f_out, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(kept_records)

  print(f"Filtering complete!")
  print(f"Total sequences read: {total_count}")
  print(f"Sequences > {min_len} bp retained: {len(kept_records)}")
  print(f"Filtered dataset saved to: {out_path}")


if __name__ == "__main__":
  filter_by_length(input_csv, output_csv, MIN_LENGTH)