import csv
import re

csv_file = "less_mers_merbecovirus_faster_raw_metadata.csv"
fasta_in = "sequence.fasta"
fasta_out = "sequence_less_mers.fasta"

# 1. 从 CSV 中读取需要保留的 Accession 集合
keep_accessions = set()
with open(csv_file, mode="r", encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)
    for row in reader:
        acc = row.get("Accession", "").strip()
        if acc:
            keep_accessions.add(acc)

print(f"从 {csv_file} 中读取到 {len(keep_accessions)} 个唯一 Accession。")

# 2. 遍历 sequence.fasta 并筛选匹配的序列
total_seqs = 0
kept_seqs = 0
matched_accessions = set()

with open(fasta_in, mode="r", encoding="utf-8") as fin, \
     open(fasta_out, mode="w", encoding="utf-8") as fout:
    
    keep_current = False
    for line in fin:
        if line.startswith(">"):
            total_seqs += 1
            header = line[1:].strip()
            # 提取首个空白前的 ID，同时按常见分隔符拆词以兼容 >Name|Accession|... 格式
            first_token = header.split()[0] if header else ""
            tokens = set(re.split(r"[\s|,:;/]+", header))
            
            # 判断当前序列标题是否命中保留列表
            hit = None
            if first_token in keep_accessions:
                hit = first_token
            else:
                overlap = tokens & keep_accessions
                if overlap:
                    hit = next(iter(overlap))
            
            if hit:
                keep_current = True
                kept_seqs += 1
                matched_accessions.add(hit)
                fout.write(line)
            else:
                keep_current = False
        else:
            if keep_current:
                fout.write(line)

# 3. 输出核对报告
missing_accessions = keep_accessions - matched_accessions
print(f"原始 FASTA 序列总数: {total_seqs}")
print(f"保留 FASTA 序列总数: {kept_seqs} (共过滤掉 {total_seqs - kept_seqs} 条)")
print(f"已保存至: {fasta_out}")

if missing_accessions:
    print(f"注意：CSV 中有 {len(missing_accessions)} 个 Accession 未在 FASTA 中找到，例如: {list(missing_accessions)[:5]}")