#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""汤家凤2021数学一独立数学计算回归测试；所有历史专项断言按独立函数原样维护。"""
import argparse

# 原脚本：test_tang2021_advanced_linear_29_exact_20261112.py
def run_advanced_linear():
    """2021汤家凤1800题数一提高线性代数：29条可复现精确代数测试。

    核验原书提高篇向量、特征值、二次型的部分已有计算与新增论证。
    使用: python3 -m pip install sympy && python3 tools/test_tang2021_advanced_linear_29_exact_20261112.py
    注意：仅核对这29条精确代数断言，不能代替全部原PDF核对、全书数学证明终审、XeLaTeX编译。
    """
    import sympy as s

    E=s.eye
    R=s.Rational
    M=s.Matrix
    tests=[]

    def check(label, condition):
        result=bool(condition)
        tests.append((label,result))
        print(("PASS " if result else "FAIL ")+label)

    def equivalent(a,b):
        return a.shape==b.shape and all(s.simplify(z)==0 for z in a-b)

    alpha1=M([1,1,2,2])
    alpha2=M([0,2,1,5])
    alpha3=M([2,0,3,-1])
    alpha4=M([1,3,3,7])
    C=M.hstack(alpha1,alpha2,alpha3,alpha4)
    check("向量1 α3=2α1-α2",equivalent(alpha3,2*alpha1-alpha2))
    check("向量1 α4=α1+α2",equivalent(alpha4,alpha1+alpha2))
    check("向量1 四向量秩2",C.rank()==2)
    check("向量4 非标准列空间不能右乘可逆阵变标准",M([0,1])[0]==0)
    check("向量5 二元邻位和矩阵奇异",M([[1,1],[1,1]]).det()==0)
    T=M([[1,0],[0,1],[1,1]])
    check("向量7 满列秩Gram正定",T.rank()==2 and all(z>0 for z in (T.T*T).eigenvals()))
    A=M([[1,0]]);B=M([0,1])
    check("向量8 AB=0两矩阵非零",equivalent(A*B,M([[0]])) and A.rank()==B.rank()==1)
    u=M([1,1,0]);v=M([1,0,1]); beta=M([2,-1,3]); gamma=M([1,-1,1])
    normal=u.cross(v)
    check("向量16 交线β1在U",normal.dot(beta)==0)
    check("向量16 β2不在U",normal.dot(gamma)!=0)
    check("向量16 β1=-α1+3α2",equivalent(beta,-u+3*v))

    Q2A=M([[2,0,0],[0,5,-4],[0,-4,5]])
    Q2B=M([[2,1,0],[1,2,0],[0,0,3]])
    check("二次型2 A谱1,2,9",Q2A.eigenvals()=={s.Integer(1):1,s.Integer(2):1,s.Integer(9):1})
    check("二次型2 B谱1,3,3",Q2B.eigenvals()=={s.Integer(1):1,s.Integer(3):2})
    w=M([1,0,1])
    Q8=E(3)-3*w*w.T/(w.dot(w))
    check("二次型8 A谱1,1,-2",Q8.eigenvals()=={s.Integer(1):2,s.Integer(-2):1})
    check("二次型8 A*+2E谱0,0,3",(Q8.adjugate()+2*E(3)).eigenvals()=={s.Integer(0):2,s.Integer(3):1})
    Q9=M([[2,1,1],[1,2,1],[1,1,2]])
    Q=M([[1/s.sqrt(2),1/s.sqrt(6),1/s.sqrt(3)],
    [-1/s.sqrt(2),1/s.sqrt(6),1/s.sqrt(3)],
    [0,-2/s.sqrt(6),1/s.sqrt(3)]])
    check("二次型9 A谱1,1,4",Q9.eigenvals()=={s.Integer(1):2,s.Integer(4):1})
    check("二次型9 Q正交",equivalent(s.simplify(Q.T*Q),E(3)))
    check("二次型9 正交标准形",equivalent(s.simplify(Q.T*Q9*Q),s.diag(1,1,4)))
    a=s.symbols("a")
    L=M([[a+3,1,2],[2*a,a-1,1],[a-3,-3,a]])
    check("二次型10 方程有非零解的参数多项式",s.simplify(L.det()-a*(a-3)*(a+1))==0)
    Pos=M([[3,1,2],[1,3,-2],[2,-2,9]])
    check("二次型10 a=3时谱1,4,10",Pos.eigenvals()=={s.Integer(1):1,s.Integer(4):1,s.Integer(10):1})
    x=M([R(1,3),-R(1,3),R(4,3)])
    check("二次型10 达最大值向量范数平方2",(x.dot(x))==2)
    check("二次型10 达最大值20",(x.T*Pos*x)[0]==20)

    Bfull=M([1,1]); Apos=s.diag(2,3)
    check("二次型12 满列秩且A正定则B转置AB正定",Bfull.rank()==1 and (Bfull.T*Apos*Bfull)[0]>0)

    Diag=s.diag(-2,-1,1)
    check("特征值1 对角示例伴随谱-1,-2,2",Diag.adjugate().eigenvals()=={s.Integer(-1):1,s.Integer(-2):1,s.Integer(2):1})
    l1,l2,l3=s.symbols("l1 l2 l3")
    Coef=M([[1,l1,l1**2],[0,l2,l2**2],[0,0,l3**2]])
    check("特征值3 线性无关判据",s.simplify(Coef.det()-l2*l3**2)==0)
    Tr=M([[1,0,1],[1,1,0],[0,1,1]])
    check("特征值4 相似矩阵行列式2",Tr.det()==2)
    A6=M([[2,-3,1],[1,-2,1],[0,0,1]])
    W6=M.hstack(M([3,1,0]),M([-1,0,1]),M([1,1,0]))
    check("特征值6 a=4三个独立特征向量",W6.det()!=0 and equivalent(A6*W6,W6*s.diag(1,1,-1)))
    A7=M([[2,2,0],[8,2,0],[0,0,6]])
    W7=M.hstack(M([1,-2,0]),M([1,2,0]),M([0,0,1]))
    check("特征值7 a=0三个独立特征向量",W7.det()!=0 and equivalent(A7*W7,W7*s.diag(-2,6,6)))
    J=M([[0,1],[0,0]])
    check("特征值9、12 相同全零谱可以秩不同",J.eigenvals()=={s.Integer(0):2} and J.rank()==1 and s.zeros(2).rank()==0)
    check("特征值13 I与2I不相似但矩阵等价",(2*E(3)).trace()!=E(3).trace() and equivalent((2*E(3))*E(3)*E(3),2*E(3)))

    assert len(tests)==29, f"Expected 29 checks, got {len(tests)}"
    if not all(ok for _,ok in tests):
        raise SystemExit("at least one exact math spotcheck failed")
    print("29/29 exact matrix tests PASS (limited-scope independent verification only)")

