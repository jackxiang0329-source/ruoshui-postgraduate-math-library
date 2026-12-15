# 考研数学原创强化题 · 2026 · 数学二

这里是**独立编拟的考研数学二练习题**，并非原书扫描、出版社习题或官方真题；不计入其他出版社题库的原题数。

- [main.tex](main.tex)：唯一排版入口
- [chapters/001-原创强化习题全卷.tex](chapters/001-原创强化习题全卷.tex)：64 道原创强化题及独立解答
- [qa.json](qa.json)：实际核验与尚未完成的出版门禁

文件名及路径已标准化，原分章可从 [迁移前备份](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/archive/pre-unified-layout-2026-11-05) 恢复。

## 2026-11-15 全卷逐题复核

逐题检查八个专题的 64 道题及 64 段 LaTeX 解析。64 项符号计算与回代通过。微分方程 O02、O07、O08 补足全局解或唯一性证明，约束最值 M06 补出无最大值的判据，E01 调整长公式排版。

两遍 XeLaTeX 均生成 12 页，逐页检查了编译稿。题框和解析顺序一一对应，未检出空白页、缺字或溢出盒。[核验记录](qa.json#L110)。

2026-12-03：正式章文件按八个专题的实际覆盖内容统一为 `001-原创强化习题全卷.tex`，不再以第一节标题命名；源码 Git blob 保持不变，64题及解析不变。旧路径见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/blob/6bd606ad6b29f2c4b8c7429e42f69a37dbf903d7/books/original-2026-m2/chapters/001-一元函数极限与泰勒展开.tex)。
