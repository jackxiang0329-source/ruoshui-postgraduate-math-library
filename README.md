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

## 原书与资料

| 书籍 | TeX/QA | 原始 PDF |
|---|---|---|
| 汤家凤1800题 · 2021 · 数学一 | [tang1800-2021-m1](books/tang1800-2021-m1/) | [tang1800-2021-m1.pdf](pdf/tang1800-2021-m1.pdf) |
| 张宇1000题 · 2023 · 数学一 | [zhang1000-2023-m1](books/zhang1000-2023-m1/) | [zhang1000-2023-m1.pdf](pdf/zhang1000-2023-m1.pdf) |
| 汤家凤1800题 · 2023 · 数学一 | [tang1800-2023-m1](books/tang1800-2023-m1/) | [tang1800-2023-m1.pdf](pdf/tang1800-2023-m1.pdf) |
| 汤家凤1800题 · 2023 · 数学二 | [tang1800-2023-m2](books/tang1800-2023-m2/) | [tang1800-2023-m2.pdf](pdf/tang1800-2023-m2.pdf) |
| 张宇1000题 · 2025 · 数学二 | [zhang1000-2025-m2](books/zhang1000-2025-m2/) | [zhang1000-2025-m2.pdf](pdf/zhang1000-2025-m2.pdf) |
| 李林880题 · 2025 · 数学二 | [lilin880-2025-m2](books/lilin880-2025-m2/) | [lilin880-2025-m2.pdf](pdf/lilin880-2025-m2.pdf) |
| 武忠祥公式手册 · 2027 · 综合 | [wuzhongxiang-2027](books/wuzhongxiang-2027/) | [wuzhongxiang-2027.pdf](pdf/wuzhongxiang-2027.pdf) |
| 李林880题 · 未标年 · 数学一 | [lilin880-m1](books/lilin880-m1/) | [lilin880-m1.pdf](pdf/lilin880-m1.pdf) |
| 过关新千题 · 未标年 · 数学一 | [xinqianti-m1](books/xinqianti-m1/) | [xinqianti-m1.pdf](pdf/xinqianti-m1.pdf) |
| 过关新千题 · 未标年 · 数学二 | [xinqianti-m2](books/xinqianti-m2/) | [xinqianti-m2.pdf](pdf/xinqianti-m2.pdf) |
| 2026 考研数学二原创强化题（**自编，不是原书真题**） | [original-2026-m2](books/original-2026-m2/) | 无扫描原版 |

- **文件夹编号与原书原印题号不是一回事。** `chapters/001-函数极限与连续.tex` 表示排在第一个的录入分卷，序号代表卷内排列，后缀代表实际章节内容。原题号、跨页小问、原 PDF 物理页码应以每书 `qa.json` 和原始 PDF 核对。
- 不得把未做的解答、数学最终审核或 PDF 视觉终验写成完成状态；自动录入遵守 `compiled`、`verified`、`math_final_review` 等实际证据。
- **旧版内容可恢复：**[2026-11-05 统一命名前完整备份](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/archive/pre-unified-layout-2026-11-05)，包括已从主分支移出的《数学中的当且仅当》《通俗易懂的微积分》、旧逐页 TeX 和历史报告。本次未重写 Git 历史。

## 历史与最新核验

[历史逐题补录记录](docs/problem-entry-history.md) · [章节命名与顺序规范](docs/repository-layout.md) · [当前自动校验](.github/workflows/verify-tex-chapters.yml)。各书当前进度、题量及编译版本以该书 README、qa.json 和实际构建记录为准。


## 数学专业自主命题真题

[数学专业历年考研真题汇编](books/professional-math-postgraduate-exams/)（上传 Markdown 原件；1067 页来源范围，36 所高校、519 个明确试卷标题，逐题复审未完成）。

## 2026-12-03 目录精简

历史批次报告统一由 [reports/README.md](reports/README.md) 检索；原件完整保存在 [整理前归档分支](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/archive/pre-slim-2026-12-03)。书籍稳定 ID、现有 LaTeX 引用、原始 PDF 和审校稿不改动。后续每书维护 `README.md` 与 `qa.json`，避免按批次新建散落报告。

2026-12-03 第二轮深度精简：过关新千题数学二正式章节已独立包含题面解析，归档旧分段与旧解析 176 文件；汤家凤 2021 数学一书内历史报告 38 份并入总索引。详见[整理前快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/archive/pre-deep-slim-2026-12-03)及[命名规范](docs/repository-layout.md)。