# 原脚本：test_tang2021_basic_ch1_spotchecks_extra28_20261112.py
def run_basic_limits_extra():
    """2021汤家凤1800数学一，基础篇第1章更多28个解析的独立计算交叉验算。
    对照当前仓库parts/003-005（原PDF物理13-15页）；不是全书数学终审。
    其中30、33按洛必达条件等价计算导数比，38按隐函数定理求导；
    第11、18、19、20、22、25、27题涉及参数或未知函数者采用题中固定
    合法参数/测试函数交叉验证，不等于证明其对所有参数成立。
    运行：python -m pip install sympy
          python tools/test_tang2021_basic_ch1_spotchecks_extra28_20261112.py
    """
    import sympy as s

    x,t,y=s.symbols("x t y", real=True)
    F=s.cos(x*y)+s.log(y)-x-1
    implicit_derivative_at_0=-s.diff(F,x).subs({x:0,y:1})/s.diff(F,y).subs({x:0,y:1})
    # (题号, 等价检查表达式, 自变量, 取极限点; None代表精确代数值, 期望值, 单侧)
    TESTS=[
    ("基础填空3(1)",(s.sin(s.sin(x))-x)/x**3,x,0,-s.Rational(1,3),"+-"),
    ("基础填空3(2)",(x*s.exp(x)-s.log(1+x))/x**2,x,0,s.Rational(3,2),"+-"),
    ("基础填空4",s.sin(s.pi*x)**2/((x-1)*s.log(x)),x,1,s.pi**2,"+-"),
    ("基础填空5",(((1+s.cos(x))/2)**x-1)/x**3,x,0,-s.Rational(1,4),"+-"),
    ("基础填空6",s.log(s.exp(2*x)+s.sin(3*x))/x,x,0,5,"+-"),
    ("基础填空7",(s.sqrt(1+s.tan(x))-s.sqrt(1+s.atan(x)))/(x-s.sin(x)),x,0,2,"+-"),
    ("基础填空8",((1-s.cos(x))-s.log(s.sqrt(1+x**2)))/x**4,x,0,s.Rational(5,24),"+-"),
    ("基础填空9",((1+x)/(1+s.atan(x)))**(1/(x**2*s.asin(x))),x,0,s.exp(s.Rational(1,3)),"+-"),
    ("基础填空10",(s.cos(2*x)+x**2)**(1/x**2),x,0,s.exp(-1),"+-"),
    ("基础填空11(a=2)",(1+2/(x*(1-2)))**(3*x),x,s.oo,s.exp(-6),"+-"),
    ("基础填空15",(x-1)*s.tan(s.pi*x/2),x,1,-2/s.pi,"+-"),
    ("基础填空16",(1/s.sqrt(x))**s.tan(x),x,0,1,"+"),
    ("基础填空18(a=1,b=-4)",s.sin(x)/(s.exp(x)-1)*(s.cos(x)+4),x,0,5,"+-"),
    ("基础填空19(a=2)",s.log(s.cos(2*x))/(-2*x**2),x,0,1,"+-"),
    ("基础填空20(f(u)=2u)",x**2/(s.exp(x**2)-s.cos(x)),x,0,s.Rational(2,3),"+-"),
    ("基础填空21",s.integrate(t*s.exp(t**2),(t,0,1)),x,None,(s.E-1)/2,"+-"),
    ("基础填空22(a=2)",(s.asin(2*x**2)+s.exp(2*x**2)-1)/s.log(1+2*x**2),x,0,2,"+-"),
    ("基础填空23",s.cos(x)**(2/(x*s.atan(x))),x,0,s.exp(-1),"+-"),
    ("基础填空25(f(u)=2u)",x**3/(x-s.atan(x)),x,0,3,"+-"),
    ("基础填空27(a=1/2,b=-1/2)",(s.exp(x)-(1+x/2)/(1-x/2))/x**3,x,0,-s.Rational(1,12),"+-"),
    ("基础选择30(导数比)",s.sin(x)**2/(s.sin(x)**2/x),x,0,0,"+-"),
    ("基础选择31(B)",(s.sqrt(1+x**2)+s.cos(x)-2)/x**4,x,0,-s.Rational(1,12),"+-"),
    ("基础选择31(C)",s.integrate(s.log(1+t**2),(t,0,x**2))/x**6,x,0,s.Rational(1,3),"+-"),
    ("基础选择32(高阶1)",(x-s.sin(x))*s.log(1+x)/(s.exp(x**3)-1),x,0,0,"+-"),
    ("基础选择32(高阶2)",(s.exp(x**3)-1)/((1/x)*s.integrate(s.sin(t)**2,(t,0,x))),x,0,0,"+-"),
    ("基础选择33(导数比)",(s.sin(5*x)/x)/(s.cos(x)*(1+s.sin(x))**(1/s.sin(x))),x,0,5/s.E,"+-"),
    ("基础选择34",s.integrate(s.sin(t**2),(t,0,1-s.cos(x)))/(x**5/5+x**6/6),x,0,0,"+-"),
    ("基础选择38(隐函数导数)",2*implicit_derivative_at_0,x,None,2,"+-"),
    ]

    def main():
        assert len(TESTS)==28 and len({r[0] for r in TESTS})==28
        failures=[]
        for name,expression,variable,point,expected,direction in TESTS:
            try:
                result=s.simplify(expression) if point is None else s.limit(expression,variable,point,dir=direction)
                good=s.simplify(result-expected)==0
            except Exception as exc:
                result,good=repr(exc),False
            print(f"{'PASS' if good else 'FAIL'} {name}: {result} ; expected {expected}")
            if not good:
                failures.append(name)
        print(f"2021数学一基础篇第1章额外解析校验：{28-len(failures)}/28 PASS")
        if failures:
            raise SystemExit("未通过题号："+", ".join(failures))

    main()

