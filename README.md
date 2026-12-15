# 三千弱水 · 考研数学题库

[统一目录与命名规范](docs/library-layout-standard.md)

**主要入口** · [逐书目录](books/README.md) · [书目映射](docs/book-catalog.json) · [原始参考 PDF](pdf/) · [全部仓库索引](https://github.com/jackxiang0329-source/ruoshui-math-competition-library/blob/main/delivery-packs/MATH_REPOSITORIES.md)

仓库只存放**考研数学原题、考试相关公式资料，以及明确标注为原创的考研强化题**。旧版泛数学资料已移到 Git 备份，不混入原书题量。

**2026-11-13 逐书核验更新：**《汤家凤1800题·2021数学一》48 章共 **2,099 个题目及独立分问**，每框均附独立 LaTeX 解析或原印条件辨析。全书两遍 XeLaTeX 生成 725 页，第二遍无警告，逐页版面检查完成。全书解析的数学终审仍在进行。[详见核验报告](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/blob/3e505bbc122323ac9bfff8e1f223c9419639254d/books/tang1800-2021-m1/reports/2026-11-13-full-book-layout-and-ambiguity-review.md)。

## 简洁目录

| 路径 | 用途 |
|---|---|
| [books/](books/) | 一套书一个固定 ID 文件夹，内含 `main.tex`、`chapters/NNN-章节实际内容.tex`、`qa.json` |
| [pdf/](pdf/) | 原始参考 PDF，统一命名为 `<book-id>.pdf`，仅更名不改内容 |
| [docs/book-catalog.json](docs/book-catalog.json) | 书籍中文名称、真实年份、考试科目、PDF 和文件夹的唯一映射 |
| [reports/](reports/README.md) | 历史质检报告统一索引（原件保存在 Git 归档） |
| [tools/](tools/) | 可复用 OCR、排版和结构审计工具 |
| [.github/workflows/](.github/workflows/) | 共享 GitHub Actions 工作流 |
| [docs/repository-layout.md](docs/repository-layout.md) | 命名标准与录入维护规则 |

## 分类入口

- [统考习题、公式手册及参考 PDF](books/README.md)：逐书目录为唯一人工书目入口，不在首页重复整张书表。
- 原书证明题：[高等数学](books/calculus-proof-examples-500/) · [线性代数与概率统计](books/linear-algebra-probability-proof-examples-500/)。
- 扩展证明题：[高等数学合订](books/gaoshu-zhengming-1000/) · [线性代数与概率统计合订](books/xiandai-gaitong-zhengming-1000/)。
- 原创模拟：[统考十五套](books/original-mock-15/) · [数学专业二十套](books/professional-math-mock-20/)。
- [数学专业历年考研真题汇编](books/professional-math-postgraduate-exams/)。

- **文件夹编号与原书原印题号不是一回事。** `chapters/001-函数极限与连续.tex` 表示排在第一个的录入分卷，序号代表卷内排列，后缀代表实际章节内容。原题号、跨页小问、原 PDF 物理页码应以每书 `qa.json` 和原始 PDF 核对。
- 不得把未做的解答、数学最终审核或 PDF 视觉终验写成完成状态；自动录入遵守 `compiled`、`verified`、`math_final_review` 等实际证据。
- **旧版内容可恢复：**[2026-11-05 统一命名前完整备份](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/archive/pre-unified-layout-2026-11-05)，包括已从主分支移出的《数学中的当且仅当》《通俗易懂的微积分》、旧逐页 TeX 和历史报告。本次未重写 Git 历史。

## 历史与最新核验

[历史逐题补录记录](docs/problem-entry-history.md) · [章节命名与顺序规范](docs/repository-layout.md) · [当前自动校验](.github/workflows/verify-tex-chapters.yml)。各书当前进度、题量及编译版本以该书 README、qa.json 和实际构建记录为准。


## 数学专业自主命题真题

[数学专业历年考研真题汇编](books/professional-math-postgraduate-exams/)（上传 Markdown 原件；1067 页来源范围，36 所高校、519 个明确试卷标题，逐题复审未完成）。

## 2026-12-03 目录精简

历次目录精简和模拟卷整理记录集中维护在[历史质检报告索引](reports/README.md#目录精简历史2026-12-03)。原始记录及固定快照保留；本页只维护当前入口。
