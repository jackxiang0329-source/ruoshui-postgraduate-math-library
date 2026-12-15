#!/usr/bin/env python3
# coding: utf-8
"""Re-typeset the two proof-problem series from their original LaTeX chapter sources.

No mathematical statements are synthesized. Every extracted numbered source question
and proof is retained verbatim, except for stripping leading/trailing white space.
Thematic grouping is based on deterministic title-based classification with a
fixed original-number fallback, then both parts use the same grouping.
"""
from __future__ import annotations
import argparse, collections, csv, dataclasses, json, re
from pathlib import Path

@dataclasses.dataclass
class Problem:
    id: int
    title: str
    scope: str
    question: str
    solution: str
    source: str
    category: int = -1
    confidence: int = 0

GAOSHU_TOPICS = [
    ('极限、连续与渐近分析','极限的存在性、连续性与渐近性质'),
    ('一元微分学与函数性质','导数、单调性、反函数及中值方法'),
    ('不等式、凸性与极值','函数不等式、最值与凸性方法'),
    ('定积分与反常积分','积分计算、估计及收敛性'),
    ('参数积分与积分算子','含参积分、积分核与函数性质'),
    ('常微分方程与迭代','微分方程、初边值问题和递推'),
    ('多元微分与优化','偏导、可微性、Hessian 与极值'),
    ('重积分与区域变换','二重积分、三重积分与坐标变换'),
    ('曲线曲面积分与向量场','Green、Gauss、Stokes 与场论'),
    ('数项级数、幂级数与傅里叶','收敛级数、幂级数与正交展开'),
]
LINEAR_TOPICS = [
    ('行列式与矩阵运算','行列式、伴随、逆矩阵及矩阵恒等式'),
    ('线性方程组、秩与空间','线性相关、秩、零空间与可解性'),
    ('特征值、相似与矩阵多项式','谱、对角化与矩阵幂'),
    ('二次型与正定矩阵','正定性、合同变换与谱不等式'),
    ('正交矩阵与投影结构','正交性、投影、Gram 矩阵及分解'),
    ('概率事件与离散计数','事件、独立性、抽样与概率计数'),
    ('离散随机变量及其分布','二项、泊松、几何和离散模型'),
    ('连续分布与随机变量变换','密度、连续分布、变换与次序统计量'),
    ('数字特征与概率不等式','矩、期望、方差、协方差与概率界'),
    ('参数估计与样本统计量','无偏估计、极大似然、方差与风险'),
    ('区间估计与假设检验','置信区间、检验与统计推断'),
]

