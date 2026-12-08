# ==========================================
# better_tree.R - Merbecovirus 进化树美化脚本
# ==========================================

library(ggtree)
library(treeio)
library(ggplot2)

# 1. 读取 FigTree 导出的 NEXUS 文件
nex_path <- "E:/HKU/Jarel/my_Merbecovirus_recombination_github/tree_graph/my_colored_tree.nex"
tree_nex <- read.beast(nex_path)

# 2. 清洗序列名称（去掉 | 及后面的 Accession 号）
tree_nex@phylo$tip.label <- sub("\\|.*$", "", tree_nex@phylo$tip.label)

# 3. 处理颜色：未在 FigTree 上色的默认树枝/文字（NA）统一设为纯黑色 "#000000"
if ("!color" %in% colnames(tree_nex@data)) {
  tree_nex@data$`!color`[is.na(tree_nex@data$`!color`)] <- "#000000"
} else {
  tree_nex@data$`!color` <- "#000000"
}

# 4. 提取基础树坐标数据
p_base <- ggtree(tree_nex, linewidth = 0.6)
tree_df <- p_base$data
max_x <- max(tree_df$x, na.rm = TRUE)

tip_df <- tree_df[tree_df$isTip, ]
tip_df$clean_name <- tree_nex@phylo$tip.label[tip_df$node]
tip_df$tip_color  <- ifelse(is.na(tip_df$`!color`), "#000000", tip_df$`!color`)

# 5. 匹配受体类型（严格对照 Nature 原文：174 和 HKU31 用 APN，216 保留 Unidentified）
dpp4_patterns <- c("HCoV-EMC", "HKU25", "NL140422", "BtCoV-422", "YD131305",
                   "B07f", "SM3A", "MjHKU4", "A96", "A100")
ace2_patterns <- c("PDF-2180", "NeoCoV", "Neoromicia", "PnNL2018B", "2018-403",
                   "MOW15-22", "LMH03f", "Tor2", "TOR2", "SZ3", "Wuhan-Hu-1", "RaTG13")
apn_patterns  <- c("Erinaceus-174", "2012-174", "HKU31", "F6")
unid_patterns <- c("Erinaceus-216", "2012-216", "PaGB01", "5-129B")

tip_df$Receptor <- NA_character_
tip_df$Receptor[grepl(paste(dpp4_patterns, collapse = "|"), tip_df$clean_name, ignore.case = TRUE)] <- "DPP4"
tip_df$Receptor[grepl(paste(ace2_patterns, collapse = "|"), tip_df$clean_name, ignore.case = TRUE)] <- "ACE2"
tip_df$Receptor[grepl(paste(apn_patterns,  collapse = "|"), tip_df$clean_name, ignore.case = TRUE)] <- "APN"
tip_df$Receptor[grepl(paste(unid_patterns, collapse = "|"), tip_df$clean_name, ignore.case = TRUE)] <- "Unidentified"

# 在控制台打印核对每条标记序列的匹配结果
print(tip_df[!is.na(tip_df$Receptor), c("clean_name", "Receptor")])

receptor_df <- tip_df[!is.na(tip_df$Receptor), ]
receptor_df$Receptor <- factor(receptor_df$Receptor, levels = c("DPP4", "ACE2", "APN", "Unidentified"))

# 按字符实际视觉宽度加权计算（宽大写=1.25，窄字母/符号=0.55，普通字符=0.95）
calc_visual_width <- function(txt) {
  sapply(strsplit(txt, ""), function(chars) {
    w <- ifelse(grepl("[WMGQDOCHNRU]", chars), 1.25,
                ifelse(grepl("[ilI1/\\-\\._]", chars), 0.55, 0.95))
    sum(w)
  })
}

char_step <- max_x * 0.0162
receptor_df$marker_x <- receptor_df$x + 0.005 + calc_visual_width(receptor_df$clean_name) * char_step + max_x * 0.018

# 6. 组合绘图
p <- p_base +
  # 树枝颜色
  geom_tree(
    aes(color = I(ifelse(is.na(`!color`), "#000000", `!color`))),
    linewidth = 0.6, show.legend = FALSE
  ) +
  # 序列名称
  geom_text(
    data = tip_df,
    aes(x = x + 0.005, y = y, label = clean_name, color = I(tip_color)),
    hjust = 0, size = 2.6, inherit.aes = FALSE, show.legend = FALSE
  ) +
  # 受体形状标记：蓝圆圈(16)、红方块(15)、橙菱形(18)、绿三角(17)
  geom_point(
    data = receptor_df,
    aes(x = marker_x, y = y, shape = Receptor, color = Receptor),
    size = 2.8, inherit.aes = FALSE
  ) +
  scale_shape_manual(
    name = NULL,
    values = c("DPP4" = 16, "ACE2" = 15, "APN" = 18, "Unidentified" = 17)
  ) +
  scale_color_manual(
    name = NULL,
    values = c("DPP4" = "#0018F9", "ACE2" = "#D90000", "APN" = "#FF7F00", "Unidentified" = "#1B7837")
  ) +
  guides(
    shape = guide_legend(override.aes = list(size = 3.2))
  ) +
  theme(
    legend.position = c(0.14, 0.56),
    legend.background = element_rect(fill = "transparent", color = NA),
    legend.key = element_rect(fill = "transparent", color = NA),
    legend.text = element_text(size = 9, color = "#000000")
  ) +
  # 左下角 0.1 比例尺
  annotate("segment", x = 0.05, xend = 0.15, y = 1.5, yend = 1.5, linewidth = 0.6, color = "#000000") +
  annotate("text", x = 0.10, y = 0.7, label = "0.1", size = 2.8, color = "#000000") +
  xlim(0, max_x * 1.55)

# 7. 叠加内部节点支持率
candidate_cols <- c("!name", "bootstrap", "posterior", "label.y", "label")
bs_col <- intersect(candidate_cols, colnames(tree_df))[1]

if (!is.na(bs_col)) {
  node_bs_df <- tree_df[!tree_df$isTip & !is.na(tree_df$branch.length) & tree_df$branch.length > 0.002, ]
  node_bs_df$bs_text <- as.character(node_bs_df[[bs_col]])
  node_bs_df <- node_bs_df[!is.na(node_bs_df$bs_text) & node_bs_df$bs_text != "", ]
  
  if (nrow(node_bs_df) > 0) {
    p <- p + geom_text(
      data = node_bs_df,
      aes(x = x, y = y, label = bs_text),
      color = "#222222", size = 2.2, hjust = 1.2, vjust = -0.4,
      inherit.aes = FALSE, show.legend = FALSE
    )
  }
}

print(p)