2026-12-03 第三轮目录精简：高校试卷统一 [索引](books/professional-math-postgraduate-exams/exam-index.md) 与 `chapters/`；模拟卷批次质量记录统一 [QA.md](books/original-mock-15/QA.md)；双证明题历史批次集中 [质检索引](reports/README.md)。原件见[完整归档](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/archive/pre-flat-layout-2026-12-03)。

2026-12-03 第四轮精简：张宇1000题2025数学二的66份历史解析归档，45个章节按篇别、学科、章号及主题统一更名，982个题框与解析的正文 blob 保持不变；模拟卷第六批审校合入统一 QA.md。见[整理前快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/archive/pre-source-slim-2026-12-03)。

2026-12-03 第五轮：汤家凤2021数学一基础线性代数与概率统计14章完成源文合稿，55份分段及解析移出主分支，章节顺序和覆盖审计同步支持合稿模式；详见[书籍说明](books/tang1800-2021-m1/README.md)及[原始快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/4fa6ed9b2ad3a4256f523cd3e8630fb198d27a30)。

2026-12-03 第六轮：汤家凤2021数学一提高篇23章合稿，归并125份分段及解析（738个题框）；累计37章已合稿。[书籍说明](books/tang1800-2021-m1/README.md) · [合稿前快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/51064a53f30170e0548be78ac9f26e41220f4fd0)。

2026-12-03 第七轮：汤家凤2021数学一最后11章合稿，归并102份分段与解析并归档2份旧迁移注释；累计48章、2099个题框，主分支取消该书两个分散目录。[书籍说明](books/tang1800-2021-m1/README.md) · [合稿前快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/efe4cc861c2ddbf9bd46db30ca88c1ebc024357e)。

2026-12-03 第八轮：双证明题扩展源由182份录入批次归并为14份连续题号正式文件，保留1000题及历史批次标记；题号台账、分类索引、生成器及源审计同步适配。[整理前快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/7952d9eb9767b0fd77064d1d8ff4bdd83b587132)。

2026-12-03 第九轮：两套旧扩展版30份分卷及两册真题附录16份源码合入原正文入口，6份辅助说明合并至书籍README；[归档快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/1243898dd876e3f1e03217f75f3fff81f9e67a13)。

第九轮补充：双证明题正式原著索引、专题生成正文移至书籍根目录，历史候选和旧预览源码集中归档，合订工作流不再重复提交同一PDF。见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/1c3844f7c22fab89ef6d71cfad36f21663a83a0d)。

2026-12-03 第十轮：原创模拟卷的42份历史构建日志、目录、PDF元信息、哈希清单与验证输出集中至[构建证据索引](books/original-mock-15/QA.md#build-evidence)，7份可执行验证脚本、9份审校PDF与全部TeX保留。原始证据见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/6b1626ab61c27dfd3933412830caeb07b40f3ec4/books/original-mock-15/build-evidence/)。本次仅整理结构。

2026-12-03 第十一轮：7份双证明题按日期命名的历史说明合并至[双证明题历史索引](reports/README.md#双证明题历史说明集中索引)，统一通过固定Git快照追溯原件。现行出版质量规范、题源覆盖清单和全部源码保持不变。

2026-12-03 第十二轮：两套原书证明题工程取消 `expansion/` 子目录，原书版/扩展版共用封面、前言入口，增补正文统一 `expansion-contents.tex` 且原 blob 不变；[整理前快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/65f18ab29e4bb5c9b04e991f9cf0f90c984eb6e7/)。保留全部PDF、QA及原书章节。

2026-12-03 第十三轮：双证明题附录扁平化为 `appendix.tex`、`appendix.json`（16条题源），汤家凤2023数学二最后独立解析目录合稿（4份解析），共取消3个子目录；正文及QA状态保持，原件见[快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/97319eb23bc4f34aded2e078c98865eafbdcec84/)。

2026-12-03 第十四轮：四份汤家凤2021数学一专项覆盖脚本归并为 `tools/audit_tang2021_chapters.py`（339题框）；六份独立计算脚本归并为 `tools/audit_tang2021_math.py`（157项原断言）。统一使用 `--group` 选择专项，手动单书审计工作流显式运行全部专项。旧扩展预览占位工作流归档。原件见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/13e7b6b35a5d5ba04043f95b97f985e78b7ee81f/)。本轮不宣称数学回归已重新通过。

2026-12-03 第十五轮：两套证明题的分类台账及历史校样 PDF 原样迁至书籍根目录，取消两个 `publishing/` 子目录，统一中文 PDF 命名及临时构建路径。原件见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/c83df42e1d6582a17b690ccb00583176fb9ce663/)。

