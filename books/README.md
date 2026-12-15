# 习题及公式资料目录

> **2026-11-22 原书工程已找回并恢复：** 两本原书题面和解析并没有丢失。原先在 GitHub 的 `books/proof-examples-500` 分支，现在已无覆盖恢复进 `main`：[徐兵原书校订345题](calculus-proof-examples-500/)、[肖马成、周概容原书校订494题](linear-algebra-probability-proof-examples-500/)，均含每题解析、QA和原先编译 PDF。原有两套第501—1000扩展题、真题附录不受影响。旧文中的“原书未找到/原书题解0”只代表当时检查新工程目录所得的错误判断，现以[Git历史恢复记录](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/blob/bf4cc75a7ced6efa1379ea244f3fea80e924109b/docs/PROOF-SOURCE-RECOVERY-2026-11-22.md)为准。**历史工程已恢复，但尚未重新编入新的合订版 PDF。**


**规则：一套书对应一个固定 ID 文件夹**，无需再按年份、科目逐层点开。固定文件为 `main.tex`、`qa.json`、`README.md`，题目正文采用 `chapters/三位序号-实际内容.tex`，例如 `001-函数极限与连续.tex`，方便从文件名直接看出章节主题。

| 书籍 | 源 PDF | 文件夹 |
|---|---|---|
| 汤家凤1800题 · 2021 · 数学一 | [tang1800-2021-m1.pdf](../pdf/tang1800-2021-m1.pdf) | [tang1800-2021-m1/](tang1800-2021-m1/) |
| 张宇1000题 · 2023 · 数学一 | [zhang1000-2023-m1.pdf](../pdf/zhang1000-2023-m1.pdf) | [zhang1000-2023-m1/](zhang1000-2023-m1/) |
| 汤家凤1800题 · 2023 · 数学一 | [tang1800-2023-m1.pdf](../pdf/tang1800-2023-m1.pdf) | [tang1800-2023-m1/](tang1800-2023-m1/) |
| 汤家凤1800题 · 2023 · 数学二 | [tang1800-2023-m2.pdf](../pdf/tang1800-2023-m2.pdf) | [tang1800-2023-m2/](tang1800-2023-m2/) |
| 张宇1000题 · 2025 · 数学二 | [zhang1000-2025-m2.pdf](../pdf/zhang1000-2025-m2.pdf) | [zhang1000-2025-m2/](zhang1000-2025-m2/) |
| 李林880题 · 2025 · 数学二 | [lilin880-2025-m2.pdf](../pdf/lilin880-2025-m2.pdf) | [lilin880-2025-m2/](lilin880-2025-m2/) |
| 考研数学常用公式手册 · 2027 · 综合 | [wuzhongxiang-2027.pdf](../pdf/wuzhongxiang-2027.pdf) | [wuzhongxiang-2027/](wuzhongxiang-2027/) |
| 李林880题 · 未标年 · 数学一 | [lilin880-m1.pdf](../pdf/lilin880-m1.pdf) | [lilin880-m1/](lilin880-m1/) |
| 过关新千题 · 未标年 · 数学一 | [xinqianti-m1.pdf](../pdf/xinqianti-m1.pdf) | [xinqianti-m1/](xinqianti-m1/) |
| 过关新千题 · 未标年 · 数学二 | [xinqianti-m2.pdf](../pdf/xinqianti-m2.pdf) | [xinqianti-m2/](xinqianti-m2/) |
| 考研数学原创强化题 · 2026 · 数学二（自编，无原扫描 PDF） | — | [original-2026-m2/](original-2026-m2/) |

| 徐兵《高等数学证明题500例解析》延伸专题：当前仅收录501—1000号扩展证明题500道 | 原书1—500题未取得完整底稿 | [gaoshu-zhengming-1000/](gaoshu-zhengming-1000/) |
| 肖马成、周概容《线性代数、概率论与数理统计证明题500例解析》延伸专题：当前仅收录501—1000号扩展证明题500道 | 原书1—500题未取得完整底稿 | [xiandai-gaitong-zhengming-1000/](xiandai-gaitong-zhengming-1000/) |