# Higher weight given to explicitly defining title tokens; avoid decoding math text.
G_RULES = [
    [(r'极限|渐近|收敛速率|连续|间断|无穷小|趋近|一致收敛|局部极限',6),(r'函数序列|收敛核|渐近尺度|逼近|迭代极限|数列',3)],
    [(r'中值|导数|求导|反函数|单调|微分中值|切线|可导性|可微性质|导函数',6),(r'导数估计|函数方程|割线|泰勒|Taylor|插值',3)],
    [(r'不等式|最佳界|最优|严格凸|凸性|Jensen|凹性|凸函数|最值|极大|极小|极值|比较原理',6),(r'取等|符号|最优界|平方结构|单调性',2)],
    [(r'反常积分|定积分|积分恒等式|求积|积分余项|积分比较|积分精确|积分值|积分收敛',6),(r'积分|分部积分|对数积分|三角积分',2)],
    [(r'含参积分|参数积分|积分算子|积分核|积分变换|积分号下|积分映射|积分参数|参数求导|Beta|Gamma',7),(r'卷积|核函数|积分与参数',2)],
    [(r'微分方程|初值|边值|常系数方程|振荡方程|方程解|解的唯一|Logistic|Euler型|迭代|差分方程|稳定性|耗散|阻尼',6),(r'线性方程|方程的稳定|边界条件|周期解',2)],
    [(r'偏导|多元|Hessian|梯度|隐函数|可微|驻点|曲率|矩阵化偏导|二元函数|三元函数|极坐标函数',6),(r'二阶微分|方向导数|可微性|凸性',2)],
    [(r'重积分|二重积分|三重积分|区域|Jacobian|极坐标|坐标变换|球坐标|形心|几何矩|双变量|椭圆|菱形|圆盘',6),(r'面积|体积|对称积分|积分几何',2)],
    [(r'曲线积分|曲面积分|通量|环流|旋度|散度|Green|Gauss|Stokes|保守场|向量场|平面场|空间场|梯度场|闭曲面|有向曲面',9),(r'路径无关|势函数|流量|法向',3)],
    [(r'级数|幂级数|傅里叶|Fourier|正交能量|数项|交错|收敛半径|判别法|无穷和|正交展开|生成函数|乘积级数',8),(r'正项|傅里叶系数|离散分部积分|三角多项式',3)],
]
L_RULES = [
    [(r'行列式|伴随|逆矩阵|可逆|矩阵恒等式|矩阵方程|矩阵乘法|矩阵幂次',6),(r'分块矩阵|Kronecker|矩阵秩一更新',2)],
    [(r'线性方程组|零空间|核空间|秩|线性相关|向量组|维数|可解|解空间|列空间|行空间',6),(r'子空间|线性映射|线性变换|行列空间',3)],
    [(r'特征值|特征向量|谱|相似|对角化|最小多项式|矩阵多项式|矩阵幂|幂零|特征多项式',7),(r'特征空间|特征根|特征结构|矩阵函数',3)],
    [(r'正定|半正定|二次型|合同|Schur|正反|范数界|谱不等式|极小二乘|最小二乘',7),(r'正定性|半正定性|不定性|惯性指数|正谱',3)],
    [(r'正交|投影|Gram|内积|奇异值|正交分解|酉|旋转|反射',7),(r'向量几何|空间直和|夹角|投影矩阵',3)],
    [(r'事件|独立事件|条件独立|抽样|抽签|计数|组合概率|随机图|全未发生|排列|生日|盒子|投票',7),(r'概率界|二项试验|随机模型',2)],
    [(r'二项|泊松|Poisson|几何|Bernoulli|离散|超几何|负二项|等待|随机计数|随机整数|离散均匀|分流',7),(r'相邻|独立样本计数|最大值',2)],
    [(r'连续分布|联合密度|密度|指数分布|正态|均匀分布|次序统计|条件密度|连续随机|变换分布|分布函数|独立指数',7),(r'变量变换|连续总体|三角域|平方变换',3)],
    [(r'方差|期望|均值|协方差|相关|矩|大数律|概率不等式|切比雪夫|Markov|积分期望|母函数|全方差',5),(r'期望等待|尾概率|协方差区间|风险函数',2)],
    [(r'无偏|估计量|极大似然|MLE|点估计|样本均值|样本方差|参数估计|估计|风险|统计量|充分|效率|偏差',8),(r'参数函数|最大似然|样本成功|样本总数',3)],
    [(r'置信|区间估计|假设检验|检验|覆盖|置信区间|显著性|枢轴|中位数检验|检验统计量|拒绝域',8),(r'推断|区间|检验功效|单侧|双侧',3)],
]

def score(text: str, rules: list[tuple[str,int]]) -> int:
    return sum(weight for regexp,weight in rules if re.search(regexp,text,re.I))

