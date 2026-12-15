#!/usr/bin/env python3
"""专业课二十套卷结构、评分与标签核对；不替代数学证明复核。"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
def require(ok, message):
    if not ok:
        raise SystemExit(message)

def group(s, p):
    while p < len(s) and s[p].isspace():
        p += 1
    require(p < len(s) and s[p] == "{", "缺少宏参数")
    start = p + 1
    p += 1
    depth = 1
    while p < len(s) and depth:
        if s[p-1] != "\\":
            depth += (s[p] == "{") - (s[p] == "}")
        p += 1
    require(depth == 0, "宏参数未闭合")
    return s[start:p-1], p

def math_check(s, tag):
    stack = []
    for m in re.finditer(r"\\(begin|end)\{([^}]+)\}|\\(\[|\])", s):
        name = m[2] or "display"
        if m[1] == "begin" or m[3] == "[":
            stack.append(name)
        else:
            require(bool(stack) and stack.pop() == name, tag + " 公式环境错配")
    require(not stack and len(re.findall(r"(?<!\\)\$", s)) % 2 == 0, tag + " 公式界符未闭合")

def main():
    qa = json.loads((ROOT / "qa.json").read_text(encoding="utf-8"))
    main_tex = (ROOT / "main.tex").read_text(encoding="utf-8")
    files = re.findall(r"\\input\{(chapters/[^}]+)\}", main_tex)
    require(files == [c["file"] for c in qa["chapters"]], "主文件与章索引不一致")
    seen, tags, subtopics = set(), set(), set()
    proof_count = 0
    algebra_count = 0
    calc_count = 0
    total_exams = 0
    for c in qa["chapters"]:
        source = (ROOT / c["file"]).read_text(encoding="utf-8")
        exams = source.split(r"\exam{")[1:]
        require(len(exams) == len(c["exams"]) == 10, "套数错误")
        for j, (exam, meta) in enumerate(zip(exams, c["exams"]), 1):
            tier = "基础" if j <= 4 else "强化" if j <= 7 else "冲刺"
            require(meta.get("tier") == tier and exam.split("}",1)[0].endswith("（"+tier+"）"), "难度层级或套次标题不一致")
            matches = list(re.finditer(r"\\Q(?=\{)", exam))
            require(len(matches) == len(meta["questions"]) == 12, "题数错误")
            points = 0
            for k, (m, q) in enumerate(zip(matches, meta["questions"]), 1):
                p = m.end()
                fields = []
                for _ in range(4):
                    val, p = group(exam, p)
                    fields.append(val)
                score, tag, stem, solution = fields
                require(int(score) == q["points"] and tag == q["topic"] and k == q["number"], "台账题位不匹配")
                require(bool(stem.strip()) and bool(solution.strip()), "空题目或解答")
                rubric = [int(x) for x in re.findall(r"\\step\{(\d+)\}", solution)]
                require(rubric == q["rubric"] and sum(rubric) == int(score), tag + " 评分错误")
                if c["subject"] == "数学分析":
                    if k == 1:
                        require(q["type"] == "计算综合" and int(score) == 25 and rubric == [5]*5, "计算题分值错误")
                        require(re.findall(r"\\subcalc\{(\d+)\}", stem) == list("12345"), "计算小题序号错误")
                        require([i["category"] for i in q["subitems"]] == ["数列极限","函数极限","不定积分","定积分","级数"], "计算类别错误")
                        require(all(i["points"] == 5 and i["topic"] not in subtopics for i in q["subitems"]), "计算考点重复或分值错误")
                        subtopics.update(i["topic"] for i in q["subitems"])
                        score_blocks = list(re.finditer(r"\\calcscore(?=\{)", solution))
                        require(len(score_blocks) == 5, "缺少计算小题详细评分")
                        for sm, sub in zip(score_blocks, q["subitems"]):
                            pos = sm.end(); criteria = []
                            for _ in range(3):
                                criterion, pos = group(solution, pos); criteria.append(criterion)
                            require(sub["scoring_detail"] == [{"points": pt, "criterion": cr} for pt, cr in zip([2, 2, 1], criteria)], "评分细则与台账不一致")
                        calc_count += 5
                    else:
                        require(q["type"] == "证明" and "证明" in stem and int(score) == (10 if k <= 9 else 15), "证明题题型或分值错误")
                        require(len(rubric) >= 2 and all(r > 0 for r in rubric), "证明分步评分错误")
                        blocks = list(re.finditer(r"\\proofscore(?=\{)", solution))
                        require(len(blocks) == 1, tag + " 缺少证明评分细则")
                        body, _ = group(solution, blocks[0].end())
                        detail = []
                        for number, block in enumerate(re.finditer(r"\\scorepart(?=\{)", body), 1):
                            step_no, pos = group(body, block.end()); part, _ = group(body, pos)
                            require(int(step_no) == number, tag + " 评分步骤号错误")
                            criteria = []
                            for cm in re.finditer(r"\\criterion(?=\{)", part):
                                pt, cp = group(part, cm.end()); criterion, _ = group(part, cp)
                                require(int(pt) > 0 and criterion.strip(), tag + " 无效细则")
                                criteria.append({"points": int(pt), "criterion": criterion})
                            detail.append(criteria)
                        require(detail == q["proof_scoring_detail"], tag + " 证明评分与台账不一致")
                        require([sum(x["points"] for x in g) for g in detail] == rubric, tag + " 证明细则分值不匹配")
                        proof_count += 1
                else:
                    blocks = list(re.finditer(r"\\algebrascore(?=\{)", solution))
                    require(len(blocks) == 1, tag + " 缺少高代评分细则")
                    body, _ = group(solution, blocks[0].end())
                    detail = []
                    for number, block in enumerate(re.finditer(r"\\scorepart(?=\{)", body), 1):
                        step_no, pos = group(body, block.end()); part, _ = group(body, pos)
                        require(int(step_no) == number, tag + " 评分步骤号错误")
                        criteria = []
                        for cm in re.finditer(r"\\criterion(?=\{)", part):
                            pt, cp = group(part, cm.end()); criterion, _ = group(part, cp)
                            require(int(pt) > 0 and criterion.strip(), tag + " 无效细则")
                            criteria.append({"points": int(pt), "criterion": criterion})
                        detail.append(criteria)
                    require(detail == q["algebra_scoring_detail"], tag + " 高代评分与台账不一致")
                    require([sum(x["points"] for x in g) for g in detail] == rubric, tag + " 高代细则分值不匹配")
                    algebra_count += 1
                key = re.sub(r"\s+", "", stem)
                require(key not in seen and tag not in tags, tag + " 题干或细分标签重复")
                math_check(stem, tag)
                math_check(solution, tag)
                seen.add(key)
                tags.add(tag)
                points += int(score)
            require(points == meta["points"] == 150, "卷面总分错误")
            total_exams += 1
            print(f"通过：{c['subject']}第{j}套，12题，150分，分步评分一致")
    require(total_exams == qa["exam_count"] == 20 and len(seen) == len(tags) == qa["question_count"] == 240, "全书计数错误")
    require(calc_count == len(subtopics) == 50 and proof_count == 110, "数分细分题量错误")
    require(algebra_count == 120, "高代评分题数错误")
    require(not (subtopics & tags), "计算与证明标签重复")
    print("数分：50道计算小题、110道证明题；细分标签互异。")
    print("结构、评分、标签与基础 LaTeX 界符检查通过；不表示已通过独立数学复核或全文编译。")

def numeric():
    """独立符号计算与有限样本核对，不替代一般性证明。需安装 SymPy。"""
    import sympy as s
    x,y,z,t,a,b,c,d,e,f=s.symbols('x y z t a b c d e f',real=True);u,v=s.symbols('u v',positive=True);R=s.Rational;M=s.Matrix
    checks=[]
    def ck(name,condition):
     assert bool(condition),name;checks.append(name);print('PASS',name)
    def eq(a,b):return s.simplify(a-b)==0
    p=x**5-1;q=x**3-1;ck('高代1-1 Bézout',eq((1+x**3)*q-x*p,x-1) and s.rem(x**6,p)==x and s.rem(x**6,q)==1)
    ck('高代1-2 循环行列式',M([[a,b,0],[0,c,d],[f,0,e]]).det()==a*c*e+b*d*f)
    ck('高代1-3 方程组消元',eq(M([[1,1,1],[1,t,2],[1,2,t]]).det(),t*(t-2)))
    ck('高代1-5 二次型配方',eq(2*(x+y)**2+(z+y)**2+(t-1)*y*y,2*x*x+4*x*y+(2+t)*y*y+2*y*z+z*z))
    ck('高代1-8 投影误差',s.integrate((x**3-3*x/5)**2,(x,-1,1))==R(8,175))
    ck('高代2-1 无重根',s.gcd(x**4+4*x+2,4*x**3+4)==1)
    A=M([[2,-2,0,0],[-2,2,0,0],[0,0,3,-3],[0,0,-3,3]])
    ck('高代2-5 加权差平方型核样本',A.rank()==2 and A*M([[1,0],[1,0],[0,1],[0,1]])==s.zeros(4,2))
    ck('高代2-5 选点正定化样本',(A+s.diag(1,0,1,0)).is_positive_definite and (A+s.diag(1,0,0,0)).det()==0)
    ck('高代2-6 评价原像',[(g.subs(x,1),g.subs(x,-1),s.diff(g,x).subs(x,0)) for g in [(1+x**3)/2,(1-x**3)/2,x-x**3]]==[(1,0,0),(0,1,0),(0,0,1)])
    U=M([1,2,2]);A=s.eye(3)-2*U*U.T/9;ck('高代2-8 反射矩阵',A.T*A==s.eye(3) and A.det()==-1)
    p=x**5+x**4-5*x**3-x*x+8*x-4;ck('高代3-1 因式分解与重根',s.expand((x-1)**3*(x+2)**2)==p and s.diff(p,x,3).subs(x,1)==54 and s.diff(p,x,2).subs(x,-2)==-54)
    for n in range(1,7):
     A=M(n,n,lambda i,j:2 if i==j else -1 if abs(i-j)==1 else 0);ck(f'高代3-2 三对角n={n}',A.det()==n+1 and A*M([R(n-i,n+1) for i in range(n)])==s.eye(n)[:,0])
    A=M([[0,0,-2],[1,0,3],[0,1,0]]);ck('高代3-6 循环向量',A**3-3*A+2*s.eye(3)==s.zeros(3) and M.hstack(s.eye(3)[:,0],A[:,0],(A*A)[:,0]).det()==1)
    ck('高代3-8 最小二乘',M([R(1,2),-1,R(1,2)]).dot(M([R(1,2),-1,R(1,2)]))==R(3,2))
    p=1+2*x-10*x*x+7*x**3;ck('高代4-1 Hermite 插值',[p.subs(x,0),s.diff(p,x).subs(x,0),p.subs(x,1),s.diff(p,x).subs(x,1)]==[1,2,0,3])
    P=M([[1,0,0],[0,1,0],[0,1,1]]);A=M([[1,1,0],[0,1,1],[0,0,1]]);ck('高代4-6 换基',P.inv()*A*P==M([[1,1,0],[0,2,1],[0,-1,0]]) and A*M([2,3,5])==M([5,8,5]))
    ck('高代5-2 反对称行列式',eq(M([[0,a,b,c],[-a,0,d,e],[-b,-d,0,f],[-c,-e,-f,0]]).det(),(a*f-b*e+c*d)**2))
    ck('高代5-4 LU分解',M([[1,0,0],[2,1,0],[1,R(2,3),1]])*M([[2,1,3],[0,3,2],[0,0,R(8,3)]])==M([[2,1,3],[4,5,8],[2,3,7]]))
    p=t**3-2*t+3;ck('高代5-7 矩阵多项式逆',s.rem(t*(2-t*t)/3-1,p)==0 and s.rem(-(t-1)*(t*t+t-1)/2-1,p)==0)
    P=M([[R(1,2),R(1,2)],[1/s.sqrt(2),-1/s.sqrt(2)]]);ck('高代5-8 同时合同',s.simplify(P.T*s.diag(2,1)*P)==s.eye(2) and s.simplify(P.T*M([[2,2],[2,1]])*P)==s.diag(1+s.sqrt(2),1-s.sqrt(2)))
    print('TOTAL',len(checks))


def expanded_numeric():
    """新增题的独立符号计算与有限样本检查，不替代一般性证明。"""
    import sympy as s
    x,y,z,t,u,a,b,c,n=s.symbols('x y z t u a b c n', real=True)
    R=s.Rational; M=s.Matrix; checks=[]
    def ck(name,cond):
        assert bool(cond),name
        checks.append(name);print('PASS',name)
    def eq(a,b): return s.simplify(a-b)==0
    q=x*x-2*x+R(3,4)
    U=x*x*y+s.exp(x)+y*y
    ck('高代1 多项式整除',s.expand((x*x+x+1)*(x*x-x+1))==x**4+x*x+1)
    ck('高代1 向量组关系',M([t,2,t+2])==t*M([1,0,1])+2*M([0,1,1]))
    ck('高代2 实因子分解',s.expand((x*x+2*x+2)*(x*x-2*x+2))==x**4+4)
    ck('高代3 三次根检验',all((x**3-x+1).subs(x,k)!=0 for k in [-1,1]))
    ck('高代3 公共常数行列式',all(eq((a*s.eye(k)+b*s.ones(k)).det(method='domain-ge'),a**(k-1)*(a+k*b)) for k in range(2,5)))
    ck('高代4 初等变换逆',M([[1,2],[3,5]])*M([[-5,2],[3,-1]])==s.eye(2))
    ck('高代4 二阶谱',s.factor(x*x-5*x+6)==(x-2)*(x-3))
    W=M([[1,1,0,0],[0,1,1,0]]);ck('高代4 正交补',W*M([[-1,0],[1,0],[-1,0],[0,1]])==s.zeros(2))
    ck('高代6 Cramer',M([[2,1],[1,3]])*M([2,1])==M([5,5]))
    A=M([[t,1,t+1],[0,t,t]]);B=A[:,:2];V=(-B.inv()*A[:,2:]).col_join(M([[1]]));ck('高代6-4 多项式矩阵消元样本',B.det()==t*t and s.simplify(A*V)==s.zeros(2,1) and V[2]==1)
    
    for d0 in (2,3,5):
     A=M(d0,d0,lambda i,j:int(i==j+1));B=A.copy();B[0,d0-1]=1;ck(f'高代6-8 循环移位锐界 d={d0}',(A-B).rank()==1 and A**d0==s.zeros(d0) and B**d0==s.eye(d0))
    U=x+y;V=x-y;ck('高代6 交叉项消除',eq((U+3*z)**2/2-(V-z)**2/2-z*z,2*x*y+4*x*z+2*y*z+3*z*z))
    ck('高代6 有限差分',s.expand(((x+1)**2+2*(x+1)+a)-(x*x+2*x+a))==2*x+3)
    A=M([[2,2,2],[2,5,5],[2,5,9]]);L=M([[1,0,0],[1,1,0],[1,1,1]]);ck('高代7-2 累积型行列式及逆矩阵',A.det()==24 and A.inv()==L.inv().T*s.diag(R(1,2),R(1,3),R(1,4))*L.inv())
    A=M([[2,1,0],[0,2,0],[0,1,2]]);P=M([[1,0,0],[0,1,0],[1,0,1]]);ck('高代7 Jordan链',P.inv()*A*P==M([[2,1,0],[0,2,0],[0,0,2]]))
    A=M([[1,1,0],[0,2,0]]);B=M([[2,1],[1,2],[0,1]]);ck('高代8 Cauchy-Binet样本',(A*B).det()==sum(A[:,[i,j]].det()*B[[i,j],:].det() for i in range(3) for j in range(i+1,3)))
    S=M([[1,0],[0,0],[0,0]]);T=M([[0,0,1],[0,0,0]]);ck('高代8-5 相容基标准形样本',T*S==s.zeros(2) and S.rank()==T.rank()==1)
    A=s.diag(1,-1,2);H=M([[1,0],[-1,0],[0,1]]);ck('高代8-6 超平面限制退化样本',M([[1,1,0]])*H==s.zeros(1,2) and (H.T*A*H).rank()==1)
    N=M([[0,1,0,0],[0,0,1,0],[0,0,0,1],[0,0,0,0]]);ck('高代8 Jordan多项式', (N*N).rank()==2 and N**4==s.zeros(4))
    L=M([[2,0,0],[1,2,0],[0,1,2]]);ck('高代9 Cholesky',L*L.T==M([[4,2,0],[2,5,2],[0,2,5]]))
    P=s.prod(x-k for k in range(5));Q=(x-1)**2*(x-2);ck('高代10-1 平移根链样本',s.degree(s.gcd(P,P.subs(x,x+1)),x)==4 and s.degree(s.gcd(Q,Q.subs(x,x+1)),x)==1)
    import itertools
    A=M([[1,2,0,1],[0,1,3,2],[2,0,1,1]]);B=M([[2,1,0],[1,0,1],[0,2,1],[1,1,2]])
    ck('高代8-2 一般3阶柯西比内样本',(A*B).det()==sum(A[:,list(I)].det()*B[list(I),:].det() for I in itertools.combinations(range(4),3)))
    minors=[A[:,list(I)].det()**2 for I in itertools.combinations(range(4),3)]
    ck('高代8-2 子式平方和与最大值界',sum(minors)==(A*A.T).det() and 4*max(minors)>=sum(minors)>0)
    A=M([[4,2,0],[2,5,2],[0,2,5]]);v=M([2,1,1]);u=A.inv()*v;T=R(4,5)
    ck('高代9-12 临界值与核空间',v.dot(u)==R(5,4) and u==M([R(9,16),-R(1,8),R(1,4)]) and (A-T*v*v.T)*u==s.zeros(3,1) and (A-T*v*v.T).rank()==2)
    ck('高代9-12 临界两侧样本',(A-R(1,2)*v*v.T).is_positive_definite and not (A-v*v.T).is_positive_semidefinite)
    K=M([[0,-2],[2,0]]);I=s.eye(2);Q=(I-K)*(I+K).inv()
    ck('高代9-10 Cayley具体矩阵',Q==M([[-3,4],[-4,-3]])/5 and Q.T*Q==I and Q.det()==1)
    K=M([[0,2,-1],[-2,0,3],[1,-3,0]]);I=s.eye(3);Q=(I-K)*(I+K).inv();K1=(I-Q)*(I+Q).inv()
    ck('高代9-10 三阶Cayley往返',K1==K and Q.T*Q==I and Q.det()==1 and (I+Q).det()!=0)
    I=s.eye(2);Z=s.zeros(2);S=s.diag(1,1,-1,-1);T=Z.row_join(I).col_join(I.row_join(Z));A=M([[2,1],[0,3]]);X=s.diag(A,A)
    ck('高代10-9 反交换及公共交换算例',S*S==T*T==s.eye(4) and S*T==-T*S and X*S==S*X and X*T==T*X and X.det()==A.det()**2)
    Y=M(4,4,s.symbols('y0:16'));E=list(Y*S-S*Y)+list(Y*T-T*Y);C,_=s.linear_eq_to_matrix(E,list(Y))
    ck('高代10-9 四阶公共交换空间维数',16-C.rank()==4)
    z=s.symbols('z',nonzero=True)
    for N in (2,5):
        K=s.expand(sum(z**j for j in range(N+1))*sum(z**(-j) for j in range(N+1))/(N+1));F=1+sum(R(N+1-j,N+1)*(z**j+z**(-j)) for j in range(1,N+1))
        ck(f'数分9-9 平均核系数与归一化 N={N}',eq(K,F) and K.coeff(z,0)==1)
    t=s.symbols('t',real=True)
    R=s.Rational
    ck('数分5-9 弧长参数样例',s.simplify((s.cos(t/2).diff(t)*2)**2+(s.sin(t/2).diff(t)*2)**2)==1)
    u=s.sin(t)+s.cos(2*t)/4; f=s.diff(u,t,2)
    ck('数分6-5 周期二阶积分样例',s.integrate(f,(t,0,2*s.pi))==0 and s.integrate(u,(t,0,2*s.pi))==0 and u.subs(t,0)==u.subs(t,2*s.pi))
    Q=M([[0,-1,0],[1,0,0],[0,0,1]]);H=s.diag(1,1,-1)
    ck('高代6-10 正交延拓符号样例',Q.T*Q==s.eye(3) and (Q*H).T*(Q*H)==s.eye(3) and Q[:,:2]==(Q*H)[:,:2] and Q.det()==-(Q*H).det())
    # 第十五轮：稀疏幂级数递推、各向异性聚值、鞍点惯性。
    x=s.symbols('x',real=True);b=[s.Integer(1)]
    for k in range(1,6): b.append(b[-1]/((3*k)*(3*k-1)))
    Y=sum(b[k]*x**(3*k) for k in range(6));res=s.Poly(s.expand(Y.diff(x,2)-x*Y),x)
    ck('数分5-6 稀疏幂级数递推有限截断',res.as_expr()==-b[-1]*x**16 and Y.subs(x,0)==1 and Y.diff(x).subs(x,0)==0)
    t=s.symbols('t',real=True);xx=s.symbols('xx',positive=True)
    for m in (2,3,5):
        ck(f'数分6-9 曲线聚值 m={m}',s.simplify(xx**m*(t*xx**m)/(xx**(2*m)+(t*xx**m)**2)-t/(1+t*t))==0)
    B=M([[1,2,0]]);Z=M([[-2,0],[1,0],[0,1]]);R=M([[1],[0],[0]]);C=M([[3,1,2],[1,-1,0],[2,0,4]])
    D=R.T*C*R;E=R.T*C*Z;H=Z.T*C*Z
    P=M([[1,-D[0,0]/2,-E[0,0],-E[0,1]],[0,R[0,0],Z[0,0],Z[0,1]],[0,R[1,0],Z[1,0],Z[1,1]],[0,R[2,0],Z[2,0],Z[2,1]]])
    MM=s.zeros(1).row_join(B).col_join(B.T.row_join(C))
    ck('高代7-6 鞍点合同分解样本',P.det()!=0 and P.T*MM*P==s.diag(M([[0,1],[1,0]]),H))
    C=s.diag(1,0,0);B=M([[1,0,0]]);Z=M([[0,0],[1,0],[0,1]]);MM=s.zeros(1).row_join(B).col_join(B.T.row_join(C))
    ck('高代7-6 奇异限制核维数样本',4-MM.rank()==2-(Z.T*C*Z).rank())
    print('EXPANDED_TOTAL',len(checks))


if __name__ == "__main__":
    import sys
    main()
    if "--numeric" in sys.argv:
        numeric()
        expanded_numeric()
        from verify_calculations import check_calculations
        check_calculations()
        from verify_difficulty import check_difficulty
        check_difficulty()