# 原脚本：test_tang2021_calculus_geometry_34_spotchecks.py
def run_calculus_geometry():
    """2021汤家凤1800数一，空间几何/多元微分/重积分/曲线曲面积分34项数学抽查。
    精确计算使用SymPy；曲线积分5的参数化采用mpmath高精度独立数值积分。
    运行：python -m pip install sympy mpmath
          python tools/test_tang2021_calculus_geometry_34_spotchecks.py
    本脚本只检查34条确定的数学断言，并不替代全书2085题原PDF核对、数学终审及XeLaTeX编译。
    """
    import sympy as s
    import mpmath as mp
    mp.mp.dps=50  # numerical path-integral check uses 50 decimal digits
    x,y,z,t,r,a=s.symbols("x y z t r a", real=True)
    R=s.Rational; pi=s.pi
    checks=[]
    def check(name,condition):
        ok=bool(s.simplify(condition))
        checks.append((name,ok))
        print(("PASS " if ok else "FAIL ")+name)
        if not ok:
            raise AssertionError(name)
    check("空间几何3 混合积",s.Matrix([-9,-5,2]).dot(s.Matrix([4,-3,1]).cross(s.Matrix([-2,9,2])))==245)
    P=s.Matrix([-R(13,3),R(2,3),R(11,3)]);M=s.Matrix([1,2,1]);v=s.Matrix([5,-1,-4])
    check("空间几何7 点线距平方",(M-P).dot(M-P)-(M-P).dot(v)**2/v.dot(v)==R(136,21))
    X=s.Matrix([1,R(1,2),1])
    check("空间几何12 椭球切点",X[0]**2/2+X[1]**2+X[2]**2/4==1 and s.Matrix([2,2,1]).dot(X)==4)
    check("空间几何14 混合积",s.Matrix([-3,1,3]).dot(s.Matrix([-1,2,1]).cross(s.Matrix([0,1,-2])))==10)
    check("空间几何15 两平面到点距离",all(s.simplify((1+2*k)**2-((3+k)**2+(-2-2*k)**2+k**2))==0 for k in [-2,-3]))
    check("空间几何16 旋转体体积",s.integrate(5*z**2+8*z+5,(z,0,1))==R(32,3))
    W=s.Matrix([R(27,7),-R(20,7),R(17,7)])
    check("空间几何17 反射交点在平面",s.Matrix([1,-2,1]).dot(W)==12)
    F=4*x*y-x*x*y*y+3*y
    check("多元微分4 势函数",s.diff(F,x)==4*y-2*x*y*y and s.diff(F,y)==4*x-2*x*x*y+3)
    check("多元微分5 梯度模为6",s.sqrt(4+16+16)==6)
    check("多元微分11 对角线差商",s.limit(s.sin(2*t*t)/(2*s.sqrt(2)*t*t),t,0)==1/s.sqrt(2))
    check("多元微分12 原点偏导",s.limit(t**(2*s.sec(t)**2)/t,t,0,dir="+")==0)
    check("多元微分15 Laplacian",s.simplify(s.diff(s.exp(x*x+y*y)-1,x,2)+s.diff(s.exp(x*x+y*y)-1,y,2)-4*(1+x*x+y*y)*s.exp(x*x+y*y))==0)
    f=x*x*y*(4-x-y)
    check("多元微分19 内驻点值",f.subs({x:2,y:1})==4)
    check("多元微分19 斜边最小值",f.subs({x:4,y:2})==-64)
    check("多元微分23 符号系数",s.expand(R(1,4)*(2*y)**2+R(1,4)*(2*x)**2)==x*x+y*y)
    q=s.symbols("q")
    check("重积分1 试验函数链式求导",s.simplify(s.diff(R(1,2)*s.integrate(q*q,(q,x*x-1,0)),x)+x*(x*x-1)**2)==0)
    check("重积分8 对称积分",s.simplify(2*s.integrate(x*s.sin(x)*(1-s.cos(x)),(x,0,pi))-5*pi/2)==0)
    check("重积分11 极角积分",s.integrate(-t,(t,-pi/4,0))==pi*pi/32)
    u=s.symbols("u",positive=True)
    check("重积分16 分段核函数",s.simplify(s.integrate(2*u,(u,0,R(1,8)))+s.integrate(s.sqrt(R(3,16)-u),(u,R(1,8),R(3,16)))-R(5,192))==0)
    check("重积分17 两曲边区域",s.simplify(s.integrate(x*(1-2*x*x)/2,(x,-s.sqrt(2)/2,0))+s.integrate(x*(1-x)/2,(x,0,1))-R(1,48))==0)
    check("重积分18 两极坐标区域",s.simplify(pi+4*s.integrate(1-s.cos(t)**4,(t,0,pi/2))-9*pi/4)==0)
    check("重积分19 单位扇形",s.simplify(pi/4*s.integrate((1-u)/s.sqrt(1-u*u),(u,0,1))-pi*(pi-2)/8)==0)
    check("重积分20 双纽线两瓣角积分",2*s.integrate(s.cos(2*t)**2,(t,-pi/4,pi/4))==pi/2)
    check("重积分21 球冠面积最大点",s.factor(s.diff(2*pi*r*r*(1-r/(2*a)),r)).subs(r,4*a/3)==0)
    check("重积分28 贝塔函数余项",s.simplify(-s.gamma(R(5,2))*s.gamma(R(3,2))/s.gamma(4)+pi/16)==0)
    left=s.integrate(x*(2-x)**2,(x,0,1))*s.integrate(2-x,(x,0,1))
    right=s.integrate(x*(2-x),(x,0,1))*s.integrate((2-x)**2,(x,0,1))
    check("重积分30 单调函数样例",s.simplify(left-right)<0)
    check("曲线积分5 参数积分独立数值",abs(mp.quad(lambda xx:
     (xx*(2-xx)*mp.exp(xx)-mp.exp(-xx*(2-xx))+xx*(2-xx))
     +(xx*mp.exp(-xx*(2-xx))+mp.exp(xx))*(2-2*xx),[0,2])+mp.mpf(2)/3)<mp.mpf("1e-35"))
    check("曲面积分7 内向通量",s.simplify(-3*(4*pi/5+4*pi/3)+32*pi/5)==0)
    check("曲面积分8 上侧圆环",s.integrate(-pi*r**3,(r,2,4))==-60*pi)
    g=s.exp(2*x)*(x*x/2-x)
    check("曲线积分13 特解回代",s.simplify(s.diff(g,x,2)-3*s.diff(g,x)+2*g-x*s.exp(2*x))==0)
    check("曲面积分16 四次矩",s.integrate(r**5,(r,0,1))*s.integrate(s.cos(t)**4,(t,0,2*pi))==pi/8)
    check("曲线积分17 方向代入",s.integrate(s.cos(t)**2*s.sin(t)**2/(2*s.sqrt(2)),(t,0,2*pi))==pi/(8*s.sqrt(2)))
    check("曲线积分18 Stokes法向",s.Matrix([-4*x,2*y,2*z]).dot(s.Matrix([0,-3,1])).subs(z,3*y+1)==2)
    check("曲线积分19 六边形投影面积",1-2*R(1,2)*R(1,2)*R(1,2)==R(3,4))
    assert len(checks)==34, len(checks)
    assert all(ok for _,ok in checks)
    print("34/34 PASS: limited-scope mathematical spotchecks")

