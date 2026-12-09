import pandas as pd

# 文件路径（当前目录下）
input_file = "optimized_name_merbecovirus_faster_raw_metadata.csv"
output_file = "less_mers_merbecovirus_faster_raw_metadata.csv"

# 目标 Group 名称与需要保留的 Accession 列表
target_group = "Middle East respiratory syndrome-related coronavirus"
keep_accessions = {
    "NC_019843.3",
    "KC776174.1",
    "KJ156881.1",
    "KJ156944.1",
    "NC_038294.1",
    "KC667074.1",
    "MG923470.1",
    "MH734115.1",
}

# 读取 CSV（dtype=str 防止部分编号格式被自动转换）
df = pd.read_csv(input_file, dtype=str)

# 去除首尾可能存在的隐形空格，确保匹配准确
group_clean = df["Group"].fillna("").str.strip()
acc_clean = df["Accession"].fillna("").str.strip()

# 筛选条件：
# 1. Group 不是 MERS-CoV（全部保留）
# 2. Group 是 MERS-CoV 且 Accession 在保留白名单中（保留）
condition_keep = (group_clean != target_group) | (acc_clean.isin(keep_accessions))
df_filtered = df[condition_keep]

# 保存结果（不保留 pandas 默认行索引）
df_filtered.to_csv(output_file, index=False)

# 打印统计信息
mers_before = (group_clean == target_group).sum()
mers_after = (df_filtered["Group"].fillna("").str.strip() == target_group).sum()

print(f"原始总行数: {len(df)}")
print(f"过滤后总行数: {len(df_filtered)} (共删除 {len(df) - len(df_filtered)} 行)")
print(f"MERS-CoV 行数变化: {mers_before} -> {mers_after}")
print(f"已保存至: {output_file}")