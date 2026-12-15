# 考研数学原创模拟十五套卷

数学一、二、三各五套，共15套330题，每套150分，建议180分钟。统一公众号水印：三千弱水杂谈。

## 标题居中版源码与 PDF 状态

**2026-12-03 全考点复核：** 在上一版差异化命题基础上再次实质替换16题，逐题建立330题主章节及细分考点映射；详见[全考点专项](QA.md#all-points-review-10)。15组数学验证、双册三遍编译通过；本次将标题居中版的15份试卷原稿、统一合订与数学验证脚本及质检记录原位同步至主分支。下表链接的仓库 PDF 仍是旧版历史产物，等待实际构建验收后更新；本地标题居中版试题册93页、解析册80页。

|册别|内容|仓库产物状态|
|---|---|---:|
|[试题册](build/%E8%80%83%E7%A0%94%E6%95%B0%E5%AD%A6%E5%8E%9F%E5%88%9B%E6%A8%A1%E6%8B%9F%E5%8D%81%E4%BA%94%E5%A5%97%E5%8D%B7-%E8%AF%95%E9%A2%98%E5%86%8C.pdf)|数学一、二、三全部15套试题，不含答案与解析|旧版待构建|
|[解析册](build/%E8%80%83%E7%A0%94%E6%95%B0%E5%AD%A6%E5%8E%9F%E5%88%9B%E6%A8%A1%E6%8B%9F%E5%8D%81%E4%BA%94%E5%A5%97%E5%8D%B7-%E8%A7%A3%E6%9E%90%E5%86%8C.pdf)|15套参考答案、详细解析和评分|旧版待构建|

两册分别使用统一封面、前言和目录；前言说明考纲边界、差异化命题思路及限时模拟、对照订正、查漏补缺的使用方式；各自连续页码，按数学一至三、第一至第五套编排。前言中注明 Gemini、GPT、DeepSeek 综合辅助整理；公众号水印在正文下方的背景图层。

**前言更新：** 仅调整合订生成器的前置说明页及目录标题，全部题干、答案、解析和评分保持不变；双册三遍重新编译，正文PDF文本逐字一致。见[前言修订记录](QA.md#preface-update-11)。

## 编译

在本目录运行（需中文XeLaTeX及texlive-fonts-recommended）：

```bash
python3 verify.py --set all --assemble /tmp/questions.tex --volume questions
python3 verify.py --set all --assemble /tmp/answers.tex --volume answers
cd /tmp
for book in questions answers; do
  for run in 1 2 3; do
    xelatex -interaction=nonstopmode -halt-on-error -file-line-error "$book.tex" || exit 1
  done
done
```

各套原稿为唯一数学内容来源，合订时逐字核对题目、选项、解析和答案表。全套数学门禁另运行 `python3 verify.py --set all`。

|科目|原稿|
|---|---|
|数学一|[第一套](math1-set01.tex) · [第二套](math1-set02.tex) · [第三套](math1-set03.tex) · [第四套](math1-set04.tex) · [第五套](math1-set05.tex)|
|数学二|[第一套](math2-set01.tex) · [第二套](math2-set02.tex) · [第三套](math2-set03.tex) · [第四套](math2-set04.tex) · [第五套](math2-set05.tex)|
|数学三|[第一套](math3-set01.tex) · [第二套](math3-set02.tex) · [第三套](math3-set03.tex) · [第四套](math3-set04.tex) · [第五套](math3-set05.tex)|

## 质量与历史

- 本地新版两册为93页和80页，共173页，最终严格日志及水印文本检查通过。
- 现行20文件，原15份过时PDF保留于[历史快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/70076958b7cf79eb92cdf90b974840eab9c28250/books/original-mock-15/build)，不再重复存放。
- 本地源码结构、题号、速查答案、评分一致性、15组数学计算、双册编译与最终日志均通过；全页渲染及部分页面缩略图抽查完成，仍需完整官方考纲逐条认证、独立专家审校及全文逐字符目视核查。
- [最新双册重新编译记录](QA.md#final-audit-26)；[上一版记录](QA.md#final-audit-25)；[统一历史证据](QA.md#build-evidence)。



当前源码版本（标题居中版）：前言与各级科目、套次、题型标题统一居中，正文维持中文段落习惯及数学题悬挂对齐；双册三遍编译通过。
