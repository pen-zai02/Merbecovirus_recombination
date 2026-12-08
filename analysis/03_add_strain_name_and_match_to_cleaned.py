from pathlib import Path
import openpyxl

# 1. 所有文件都在当前脚本所在的 analysis 目录下
folder_path = Path(r"E:\HKU\Jarel\my_Merbecovirus_recombination_github\analysis")
metadata_xlsx = folder_path / "my_sorted_selected_matched_faster_metadata.xlsx"
input_fasta = folder_path / "cleaned_sequence.fasta"
output_fasta = folder_path / "cleaned_sequence_with_strain.fasta"


def load_acc_to_strain_map(xlsx_path):
  """读取 Excel 建立 Accession -> Strain-name 映射字典"""
  wb = openpyxl.load_workbook(xlsx_path, data_only=True)
  ws = wb.active

  headers = {}
  header_row_idx = None
  for r_idx in range(1, 6):
    row_vals = [
        ws.cell(row=r_idx, column=c_idx).value
        for c_idx in range(1, ws.max_column + 1)
    ]
    clean_vals = [str(v).strip() if v is not None else "" for v in row_vals]
    if "Accession" in clean_vals and "Strain-name" in clean_vals:
      header_row_idx = r_idx
      for c_idx, name in enumerate(clean_vals, start=1):
        if name:
          headers[name] = c_idx
      break

  if header_row_idx is None:
    raise ValueError(
        "无法在 Excel 前 5 行中同时找到 'Accession' 和 'Strain-name' 列。"
    )

  acc_col = headers["Accession"]
  strain_col = headers["Strain-name"]

  acc_map = {}
  for r_idx in range(header_row_idx + 1, ws.max_row + 1):
    acc_val = ws.cell(row=r_idx, column=acc_col).value
    strain_val = ws.cell(row=r_idx, column=strain_col).value

    if acc_val is not None and str(acc_val).strip():
      acc = str(acc_val).strip()
      strain = str(strain_val).strip() if strain_val is not None else ""
      if strain:
        clean_strain = strain.replace(" ", "_")
        acc_map[acc] = clean_strain
        base_acc = acc.split(".")[0]
        if base_acc not in acc_map:
          acc_map[base_acc] = clean_strain

  return acc_map


def main():
  if not metadata_xlsx.exists():
    print(f"Error: Metadata file not found at {metadata_xlsx}")
    return
  if not input_fasta.exists():
    print(f"Error: Input FASTA file not found at {input_fasta}")
    return

  # Step 1: 加载映射字典
  acc_to_strain = load_acc_to_strain_map(metadata_xlsx)
  print(f"Loaded {len(acc_to_strain)} Accession-to-Strain mappings.")

  # Step 2: 逐行读取、过滤并修改 FASTA 标题行
  kept_count = 0
  removed_headers = []
  keep_current_seq = False

  with (
      open(input_fasta, mode="r", encoding="utf-8") as fin,
      open(output_fasta, mode="w", encoding="utf-8", newline="\n") as fout,
  ):
    for line in fin:
      if line.startswith(">"):
        header_content = line[1:].strip()
        first_token = header_content.split()[0] if header_content else ""
        acc_candidate = first_token.split("|")[0]
        base_candidate = acc_candidate.split(".")[0]

        strain_name = acc_to_strain.get(acc_candidate) or acc_to_strain.get(
            base_candidate
        )

        if strain_name:
          keep_current_seq = True
          fout.write(f">{strain_name}|{header_content}\n")
          kept_count += 1
        else:
          keep_current_seq = False
          removed_headers.append(acc_candidate)
      else:
        # 只有当前序列匹配成功时，才写入对应的碱基序列行
        if keep_current_seq:
          fout.write(line)

  # Step 3: 输出统计与被剔除的序列列表
  print("\nProcessing complete!")
  print(f"Sequences kept & updated with Strain-name: {kept_count}")
  print(f"Sequences removed (not in Excel): {len(removed_headers)}")
  if removed_headers:
    print(f"Removed Accessions: {', '.join(removed_headers)}")
  print(f"Output saved to: {output_fasta}")


if __name__ == "__main__":
  main()