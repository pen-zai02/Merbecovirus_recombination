import csv
from pathlib import Path
import xml.etree.ElementTree as ET

# 1. Set folder path and file name (replace with your actual XML file name)
folder_path = Path(r"E:\HKU\Jarel\my_Merbecovirus_recombination_github\data acquisition\faster_seq_data")
xml_filename = "sequence.gbc.xml" 

xml_file = folder_path / xml_filename
output_csv = folder_path / "merbecovirus_faster_raw_metadata.csv"


def parse_insd_xml(file_path):
  tree = ET.parse(file_path)
  root = tree.getroot()
  records = []

  for seq in root.findall("INSDSeq"):
    # Extract Accession (prefer accession with version, e.g., MH002342.1)
    acc_elem = seq.find("INSDSeq_accession-version")
    if acc_elem is None:
      acc_elem = seq.find("INSDSeq_primary-accession")
    accession = acc_elem.text.strip() if acc_elem is not None else ""

    # Extract Sequence Length (convert to integer for easy sorting/filtering in Excel)
    len_elem = seq.find("INSDSeq_length")
    length = (
        int(len_elem.text.strip())
        if (len_elem is not None and len_elem.text)
        else ""
    )

    # Extract Definition as fallback info to infer strain name if missing
    def_elem = seq.find("INSDSeq_definition")
    definition = def_elem.text.strip() if def_elem is not None else ""

    # Extract Organism as the basic Group classification
    org_elem = seq.find("INSDSeq_organism")
    group = org_elem.text.strip() if org_elem is not None else ""

    # Initialize feature qualifiers
    strain = ""
    isolate = ""
    host = ""
    location = ""

    # Iterate through 'source' feature in INSDFeature to extract detailed metadata
    for feature in seq.findall(".//INSDFeature"):
      key_elem = feature.find("INSDFeature_key")
      if key_elem is not None and key_elem.text == "source":
        for qual in feature.findall(".//INSDQualifier"):
          name_elem = qual.find("INSDQualifier_name")
          val_elem = qual.find("INSDQualifier_value")
          if name_elem is not None and val_elem is not None:
            q_name = name_elem.text.strip()
            q_val = val_elem.text.strip()

            if q_name == "strain":
              strain = q_val
            elif q_name == "isolate":
              isolate = q_val
            elif q_name == "host":
              host = q_val
            elif q_name in ("geo_loc_name", "country"):
              # NCBI updated 'country' to 'geo_loc_name'; support both for compatibility
              location = q_val

    # Determine final Strain-name: prioritize 'strain', then 'isolate', fallback to definition
    strain_name = strain or isolate
    if not strain_name:
      strain_name = f"[Unlabeled, see definition] {definition}"

    records.append({
        "Strain-name": strain_name,
        "Accession": accession,
        "Length": length,
        "Host": host,
        "Sampling Location": location,
        "Group": group,
    })

  return records


if __name__ == "__main__":
  if not xml_file.exists():
    print(
        f"Error: File not found at {xml_file}\nPlease verify the"
        " 'xml_filename' variable."
    )
  else:
    print(
        "Parsing XML file, this may take a few seconds for large datasets..."
    )
    data = parse_insd_xml(xml_file)

    # Save with utf-8-sig encoding to prevent character encoding issues in Excel
    with open(output_csv, mode="w", newline="", encoding="utf-8-sig") as f:
      fieldnames = [
          "Strain-name",
          "Accession",
          "Length",
          "Host",
          "Sampling Location",
          "Group",
      ]
      writer = csv.DictWriter(f, fieldnames=fieldnames)
      writer.writeheader()
      writer.writerows(data)

    print(f"Extraction complete! Processed {len(data)} sequences.")
    print(f"Results saved to: {output_csv}")