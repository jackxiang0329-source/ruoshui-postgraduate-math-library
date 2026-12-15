# 数学专业考研原创模拟二十套卷｜第二十一轮出版定稿版

数学分析、高等代数各10套（4基础、3强化、3冲刺），每套12道大题、150分、180分钟。数学分析每套首题含5道计算小题，其余11题为证明题。共240个大题、280个独立计分单元，1148项细分得分任务。解析册含完整带框原题、详细解答与评分细则。

## 工程入口

- `main.tex`：双册共用主文件；`chapters/`：两科源码；`qa.json`：结构与历轮质检台账。
- `verify.py`：结构与评分检查，`--numeric` 同时运行计算及有限样本核验；`build_index.py`：重新生成考点索引。
- `build/`：本轮两册PDF；`validation/`：本轮编译、计算及PDF检查记录。
- [全书考点索引](全书280题考点与解法总索引.md)（另附CSV）、[数学分析证明评分细则](数学分析110道证明题评分细则.md)、[高等代数评分细则](高等代数120道题评分细则.md)。
- [本轮定稿报告](reviews/第二十一轮出版定稿与质检报告.md)、[难度终评](reviews/第二十一轮强化冲刺难度终评.md)、[跨套解法复核](reviews/第二十一轮跨套核心解法复核.md)、[历轮版本沿革](reviews/历轮版本沿革.md)；历史复核记录集中在`reviews/`。

## 编译

需 Python 3、SymPy、mpmath、XeLaTeX、ctex、Fandol、TikZ等。于工程根目录运行：

```bash
python3 verify.py --numeric
mkdir -p build
for n in 1 2 3; do
  xelatex -output-directory=build -interaction=nonstopmode -halt-on-error -file-line-error -jobname=questions main.tex || exit 1
  xelatex -output-directory=build -interaction=nonstopmode -halt-on-error -file-line-error -jobname=answers '\def\ShowAnswers{}\input{main.tex}' || exit 1
done
if grep -nE 'Warning|Overfull|Underfull|Missing character:|^!' build/questions.log build/answers.log; then exit 1; fi
```

本轮试题册73页、解析册132页，220项计算及有限样本核验通过，205页渲染，240个原题框完整。全书6577个数学环境已建立源码清单，280个计分单元已进行编辑难度终评。`python3 review_final.py` 可重建公式、难度与相似候选清单；`build_index.py` 可重建考点索引。冲刺卷粗估作答量超过180分钟，保留实际时间压力风险。编辑定稿不等于独立专家终审或考生实测，以目标院校考纲为准。远端同步以实际提交核验为准。
