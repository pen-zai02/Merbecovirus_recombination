from pathlib import Path

# 1. 设置绝对路径
folder_path = Path(r"E:\HKU\Jarel\my_Merbecovirus_recombination_github\analysis")
input_fasta = folder_path / "cleaned_sequence_with_strain.fasta"
output_fasta = folder_path / "test_10_trimmed_sequence.fasta"


def extract_first_n_sequences(in_path, out_path, n=10):
  if not in_path.exists():
    print(f"Error: Input file not found at {in_path}")
    return

  seq_count = 0
  lines_to_write = []

  with open(in_path, mode="r", encoding="utf-8") as f:
    for line in f:
      if line.startswith(">"):
        seq_count += 1
        # 遇到第 11 条序列的标题行时立即停止读取
        if seq_count > n:
          break
      if seq_count > 0:
        lines_to_write.append(line)

  with open(out_path, mode="w", encoding="utf-8", newline="\n") as out_f:
    out_f.writelines(lines_to_write)

  extracted_count = min(seq_count, n)
  print("Extraction complete!")
  print(f"Extracted {extracted_count} sequences.")
  print(f"Output saved to: {out_path}")


if __name__ == "__main__":
  extract_first_n_sequences(input_fasta, output_fasta, n=10)