第十五轮补充：章节归档、原生 LaTeX 录入和历史门禁规范统一至 [维护规范](docs/repository-layout.md)，旧三份说明原件保留于[历史索引](reports/README.md#统一维护规范历史原件)。

2026-12-03 第十六轮：两份完全相同的 ElegantBook 类合为 `tools/latex/elegantbook.cls`，两册原版卷首合入现有前言，删除重复类与独立卷首文件。原题、解析、PDF和QA不改动。

2026-12-03 第十七轮：原书证明题42份题面/解析分卷无损合并为21份正式章文件，839道原题与839份解析完整保留；原书版、合订版共用章节，QA及审计引用同步更新。原件见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/4d191b9cfb48485b07a0daa1dfc0de85630bd420/books)。

2026-12-03 第十八轮：汤家凤2021数学一两份历史数学复核台账集中到 `qa.json`，数学二第四套五份静态证据归档，模拟卷自动化构建不再提交零散日志和临时文本。

第十九轮：证明题四套结构及来源门禁归并为 `tools/check_proof_books.py`，通过 `--group` 选取子检查，原脚本见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/93e64c5e11b9889e5bff094fde477ad63b8878d5/tools)。

第二十轮：11套模拟卷验证程序归并至 `books/original-mock-15/verify.py`，构建证据索引当时移至独立文件（现已归并至 [QA.md](books/original-mock-15/QA.md#build-evidence)），原子目录归档，现有 TeX、PDF 和历史证据原件不变。

第二十一轮：OCR 解析策略与覆盖率筛查统一至 `tools/ocr_policy.py`，九项回归测试集中至 `tools/test_ocr_policy.py`；全仓文档统一小写短横线命名，章节索引按实际 Git 目录刷新。原件见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/15918c4ad83991af50ef1cf72841b8192a316c53/docs)。

第二十二轮：PDF 中文门禁、质量抽样和逐页清单统一至 `tools/pdf_quality.py`，证明题出版验收规则并入 [统一维护规范](docs/repository-layout.md#双证明题出版级质检规范)，历史八批计划与旧规范原件由 [历史索引](reports/README.md#历史八批计划与原出版规范) 追溯。

第二十三轮：四册证明题卷首源码集中维护（两册原书封面并入卷首、两册合订前言并入主稿），证明题来源门禁并入统一源码检查工作流，追加17项轻量回归；章节改名仅手动执行。原件见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/a7a345a4a82eb87ec78265dcf5443a69b09ed062/)。

第二十四轮：唯一书目清单移至 `docs/book-catalog.json`，取消 `catalog/` 单文件目录；专业数学真题索引统一为 `exam-index.md`；线代概率原书26条参考书目无损并入主稿。历史原件见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/ee071e9dca052a7e98a1db425a074bcbbe1cbab1/)。

2026-12-03 模拟十五套卷终审第二轮：统一现行15套入口，前三批旧稿及第一轮证据归入固定快照索引；修复全套构建工作流。详见[现行目录](books/original-mock-15/README.md)及[审校台账](books/original-mock-15/QA.md#final-audit-02)。


模拟十五套卷出版终审第十六轮：历史构建证据全文归并至[统一审校台账](books/original-mock-15/QA.md#build-evidence)，项目34减至33文件，15份TeX、15份PDF与330题位不变。具体计算范围和未完成项见[终审记录](books/original-mock-15/QA.md#final-audit-16)。

模拟十五套卷第二十五轮：已编译并交付[试题册（93页）](books/original-mock-15/build/%E8%80%83%E7%A0%94%E6%95%B0%E5%AD%A6%E5%8E%9F%E5%88%9B%E6%A8%A1%E6%8B%9F%E5%8D%81%E4%BA%94%E5%A5%97%E5%8D%B7-%E8%AF%95%E9%A2%98%E5%86%8C.pdf)及[解析册（79页）](books/original-mock-15/build/%E8%80%83%E7%A0%94%E6%95%B0%E5%AD%A6%E5%8E%9F%E5%88%9B%E6%A8%A1%E6%8B%9F%E5%8D%81%E4%BA%94%E5%A5%97%E5%8D%B7-%E8%A7%A3%E6%9E%90%E5%86%8C.pdf)。现行项目33减至20文件，15份旧PDF保留在Git历史；详情见[统一台账](books/original-mock-15/QA.md#final-audit-25)。