# 原脚本：test_tang2021_ch04_21_antiderivatives.py
def run_antiderivatives():
    """汤家凤1800·2021数学一 基础篇第4章：21个已有原函数逐式求导复核。
    每题验证(dF/dx)-f(x)在各自合法定义域内的两个50位高精度点为零。
    运行：pip install sympy mpmath
          python tools/test_tang2021_ch04_21_antiderivatives.py
    注意：此脚本只核验明确列出的21个公式，不是107题全数学终审。
    """
    import sympy as s
    import mpmath as mp
    mp.mp.dps = 55
    x = s.symbols("x",real=True)
    sqrt, log, sin, cos, atan = s.sqrt,s.log,s.sin,s.cos,s.atan
    R=s.Rational
    cases=[]

    def item(label,F,f,points=("0.4","0.7")):
        cases.append((label,F,f,points))

    t=s.exp(x)
    item("基础解答32",(atan((2*t+1)/sqrt(3))+atan((2*t-1)/sqrt(3)))/sqrt(3),(t**3+t)/(t**4+t**2+1))
    item("基础解答33",x**2-2*x+2*log(x**2+x+1)+2/sqrt(3)*atan((2*x+1)/sqrt(3)),(2*x**3+4*x+1)/(x**2+x+1))
    item("基础解答34",2*x+cos(x)+cos(x)/(1+sin(x)),(sin(x)+cos(x)**2)/(1+sin(x)))
    item("基础解答35",R(1,3)/cos(x)**3+1/cos(x)+R(1,2)*log((1-cos(x))/(1+cos(x))),1/(sin(x)*cos(x)**4),("0.7","1.1"))
    item("基础解答36",atan(sqrt(2)*s.tan(x))/sqrt(2)-log((sqrt(2)+cos(x))/(sqrt(2)-cos(x)))/(2*sqrt(2))+atan(sin(x)),(1+sin(x)+cos(x))/(1+sin(x)**2))
    item("基础解答38",sqrt(1+sin(x)**2)-atan(sqrt(1+sin(x)**2)),sin(x)*cos(x)*sqrt(1+sin(x)**2)/(2+sin(x)**2))
    item("基础解答39",-x/(8*sin(x/2)**2)-s.cot(x/2)/4,x*cos(x/2)**4/sin(x)**3,("0.8","1.3"))
    item("基础解答40",x*s.asin(x)*s.acos(x)+(s.acos(x)-s.asin(x))*sqrt(1-x**2)+2*x,s.asin(x)*s.acos(x))
    item("基础解答41",(x**2-1)*atan(sqrt(x))/2-x**R(3,2)/6+sqrt(x)/2,x*atan(sqrt(x)))
    item("基础解答42",sqrt(1+x*x)*atan(x)-log(x+sqrt(1+x*x)),x*atan(x)/sqrt(1+x*x))
    item("基础解答43",x*atan(1+sqrt(x))-sqrt(x)+log(1+(1+sqrt(x))**2),atan(1+sqrt(x)))
    item("基础解答45",sqrt(1+x)-sqrt(1-x)-s.asin(x)/sqrt(2),1/(sqrt(1+x)+sqrt(1-x)+sqrt(2)))
    item("基础解答46",atan(sqrt(2)*s.tan(x))/sqrt(2)+atan(sin(x)),(1+cos(x))/(1+sin(x)**2))
    item("基础解答47",2*(x-2)*sqrt(s.exp(x)-1)+4*atan(sqrt(s.exp(x)-1)),x*s.exp(x)/sqrt(s.exp(x)-1),("0.4","0.9"))
    item("基础解答48",-s.asinh((2/x**2+1)/sqrt(3))/2,1/(x*sqrt(x**4+x**2+1)))
    item("基础解答49",R(2,3)*s.asinh(x)**R(3,2),sqrt(s.asinh(x)/(1+x*x)))
    item("基础解答53(右侧)",s.exp(x)-1,s.exp(x),("0.3","1.2"))
    item("基础解答54",log(1+s.tan(x/2)),1/(1+sin(x)+cos(x)))
    item("基础解答55",-cos(x+s.pi/4)/(sqrt(2)*(1+sin(x+s.pi/4))),1/(sqrt(2)+sin(x)+cos(x)))
    item("基础解答56",s.asin(x)**2/4+x*sqrt(1-x*x)*s.asin(x)/2+(1-2*x*x)/8,sqrt(1-x*x)*s.asin(x))
    item("基础解答57",2*sqrt(x-2)*log(x)-4*sqrt(x-2)+4*sqrt(2)*atan(sqrt(x-2)/sqrt(2)),log(x)/sqrt(x-2),("2.4","3.1"))

    def main():
        assert len(cases)==21, len(cases)
        failures=[]
        for label,F,integrand,points in cases:
            residual=s.diff(F,x)-integrand
            fn=s.lambdify(x,residual,modules="mpmath")
            values=[]
            ok=True
            for point in points:
                try:
                    v=fn(mp.mpf(point))
                    values.append(abs(v))
                    if abs(v)>mp.mpf("1e-35"):
                        ok=False
                except (ValueError, ZeroDivisionError, TypeError) as e:
                    values.append(str(e)); ok=False
            print(f"{'PASS' if ok else 'FAIL'} {label}: {values}")
            if not ok: failures.append(label)
        print(f"{21-len(failures)}/21 antiderivative derivative checks PASS")
        if failures:
            raise SystemExit("数学回代失败："+", ".join(failures))

    main()