G_OVERRIDES = {
  505:5, 523:1, 524:5, 550:5, 553:1, 575:6, 584:8, 615:7,
  637:8, 638:8, 664:4, 710:4, 724:7, 736:3, 748:1, 762:5,
  764:5, 765:5, 789:9, 813:5, 845:9, 864:5, 887:9, 890:9,
  898:1, 906:4, 935:9, 521:9, 524:5, 568:5, 545:5,
  534:1, 612:6, 547:8, 557:3, 542:3, 596:8,
  528:3, 626:1, 655:3, 742:1, 818:3, 831:7, 856:3, 859:7, 894:4, 907:3, 938:9, 957:3, 959:4, 960:1, 992:5,

}
L_OVERRIDES = {
  506:1, 517:7, 528:0, 535:9, 554:0, 580:5, 604:0,
  607:2, 611:2, 651:0, 670:2, 683:7, 685:7, 693:5, 733:7,
  749:9, 813:0, 819:0, 820:3, 832:7, 835:7, 860:2, 892:7,
  902:0, 917:2, 928:6, 513:6, 697:10, 699:10, 738:10,
  597:10, 843:10, 621:6, 523:8,
  937:9, 943:7,

}

def choose(p: Problem, kind: str) -> tuple[int,int]:
    overrides = G_OVERRIDES if kind=='gaoshu' else L_OVERRIDES
    if p.id in overrides:
        return overrides[p.id], 99
    # Nonlinear topics grouped by title first; source theorem body not used to drive generic math semantics.
    if kind=='linear':
        if '线代' in p.scope: valid=range(0,5)
        elif '数理统计' in p.scope: valid=range(9,11)
        else: valid=range(5,9)
        rules=L_RULES
    else:
        valid=range(0,len(G_RULES));rules=G_RULES
    scores={i:score(p.title,rules[i]) for i in valid}
    top=max(scores.values())
    if top<1:
        # last resort lexical category: searches entire short question with low strength
        scores={i:score(p.question[:220],rules[i])//3 for i in valid}
        top=max(scores.values())
    winners=[i for i,s in scores.items() if s==top]
    # Prioritize highly distinctive over generic, and put ambiguous problem into first well-matched chapter.
    return winners[0],top

def iter_source_batches(folder: Path):
    """Yield active file, historical batch name, and exact batch text.
    Consolidation markers are provenance only, not mathematical content.
    """
    seen = set()
    for path in sorted((folder / "chapters").glob("*.tex")):
        source = path.read_text(encoding="utf-8")
        if re.fullmatch(r"\d{3}-新增.+\.tex", path.name):
            if path.name in seen:
                raise ValueError(f"duplicate source batch: {path}")
            seen.add(path.name)
            yield path, path.name, source
            continue
        if not re.fullmatch(r"\d{3}-扩展证明题-\d+至\d+\.tex", path.name):
            raise ValueError(f"unexpected proof source filename: {path}")
        name = None
        lines = []
        count = 0
        for line in source.splitlines(keepends=True):
            match = re.fullmatch(r"% (BEGIN|END) PROOF BATCH: (\d{3}-新增[^/\r\n]+\.tex)\r?\n?", line)
            if match:
                kind, label = match.groups()
                if kind == "BEGIN":
                    if name is not None or label in seen:
                        raise ValueError(f"nested or duplicate source batch: {label}")
                    name, lines = label, []
                else:
                    if name != label:
                        raise ValueError(f"mismatched source batch: {label}")
                    seen.add(label)
                    count += 1
                    yield path, name, "".join(lines)
                    name, lines = None, []
            elif line.startswith(("% BEGIN PROOF BATCH:", "% END PROOF BATCH:")):
                raise ValueError(f"malformed batch marker: {path}")
            elif name is not None:
                lines.append(line)
            elif line.strip():
                raise ValueError(f"untracked content outside source batch: {path}")
        if name is not None or not count:
            raise ValueError(f"incomplete source batch file: {path}")


def parse_book(folder:Path,kind:str)->list[Problem]:
    out=[]
    for path, historical_name, s in iter_source_batches(folder):
        ms=list(re.finditer(r'\\section\*\{例\s*(\d+)\\quad\s*([^}]+)\}',s))
        for i,m in enumerate(ms):
            end=ms[i+1].start() if i+1<len(ms) else len(s)
            block=s[m.end():end]
            q=block.find(r'\paragraph{题目}')
            pr=block.find(r'\paragraph{证明}')
            if q<0 or pr<0:raise ValueError(f'Missing paragraphs {path} {m[1]}')
            pre=block[:q]
            sm=re.search(r'\\textbf\{(?:适用|卷种)[：:]\}\s*([^；\\]+)',pre)
            if not sm:raise ValueError(f'Missing scope {path} {m[1]}')
            question=block[q+len(r'\paragraph{题目}'):pr].strip()
            solution=block[pr+len(r'\paragraph{证明}'):].strip()
            # No content edits. Trim whitespace only.
            p=Problem(int(m[1]),m[2],sm.group(1).strip(),question,solution,path.name)
            p.category,p.confidence=choose(p,kind)
            out.append(p)
    ids=[p.id for p in out]
    if len(out)!=500 or sorted(ids)!=list(range(501,1001)):
        raise ValueError(f'Expected exactly one source per 501..1000 in {folder}: {len(out)}')
    return out

ACCENT_HIGH='166874' # deep teal
ACCENT_LINEAR='753E64' # muted aubergine

TEMPLATE_HEAD=r'''\documentclass[UTF8,11pt,a4paper,twoside,openany]{ctexbook}
\usepackage[inner=27mm,outer=23mm,top=29mm,bottom=28mm,headheight=23pt,headsep=8mm,footskip=12mm]{geometry}
\usepackage{fontspec}
\setmainfont{EB Garamond}
\setsansfont{Noto Sans}
\setCJKmainfont{Noto Serif CJK SC}
\setCJKsansfont{Noto Sans CJK SC}
\usepackage{amsmath,amssymb,amsthm,mathtools}
\usepackage[protrusion=false]{microtype}
\usepackage{needspace,enumitem,booktabs,array,xcolor,tikz,fancyhdr,tcolorbox,hyperref,emptypage}
\tcbuselibrary{skins,breakable}
\usetikzlibrary{calc,patterns.meta,decorations.pathmorphing}
\definecolor{ink}{HTML}{192734}
\definecolor{accent}{HTML}{!ACCENT!}
\definecolor{muted}{HTML}{66757E}
\definecolor{soft}{HTML}{F3F7F7}
\definecolor{linecolor}{HTML}{DDE5E6}
\hypersetup{colorlinks=true,linkcolor=accent,urlcolor=accent,pdfauthor={三千弱水},pdftitle={!TITLE!：第501—1000题}}
\setlength{\parindent}{2em}
\setlength{\parskip}{2.2pt plus .3pt}
\linespread{1.13}
\emergencystretch=2em
\setlength{\skip\footins}{12pt}
\allowdisplaybreaks[1]
\setlist{nosep,topsep=3pt}
\renewcommand{\arraystretch}{1.28}
\ctexset{
  chapter={
    format={\huge\bfseries\color{ink}},
    name={第,章},
    aftername={\quad},
    beforeskip=12pt,
    afterskip=23pt
  },
  part={format={\Huge\bfseries\color{ink}}}
}
\renewcommand{\theHchapter}{\arabic{part}.\arabic{chapter}}
\fancypagestyle{mainstyle}{%
\fancyhf{}
\fancyhead[LE]{\footnotesize\sffamily\textcolor{muted}{!SHORTTITLE!}}
\fancyhead[RO]{\footnotesize\sffamily\textcolor{muted}{\nouppercase{\leftmark}}}
\fancyfoot[LE,RO]{\sffamily\small\textcolor{muted}{\thepage}}
\renewcommand{\headrulewidth}{.32pt}
\renewcommand{\headrule}{\hbox to\headwidth{\color{linecolor}\leaders\hrule height \headrulewidth\hfill}}
}
\pagestyle{mainstyle}
\newcommand{\TopicIntro}[1]{%
  \noindent\begin{tcolorbox}[enhanced,colback=soft,colframe=soft,boxrule=0pt,sharp corners,
   borderline west={2pt}{0pt}{accent},left=11pt,right=11pt,top=8pt,bottom=8pt]
   \small\sffamily\textcolor{muted}{#1}
  \end{tcolorbox}\vspace{5pt}
}
\newcommand{\ProblemHeader}[3]{%
  \Needspace{8\baselineskip}%
  \par\vspace{9pt}%
  \noindent\hypertarget{prob:#1}{}%
  \colorbox{accent}{\textcolor{white}{\bfseries\sffamily\strut\, #1\,}}%
  \hspace{9pt}{\bfseries\color{ink}#2}\par\vspace{4pt}%
  \noindent{\footnotesize\sffamily\textcolor{muted}{#3}}\hfill
  {\footnotesize\sffamily\hyperlink{sol:#1}{\textcolor{accent}{查看证明\,$\triangleright$}}}\par\vspace{3pt}%
  \noindent{\color{linecolor}\rule{\linewidth}{.48pt}}\par\smallskip
}
\newcommand{\SolutionHeader}[3]{%
  \Needspace{8\baselineskip}%
  \par\vspace{11pt}%
  \noindent\hypertarget{sol:#1}{}\phantomsection\label{sol:#1}%
  \colorbox{accent}{\textcolor{white}{\bfseries\sffamily\strut\, #1\,}}%
  \hspace{9pt}{\bfseries\color{ink}#2}\par\vspace{4pt}%
  \noindent{\footnotesize\sffamily\textcolor{muted}{#3}}\hfill
  {\footnotesize\sffamily\hyperlink{prob:#1}{\textcolor{accent}{$\triangleleft$\,返回习题}}}\par\vspace{3pt}%
  \noindent{\color{linecolor}\rule{\linewidth}{.48pt}}\par\smallskip
}
\newcommand{\ProofMark}{\par\hfill\textcolor{accent}{$\square$}\par}
\newcommand{\SeriesPart}[2]{\cleardoublepage\part{#1}\setcounter{chapter}{0}\addtocontents{toc}{\protect\vspace{4pt}}\markboth{#2}{#2}}
\newcommand{\SeriesChapter}[4]{%
  \chapter{#1}\markboth{#2\,·\,#1}{#2\,·\,#1}%
  \TopicIntro{#3\quad\textcolor{accent}{\textbf{#4 道证明题}}}
}
\begin{document}
\frontmatter
!COVER!
\cleardoublepage
\thispagestyle{empty}
\vspace*{37mm}
\begin{center}
{\Large\sffamily\bfseries\color{ink}!TITLE!}\\[13pt]
{\color{accent}\rule{18mm}{1.4pt}}\\[13pt]
{\large\sffamily\color{muted}第 501—1000 题}\par
\end{center}
\vfill
\begin{center}
{\small\color{muted}资料整理\quad 三千弱水}\\[5pt]
{\small\color{muted}2026年11月\quad 专题重排版}
\end{center}
\cleardoublepage
!PREFACE!
\cleardoublepage
\chapter*{阅读说明}
\addcontentsline{toc}{chapter}{阅读说明}
本册按知识专题组织第501至1000号证明题，共500题。为便于独立思考，习题与证明分别编排，保持原始题号不变。

\smallskip
\noindent\textbf{习题篇}\quad 先按专题阅读题面并尝试自行证明；每题标题旁附有“查看证明”链接。

\smallskip
\noindent\textbf{解析篇}\quad 按相同章节顺序展示对应证明，题号与习题篇一一对应，可通过“返回习题”链接跳转。

\smallskip
\noindent\textbf{范围说明}\quad 本册完整保留现有扩展题第501—1000题。附录按真实试卷信息独立收录考研及全国大学生数学竞赛证明题，其中2026年第十八届部分为用户整理版来源，尚待与官方原卷交叉核验。两部参考原书的完整底稿未取得，原书习题目前仍未并入。

\vfill
\noindent{\color{linecolor}\rule{\linewidth}{.7pt}}\par
{\small\color{muted}本册按现有题库源文件进行结构与版式重排。数学命题、结论、证明文本及其学术质量的最终判断，应以逐题复核为准。}
\cleardoublepage
{\hypersetup{linkcolor=ink}\tableofcontents}
\cleardoublepage
\mainmatter
'''

COVER = r'''\begin{titlepage}
\thispagestyle{empty}
\begin{tikzpicture}[remember picture,overlay]
  \fill[ink] (current page.south west) rectangle (current page.north east);
  \fill[accent] ([xshift=-13mm]current page.north east) rectangle (current page.south east);
  \draw[white,opacity=.13,line width=.7pt] ([xshift=20mm,yshift=-30mm]current page.north east)
    circle[radius=64mm];
  \draw[white,opacity=.19,line width=.7pt] ([xshift=20mm,yshift=-30mm]current page.north east)
    circle[radius=45mm];
  \draw[white,opacity=.23,line width=.7pt] ([xshift=20mm,yshift=-30mm]current page.north east)
    circle[radius=24mm];
  \draw[white,opacity=.12,line width=.55pt] ([xshift=65mm,yshift=48mm]current page.south west) -- ([xshift=170mm,yshift=85mm]current page.south west);
  \draw[white,opacity=.12,line width=.55pt] ([xshift=65mm,yshift=72mm]current page.south west) -- ([xshift=170mm,yshift=109mm]current page.south west);
  \draw[white,opacity=.12,line width=.55pt] ([xshift=65mm,yshift=96mm]current page.south west) -- ([xshift=170mm,yshift=133mm]current page.south west);
  \node[anchor=north west,text=white,opacity=.65,font=\sffamily\scriptsize] at ([xshift=29mm,yshift=-29mm]current page.north west) {THE PROOF SERIES \quad / \quad 2026};
  \node[anchor=south east,text=white,opacity=.10,font=\bfseries,scale=7] at ([xshift=-25mm,yshift=45mm]current page.south east) {$\sum$};
  \draw[accent,line width=2.1pt] ([xshift=28mm,yshift=-71mm]current page.north west) -- ([xshift=55mm,yshift=-71mm]current page.north west);
  \node[anchor=south west,text=white,opacity=.8,font=\sffamily\small] at ([xshift=29mm,yshift=28mm]current page.south west) {PROBLEMS \quad \& \quad COMPLETE PROOFS};
  \node[anchor=south east,text=white,opacity=.7,font=\sffamily\small] at ([xshift=-28mm,yshift=28mm]current page.south east) {!EDITION!};
\end{tikzpicture}\par
\vspace*{72mm}
{\raggedright\color{white}
{\sffamily\large\bfseries 证明题专题集}\par\vspace{8mm}
{\fontsize{39}{53}\selectfont\bfseries !TITLELINE!}\par\vspace{9mm}
{\sffamily\Large\bfseries 原有扩展篇保留 · 历年真题附录}\par\vspace{16mm}
{\color{white!62}\rule{.79\linewidth}{.7pt}}\par\vspace{9mm}
{\large\sffamily\bfseries 分章练习 \quad / \quad 解析对照}\par\vspace{4mm}
{\small\sffamily\color{white!72}习题篇与解析篇分置 · 原题号一一对应}\par
}
\end{titlepage}
'''

def latex_escape(s:str)->str:
    # titles already human-readable, but can include TeX commands and unescaped special chars.
    return s

def read_book_preface(folder: Path) -> str:
    """Read the exact marked preface from the active book master."""
    source = (folder / "main.tex").read_text(encoding="utf-8")
    start = "% BEGIN BOOK PREFACE\n"
    end = "% END BOOK PREFACE"
    if source.count(start) != 1 or source.count(end) != 1:
        raise ValueError(f"{folder}: missing or duplicate preface markers")
    body = source.split(start, 1)[1].split(end, 1)[0]
    if not body.strip():
        raise ValueError(f"{folder}: empty preface")
    return body

def make_book(problems:list[Problem],kind:str,preface:str,appendices:dict[str,list[str]],originals:list[str])->str:
    topics=GAOSHU_TOPICS if kind=='gaoshu' else LINEAR_TOPICS
    chapter_counts=collections.Counter(p.category for p in problems)
    title='高等数学证明题' if kind=='gaoshu' else '线性代数与概率统计证明题'
    titleline=r'高等数学\\[2mm]证明题' if kind=='gaoshu' else r'线性代数\\[2mm]与概率统计证明题'
    cover=COVER.replace('!TITLELINE!',titleline).replace('!EDITION!','VOL. 01  /  ANALYSIS' if kind=='gaoshu' else r'VOL. 02  /  ALGEBRA \& PROBABILITY')
    s=TEMPLATE_HEAD.replace('!ACCENT!',ACCENT_HIGH if kind=='gaoshu' else ACCENT_LINEAR).replace('!TITLE!',title).replace('!SHORTTITLE!','高等数学证明题｜开放式汇编' if kind=='gaoshu' else '线代与概率统计证明题｜开放式汇编').replace('!COVER!',cover).replace('!PREFACE!',preface)
    # Verified full-original records may be integrated later without touching existing chapters.
    # This section is intentionally absent until substantive, source-checked material exists.
    if originals:
        s += r'\SeriesPart{原著习题及解析}{原著习题及解析}' + '\n'
        for original in originals:
            s += original.strip() + '\n\n'
    for part,header_macro in [('习题篇','\\ProblemHeader'),('解析篇','\\SolutionHeader')]:
        s+=f"\\SeriesPart{{{part}}}{{{part}}}\n"
        for i,(name,desc) in enumerate(topics):
            k=i+1
            s+=f"\\SeriesChapter{{{name}}}{{第{k}章}}{{{desc}}}{{{chapter_counts[i]}}}\n"
            group=sorted((p for p in problems if p.category==i),key=lambda p:p.id)
            for p in group:
                # Avoid \\textbf status text from original. We only extract math question/solution.
                section=p.question if part=='习题篇' else p.solution
                section=section.strip()
                s+=f'{header_macro}{{{p.id}}}{{{latex_escape(p.title)}}}{{{latex_escape(p.scope)}}}\n'
                s+=section+'\n'
                if part=='解析篇':s+='\\ProofMark\n'
                s+='\n'
        s+='\\cleardoublepage\n'
    if any(appendices.values()):
        s += r'\appendix' + '\n'
        s += r'\part{历年真题证明题附录}' + '\n'
        for group, title in [
            ('kaoyan', '全国硕士研究生招生考试证明题真题'),
            ('cmc', '全国大学生数学竞赛证明题真题'),
        ]:
            if appendices[group]:
                s += r'\chapter{' + title + '}' + '\n'
                marked_2026_source_tier = False
                for text_block in appendices[group]:
                    if not marked_2026_source_tier and '第十八届全国大学生数学竞赛初赛' in text_block:
                        s += r'\section*{2026年第十八届初赛（用户整理版；待官方原卷独立复核）}' + '\n'
                        marked_2026_source_tier = True
                    s += text_block.strip() + '\n\n'
        s += r'\cleardoublepage' + '\n'
    s+='\\backmatter\n'
    s+='\\chapter*{题号索引}\n\\addcontentsline{toc}{chapter}{题号索引}\n'
    s+='\\noindent 原有扩展篇题号保留501—1000；历年真题附录保留赛年、届次、原题号并列明来源核验等级。可通过PDF搜索功能查找对应题号或证明。\\par\n'
    s+='\\vfill\\noindent\\textcolor{muted}{\\small 全书结构与版式重新编排，数学题面与证明依据原有LaTeX文本。}\n'
    s+='\\end{document}\n'
    return s

def read_exam_sources(folder: Path):
    """Map historical appendix entry paths to their current TeX source."""
    index = (folder / "appendix.tex").read_text(encoding="utf-8")
    records = json.loads((folder / "appendix.json").read_text(encoding="utf-8"))
    if records.get("layout") != "embedded-exam-source-v1":
        raise ValueError("unsupported appendix layout; historical split sources are archived")
    blocks = {}
    name, lines = None, []
    for line in index.splitlines(keepends=True):
        marker = re.fullmatch(r"% (BEGIN|END) EXAM SOURCE: ((?:cmc|kaoyan)/[^/\r\n]+\.tex)\r?\n?", line)
        if marker:
            kind, label = marker.groups()
            if kind == "BEGIN":
                if name is not None or label in blocks:
                    raise ValueError("nested or duplicated exam source: " + label)
                name, lines = label, []
            else:
                if name != label:
                    raise ValueError("mismatched exam source: " + label)
                blocks[name] = "".join(lines)
                name, lines = None, []
        elif line.startswith(("% BEGIN EXAM SOURCE:", "% END EXAM SOURCE:")):
            raise ValueError("invalid exam source marker")
        elif name is not None:
            lines.append(line)
    if name is not None or not blocks:
        raise ValueError("unclosed or missing exam source")
    if re.search(r"\\(?:input|include)\s*\{appendices/", index):
        raise ValueError("unexpected external appendix input")
    return blocks


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--source-root',default=str(Path(__file__).resolve().parents[1] / 'books'))
    ap.add_argument('--out-dir',default=str(Path(__file__).resolve().parents[1] / 'build' / 'proof1000_publishing'))
    args=ap.parse_args()
    root=Path(args.source_root)
    dest=Path(args.out_dir);dest.mkdir(parents=True,exist_ok=True)
    for slug,kind in [('gaoshu-zhengming-1000','gaoshu'),('xiandai-gaitong-zhengming-1000','linear')]:
        ps=parse_book(root/slug,kind)
        original_dir=root/slug/'original'/'verified'
        original_sources=[p.read_text(encoding='utf-8') for p in sorted((original_dir/'chapters').glob('*.tex'))]
        appendix_blocks = read_exam_sources(root/slug)
        appendix_sources = {
            part: [body for name, body in sorted(appendix_blocks.items()) if name.startswith(part + "/")]
            for part in ('kaoyan', 'cmc')
        }
        data=make_book(ps,kind,read_book_preface(root/slug),appendix_sources,original_sources)
        print(kind,'original_verified_files',len(original_sources),
              'kaoyan_appendix',len(appendix_sources['kaoyan']),
              'cmc_appendix',len(appendix_sources['cmc']))
        out=dest/('高等数学证明题_专题分章_习题解析分离.tex' if kind=='gaoshu' else '线性代数与概率统计证明题_专题分章_习题解析分离.tex')
        out.write_text(data,encoding='utf-8')
        mp=dest/('gaoshu_classification.csv' if kind=='gaoshu' else 'linear_classification.csv')
        with mp.open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f);w.writerow(['id','topic','chapter','confidence','scope','source_file'])
            for p in sorted(ps,key=lambda x:x.id):
                topics=GAOSHU_TOPICS if kind=='gaoshu' else LINEAR_TOPICS
                w.writerow([p.id,p.title,topics[p.category][0],p.confidence,p.scope,p.source])
        c=collections.Counter(p.category for p in ps)
        print(kind,'total',len(ps),'chapters',[(i+1,n,c[i]) for i,(n,_) in enumerate(GAOSHU_TOPICS if kind=='gaoshu' else LINEAR_TOPICS)],'source bytes',len(data))
        print('  low confidence',[(p.id,p.title) for p in ps if p.confidence<2][:25])
        print('  file',out)

if __name__=='__main__':main()
