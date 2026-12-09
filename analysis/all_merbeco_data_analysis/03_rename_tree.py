import csv
import re

csv_file = "less_mers_merbecovirus_faster_raw_metadata.csv"
tree_in = "trimmed_all_seq.fasta.treefile"  
tree_out = "renamed_less_mers.treefile"

# 1. 读取 CSV 建立 Accession -> Strain-name 映射
acc_to_strain = {}
with open(csv_file, mode="r", encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)
    for row in reader:
        acc = row.get("Accession", "").strip()
        strain = row.get("Strain-name", "").strip()
        if acc and strain:
            # 清理 Newick 树格式中的禁用符号（空格、括号、冒号、逗号、分号等）为下划线
            clean_strain = re.sub(r"[\s\(\)\[\]:;,/\\|'\"]+", "_", strain)
            clean_strain = re.sub(r"_+", "_", clean_strain).strip("_")
            acc_to_strain[acc] = clean_strain

print(f"从 CSV 中加载了 {len(acc_to_strain)} 条毒株名称映射。")

# 2. 读取 treefile 并精准替换叶节点名称
with open(tree_in, mode="r", encoding="utf-8") as f:
    tree_str = f.read()

replaced_count = 0
missing_accs = []

# Newick 叶节点特征：前面是 '(' 或 ','，紧跟 Accession，后面紧跟 ':'（枝长）
def replace_leaf(match):
    global replaced_count
    prefix = match.group(1)  # '(' 或 ','
    acc = match.group(2)     # Accession 号
    if acc in acc_to_strain:
        replaced_count += 1
        return f"{prefix}{acc_to_strain[acc]}|{acc}:"
    else:
        missing_accs.append(acc)
        return match.group(0)

# 匹配 (ACC: 或 ,ACC: 结构（不会误伤 Bootstrap 支持率如 )76: ）
new_tree_str = re.sub(r"([\(,])([^\(\):,;]+):", replace_leaf, tree_str)

# 3. 保存新树文件
with open(tree_out, mode="w", encoding="utf-8") as f:
    f.write(new_tree_str)

print(f"成功重命名叶节点数: {replaced_count}")
if missing_accs:
    print(f"未在 CSV 中找到对应 Strain-name 的节点 ({len(missing_accs)} 个): {missing_accs[:10]}")
print(f"新树文件已保存至: {tree_out}")