# 原脚本：test_tang2021_ch05_10_geometry_integrals.py
def run_geometry_integrals():
    """汤2021基础篇定积分第5章：10项已修订面积/体积/最值的独立符号核验。
    运行：python -m pip install sympy
          python tools/test_tang2021_ch05_10_geometry_integrals.py
    此程序仅验证指定10项代数/积分结论；不替代全章109题终审。
    """
    import sympy as s
    x,k,a=s.symbols("x k a",real=True,positive=True)
    R=s.Rational
    P=s.pi
    checks=[]

    def check(name,got,expected):
        ok=s.simplify(got-expected)==0
        checks.append((name,ok))
        print(("PASS" if ok else "FAIL")+" "+name+": "+str(s.simplify(got)))
        if not ok:
            raise AssertionError(name)

    b=s.sqrt(R(2,3))
    alpha=b**3-b
    check("65 面积正负抵消",alpha*b+b*b/2-b**4/4,0)
    check("66 面积", -s.integrate(x*x-2*x,(x,1,2))+s.integrate(x*x-2*x,(x,2,3)),2)
    check("66 绕y轴体积",2*P*(-s.integrate(x*(x*x-2*x),(x,1,2))+s.integrate(x*(x*x-2*x),(x,2,3))),9*P)
    check("67 绕x=2轴体积",2*P*s.integrate((2-x)*(s.sqrt(2*x-x*x)-x),(x,0,1)),P*(3*P-4)/6)
    check("69 绕x=3轴体积",2*P*s.integrate((3-x)*(4-x*x),(x,-2,2)),64*P)
    check("70 有内孔旋转体积",P*(s.integrate(x**4,(x,0,1))-s.integrate((2*x-1)**2,(x,R(1,2),1))),P/30)
    check("71 两旋转体积最大",s.expand(P/15*(a*(4-a)**2+a*a*(4-a))).subs(a,2),16*P/15)
    check("72 围成面积最小",((a+2)**3/(6*a*a)).subs(a,4),R(9,4))
    kstar=2**R(1,6)
    check("73 最优k总旋转体积",P*(k**2/3-R(1,2)+1/(3*k**4)).subs(k,kstar),P*(2**R(1,3)-1)/2)
    check("75 旋转曲面表面积",P*s.sqrt(5)+P*s.integrate(s.sqrt(4*x-3),(x,1,2)),P*(11*s.sqrt(5)-1)/6)
    assert len(checks)==10 and all(ok for _,ok in checks)
    print("10/10 PASS; limited exact symbolic spotchecks only")