全部章节名称见 [章节索引](../docs/chapter-index.md)。具体原印题号、跨页条件和审核状态查看各书 `qa.json`，不要将正文文件序号当作教材章节号。旧版文件夹与文件名统一保存在 [备份分支](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/archive/pre-unified-layout-2026-11-05)。


## 双证明题集开放式扩充（2026-11-21新定义）

原项目中的“1000例”是沿用的项目名，**不是总题量上限**。保留现有第501—1000号扩展题及全部历史源码；将两本原著所有习题与对应解析按版权与可靠底稿核查后独立入正文，并在每册附录按原年份和原题号录入考研数学与全国大学生数学竞赛的**真实证明题**，不掺入单纯计算题。

当前两册原著第1—500题均尚未真正入库。作为第一批已核对真题，现已录入高数5题、线代2题，合计7题（各自另于 `appendix.json` 留证），不等于全历年覆盖。查看[开放式汇编说明](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/blob/bf4cc75a7ced6efa1379ea244f3fea80e924109b/docs/PROOF-SERIES-OPEN-ENDED-CLARIFICATION-2026-11-21.md)。

### 2026-11-21 再次核定的开放式合编进度

现有两套专题集的题号 501—1000 共计 500+500 道题与各自证明继续完整保留。在既有7道真题证明题的基础上，另新增9道全国大学生数学竞赛题解，**附录实际共16道**：

- 高数附录11道：其中6道具公开试卷逐题核对依据、5道来自用户文件库2026年第十八届初赛整理版，仍需独立原卷复核。
- 线代概统附录5道：其中3道具公开试卷逐题核对依据、2道来自用户文件库2026年第十八届初赛整理版，仍需独立原卷复核。

两册原书完整 1—500 题迄今未取得完整可用原始材料，**原书题解合并数量为0，完整合编尚未完成**。2026年第十八届初赛日期与类别经竞赛组委会通知核查，整理版中的单题是否完全吻合官方原卷仍未独立确认，详见各册 `appendix.json`。

后续按照[历届、历卷覆盖索引](../docs/proof-exam-source-coverage.json)建立每年/届次来源与审校记录，不再以1000例作为完成标准。

> **2026-11-22 合订版源码已接通。** [高数合订主TeX](gaoshu-zhengming-1000/main.tex)包含恢复的徐兵原书345题解、原有501—1000扩展500题解及真题附录11道；[线代与概率统计合订主TeX](xiandai-gaitong-zhengming-1000/main.tex)包含恢复的肖马成、周概容原书494题解、扩展500题解及附录5道。原始历史工程以及91个新扩展章节/册全部保留。**目前完成的是源码级合订，Github Actions尚未编译出通过检查的完整新PDF。** 具体见[合订报告](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/blob/bf4cc75a7ced6efa1379ea244f3fea80e924109b/docs/PROOF-COMBINED-MERGE-2026-11-22.md)。



## 数学专业自主命题真题

[数学专业历年考研真题汇编](professional-math-postgraduate-exams/) — 六份原始 Markdown、36 所高校分类索引与来源质检台账；不属于统考数学一、二、三。

原书证明题已按原书章节统一合稿（高数7章、线代概率14章），839对题面与解析仍可从两套原书工程及合订书入口访问。历史分卷路径见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/4d191b9cfb48485b07a0daa1dfc0de85630bd420/books)。

## 数学专业原创模拟试卷

[数学专业考研原创模拟二十套卷（出版定稿版）](professional-math-mock-20/) — 数学分析、高等代数各十套（4基础、3强化、3冲刺），240道大题、280个独立计分单元；含完整源码、详细解析、评分细则、考点索引和复核记录。冲刺卷难度与时间为编辑评估，未实测标定。