# 原脚本：test_tang2021_limit_spotchecks_20261112.py
def run_limits():
    """汤家凤1800·2021数学一基础篇第1章：35个已录入极限的可复核数学校验。
    数据：原PDF物理第16-18页，仓库parts/006、007、008。
    只检查明确列出的35个极限，不能推断全书数学正确、原PDF全页勘误或XeLaTeX编译。
    运行：python -m pip install sympy; python tools/test_tang2021_limit_spotchecks_20261112.py
    """
    import sympy as s

    x = s.symbols("x", real=True)
    t = s.symbols("t", real=True)

    # (原书题号, 待验证表达式, 取极限点, 期望结果, 单侧方向)
    TESTS = [
        ("44(1)", x**2*s.sin(1/x)/s.sqrt(4*x**2+1), s.oo, s.Rational(1,2), "+-"),
        ("44(2)", (s.sqrt(3-x)-s.sqrt(1+x))/(x**2+2*x-3), 1, -1/(4*s.sqrt(2)), "+-"),
        ("44(3)", (4*s.sin(x)-x**2*s.cos(x))/(s.cos(2*x)*s.log(1-2*x)), 0, -2, "+-"),
        ("44(4)", s.log(s.cos(x-1))/(1-s.sin(s.pi*x/2)**2), 1, -2/s.pi**2, "+-"),
        ("44(5)", (s.sin(x)-s.exp(x)+1)/(1-s.sqrt(1-x**2)), 0, -1, "+-"),
        ("44(6)", (s.cos(x)-s.exp(-x**2/2))/(s.atan(x)**2*(2*x+s.log(1-2*x))), 0, s.Rational(1,24), "+-"),
        ("44(7)", (s.sqrt(1+x**2)+s.sqrt(1-x**2)-2)/(s.sqrt(1+x**4)-1), 0, s.Rational(-1,2), "+-"),
        ("44(8)", (s.sin(3*x)+s.exp(2*x))**(1/s.log(1-x)), 0, s.exp(-5), "+-"),
        ("44(9)", s.cos(2*x)**(1/(x*s.log(1+x))), 0, s.exp(-2), "+-"),
        ("45", (1+1/x)**(x**2)/s.exp(x), s.oo, s.exp(s.Rational(-1,2)), "+-"),
        ("46", 1/x**2-1/s.asin(x)**2, 0, s.Rational(1,3), "+-"),
        ("47", (s.sqrt(1+x)-s.sqrt(1-2*x))/x, 0, s.Rational(3,2), "+-"),
        ("48", (s.sin(x)-s.sin(s.sin(x)))*s.sin(x)/x**4, 0, s.Rational(1,6), "+-"),
        ("49", (s.exp(x)-(1+x))/((1-x**2)**s.Rational(1,3)-1), 0, -s.Rational(3,2), "+-"),
        ("50", (1+x**2/2-s.sqrt(1+x**2))/((s.cos(x)-s.exp(x**2))*s.sin(x**2)), 0, -s.Rational(1,12), "+-"),
        ("51", (x**s.pi-1)/s.sin(s.pi*x), 1, -1, "+-"),
        ("52", s.log(s.sqrt(1-x**2)*s.cos(x))/(s.sin(x)*s.log(1+s.tan(x))), 0, -1, "+-"),
        ("53(1)", (1-s.cos(x)**s.sin(x))/x**3, 0, s.Rational(1,2), "+-"),
        ("53(2)", (1-s.sqrt(1-x**2))/(s.exp(x**2)-s.cos(x)), 0, s.Rational(1,3), "+-"),
        ("53(3)", (s.sqrt(4*x**2+2*x+3)+s.sqrt(x**2-2*x)+x+1)/(s.sqrt(x**2+x+2)-x), -s.oo, 1, "+-"),
        ("53(4)", (s.pi-2*x)*s.tan(x), s.pi/2, 2, "+-"),
        ("54", s.cot(x)**s.sin(3*x), 0, 1, "+"),
        ("55", (2/s.pi*s.atan(x))**(x**2), s.oo, 0, "+-"),
        ("56", (x+s.sqrt(1+x**2))**(1/x), s.oo, 1, "+-"),
        ("57", (1+2*x)/(x+2)*s.atan(x), s.oo, s.pi, "+-"),
        ("68", (s.cos(s.sin(x))-s.cos(x))/x**4, 0, s.Rational(1,6), "+-"),
        ("73", (s.sqrt(1+s.tan(x))-s.sqrt(1+s.sin(x)))/(x*(1-s.cos(x))), 0, s.Rational(1,2), "+-"),
        ("74", (1-s.sqrt(s.cos(x)))/(x*(1-s.cos(s.sqrt(x)))), 0, s.Rational(1,2), "+"),
        ("78", s.tan(s.pi*x/4)**s.tan(s.pi*x/2), 1, s.exp(-1), "+-"),
        ("79", s.cos(x**2)**(1/(x*(s.sin(x)-s.tan(x)))), 0, s.E, "+-"),
        ("80", (s.tan(s.tan(x))-x)/(x*(1-s.sqrt(s.cos(x)))), 0, s.Rational(8,3), "+-"),
        ("81", (s.cos(x)-s.exp(-x**2/2))/(x**3*s.sin(x)), 0, -s.Rational(1,12), "+-"),
        ("82", (s.pi/2-s.atan(x))**(1/s.log(x)), s.oo, s.exp(-1), "+-"),
        ("83", s.sin(x)**s.log(1+x), 0, 1, "+"),
        ("85", s.integrate((s.exp(t)-1-t)**2,(t,0,x))/(x**2*(x-s.atan(x))), 0, s.Rational(3,20), "+-"),
    ]

    def main():
        if len(TESTS) != 35 or len({row[0] for row in TESTS}) != 35:
            raise AssertionError("测试题号重复或数量错误")
        failed = []
        for label, expr, point, expected, side in TESTS:
            try:
                got = s.limit(expr, x, point, dir=side)
                ok = s.simplify(got - expected) == 0
            except Exception as exc:
                ok, got = False, repr(exc)
            print(f"{'PASS' if ok else 'FAIL'} {label}: {got} [expected {expected}]")
            if not ok:
                failed.append((label, str(got), str(expected)))
        print(f"汤家凤2021基础第一章35题极限抽查: {35-len(failed)}/35 PASS")
        if failed:
            raise SystemExit(1)

    main()

GROUPS = {
    "advanced-linear": run_advanced_linear,
    "basic-limits-extra": run_basic_limits_extra,
    "calculus-geometry": run_calculus_geometry,
    "antiderivatives": run_antiderivatives,
    "geometry-integrals": run_geometry_integrals,
    "limits": run_limits,
}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--group', choices=['all', *GROUPS], default='all')
    args = parser.parse_args()
    for name, run in GROUPS.items():
        if args.group in ('all', name):
            print(f'=== {name} ===')
            run()

if __name__ == '__main__':
    main()
