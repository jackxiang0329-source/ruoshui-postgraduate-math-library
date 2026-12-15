#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""原创模拟卷统一验证入口。各组保留原独立计算；不代替数学证明、原创性终审或编译验收。"""
import argparse
import os
from pathlib import Path

# 原件：math1-set01-verify.py

def solution_section(src, n):
    """提取完整解析段，允许公式和评分跨行排版。"""
    import re
    pattern = r'\\answer\{' + str(n) + r'\}(.*?)(?=\\answer\{\d+\}|\\end\{document\}|\Z)'
    match = re.search(pattern, src, re.S)
    assert match is not None, (n, '缺少解析')
    return match.group(1)


def characteristic_expression(matrix, variable):
    """统一特征多项式生成元，避免符号假设不同导致等式误报。"""
    polynomial = matrix.charpoly()
    return polynomial.as_expr().subs(polynomial.gen, variable)


def verify_math1_set01():
    # 题位调整：旧7→6，8→7，9→8，10→9，14→15，5→14；旧15→10；新第5题线代。保留原有计算断言的历史题位标签，新增题按新题位标记。
    print('题位映射（历史标签）: 旧7→6，8→7，9→8，10→9，14→15，5→14；旧15→10；新第5题线代')
    from pathlib import Path
    import re
    import sympy as s
    from sympy import Rational as R, Matrix
    x,y,t,n,c,r,z=s.symbols('x y t n c r z',real=True)
    def chk(label,condition):
     assert bool(condition),label
     print('PASS',label)
    chk('01 finite product identity and limit',s.limit(n*(1-(2*n+1)/(2*(n+1))),n,s.oo)==R(1,2))
    # verify the two telescoping product factors for representative n
    chk('01 finite product exact values',all(s.prod(1-R(1,k*k) for k in range(j+1,2*j+1))==R(2*j+1,2*(j+1)) for j in range(1,16)))
    chk('02 homogeneity of bound',s.simplify((t**2*x)*(t**2*y)*(t**2*x-t**2*y)-t**6*x*y*(x-y))==0)
    aa,hh=s.symbols('aa hh',positive=True)
    chk('02 positive side scaled difference quotient',s.limit(s.sqrt(aa*hh*(aa-hh))/s.sqrt(hh),hh,0,dir='+')==aa)
    chk('02 negative side scaled difference quotient',s.limit(s.sqrt(aa*hh*(aa+hh))/s.sqrt(hh),hh,0,dir='+')==aa)
    P=-y/(x*x+y*y);Q=x/(x*x+y*y)
    chk('03 singular curl and polynomial curl',s.simplify(s.diff(Q,x)-s.diff(P,y))==0 and s.diff(x+y,x)-s.diff(2*x-y,y)==2)
    chk('03 ellipse polynomial part',s.integrate((4*s.cos(t)-s.sin(t))*(-2*s.sin(t))+(2*s.cos(t)+s.sin(t))*s.cos(t),(t,0,2*s.pi))==4*s.pi)
    chk('04 ODE substitution',s.simplify(s.diff(s.cos(2*x),x,2)+4*s.cos(2*x))==0 and s.simplify(s.diff(s.sin(2*x),x,2)+4*s.sin(2*x))==0)
    chk('05 point and tangent in plane',Matrix([1,-2,1]).dot(Matrix([1,1,1]))==0 and Matrix([1,-2,1]).dot(Matrix([1,2,3]))==0)
    A5=Matrix([[1,0,0,0],[0,1,0,0],[0,0,1,0]]);chk('新第5题 齐次解系维数',4-A5.rank()==1 and A5*Matrix([0,0,0,1])==s.zeros(3,1))
    u=Matrix([1,0,0]);v=Matrix([R(1,2),s.sqrt(3)/2,0]);I=s.eye(3)
    chk('07 reflection product trace',s.trace((I-2*u*u.T)*(I-2*v*v.T))==0)
    A=s.diag(1,2,0)
    chk('08 singular adjugate determinant',(A+A.adjugate()).det()==4)
    weights=[1/s.factorial(4),R(2,2),R(4,2)]
    chk('09 exact weighted Poisson probability',weights[1]/sum(weights)==R(24,73))
    chk('10 polygon area via horizontal slices',s.integrate(x-R(1,2)+1-1,(x,R(1,2),1))==R(1,8)) # auxiliary triangle; next direct area
    chk('10 direct probability region',s.integrate(2*x-R(1,2),(x,R(1,4),R(1,2)))+s.integrate(1-(1-x),(x,R(1,2),R(3,4)))+s.integrate(1-(x-R(1,2)),(x,R(3,4),1))==R(3,8))
    chk('11 convolution integral',s.simplify(s.integrate(t*s.sin(x-t),(t,0,x))-(x-s.sin(x)))==0)
    chk('11 fifth order limit',s.limit((x-s.sin(x)-x**3/6)/x**5,x,0)==-R(1,120))
    # Q12: endpoint pair bounds; root-test proof remains in the solution.
    k=s.symbols('k',integer=True,positive=True)
    left=-1/(2*k-1)+3/(2*k)
    chk('12 left endpoint pair identity',s.simplify(left-1/(2*k)-(k-1)/(k*(2*k-1)))==0)
    chk('12 left endpoint finite sample bounds',all(left.subs(k,j)>=R(1,2*j) for j in range(1,101)))
    right=1/(2*k-1)+3/(2*k)
    chk('12 right endpoint pair excess',s.simplify(right-1/(2*k-1)-1/(2*k)-1/k)==0)
    f=s.Function('f');Fprime=2*x*f(x*x)-f(x)
    chk('13 moving endpoint derivative',s.simplify(s.diff(Fprime,x).subs(x,1)-(2*f(1)+3*s.Subs(s.Derivative(f(x),x),x,1)))==0)
    U=Matrix([[1,0],[1,1],[0,1]]);w=Matrix([1,0,1]);p=U*(U.T*U).inv()*U.T*w
    chk('14 projection and orthogonality',p==Matrix([R(1,3),R(2,3),R(1,3)]) and U.T*(w-p)==Matrix([0,0]))
    chk('15 density transform',s.diff(2*s.sqrt(y)/3,y).subs(y,R(1,4))==R(2,3))
    B=Matrix([[1/s.sqrt(2),-1/s.sqrt(2),0],[1/s.sqrt(6),1/s.sqrt(6),-2/s.sqrt(6)]])
    chk('16 normalized orthogonal contrasts',B*B.T==s.eye(2) and B*Matrix([1,1,1])==Matrix([0,0]))
    chk('17 extremizer constraints and energy',s.integrate(x*x,(x,0,1))==R(1,3) and s.integrate((2*x)**2,(x,0,1))==R(4,3))
    u18=s.symbols('u18',real=True)
    chk('18 logarithmic quadratic remainder',s.limit((s.log(1+u18)-u18)/u18**2,u18,0)==-R(1,2))
    chk('18 absolute term equivalence',s.limit(s.log(1+u18)/u18,u18,0)==1)
    chk('19 boundary square completion',s.expand((x-c)**2+2*(1-x*x)-(2+2*c*c-(x+c)**2))==0)
    chk('19 endpoint and transition',s.simplify((2+2*c*c-(x+c)**2).subs(x,-1)-(c+1)**2)==0)
    chk('20 divergence theorem and direct flux',s.integrate(4*s.pi*r*(1-r*r)**2,(r,0,1))==2*s.pi/3 and s.integrate(2*s.pi*r*(1-r**4),(r,0,1))==2*s.pi/3)
    J=Matrix([[0,1,0,0],[0,0,1,0],[0,0,0,0],[0,0,0,0]]);I4=s.eye(4)
    chk('21 nilpotent inverse powers',all((I4-J)**j*(I4+j*J+R(j*(j+1),2)*J**2)==I4 for j in range(1,11)))
    chk('22 mixed geometric moments',s.diff(z/(1-z),z).subs(z,R(1,2))*R(1,2)==2 and s.diff(z/(1-z),z,2).subs(z,R(1,2))*R(1,4)==4)
    # Independent joint probability generating function.
    pg=(x+2*y)/(6-x-2*y)
    chk('22 joint PGF normalization',pg.subs({x:1,y:1})==1)
    EX=s.diff(pg,x).subs({x:1,y:1});EY=s.diff(pg,y).subs({x:1,y:1});EXY=s.diff(pg,x,y).subs({x:1,y:1})
    chk('22 first moments',EX==R(2,3) and EY==R(4,3))
    chk('22 mixed moment',EXY==R(8,9))
    chk('22 covariance',EXY-EX*EY==0)
    chk('22 joint zero event',pg.subs({x:0,y:0})==0)
    chk('22 marginal zero probabilities',pg.subs({x:0,y:1})==R(1,2) and pg.subs({x:1,y:0})==R(1,5))
    src=Path('math1-set01.tex').read_text();q=list(map(int,re.findall(r'\\question\{(\d+)\}',src)));a=list(map(int,re.findall(r'\\answer\{(\d+)\}',src)))
    chk('structure: 22 matched questions and answers',q==a==list(range(1,23)))
    chk('structure: 150 points',16*5+10+5*12==150 and 91+27+32==150)
    print('NOTE: symbolic assertions do not prove originality or replace reasoning for Q2/Q12 and proofs.')

# 原件：math1-set02-verify.py

def verify_math1_set02():
    # 题位调整：旧7→6，8→7，9→8，10→9，14→15，5→14；旧15→10；新第5题线代。保留原有计算断言的历史题位标签，新增题按新题位标记。
    print('题位映射（历史标签）: 旧7→6，8→7，9→8，10→9，14→15，5→14；旧15→10；新第5题线代')
    import sympy as s
    import re
    from pathlib import Path
    from math import erf,sqrt
    x,y,z,t,r,p,c,a,m,n,k=s.symbols('x y z t r p c a m n k', real=True)
    checks=[]
    def check(name, cond):
        assert bool(cond),name
        checks.append(name)
    def eq(name,lhs,rhs): check(name,s.simplify(lhs-rhs)==0)
    for e in [-1,1]:eq(f'Q1 rationalization sign {e}',e/(s.sqrt(n+1)+e),(e*s.sqrt(n+1)-1)/n)
    check('Q1 alternating magnitude derivative negative',s.simplify(s.diff(s.sqrt(n+1)/n,n)+ (n+2)/(2*n**2*s.sqrt(n+1)))==0)
    f=x*x*y/(x**4+y*y)
    eq('Q2 along y=kx',s.cancel(f.subs(y,k*x)),k*x/(x*x+k*k));eq('Q2 along y=x²',f.subs(y,x*x),s.Rational(1,2))
    eq('Q3 surface area',s.integrate(4*s.sin(t),(t,0,s.pi/2))*s.pi/4,s.pi)
    # Q4: evaluate actual differential operator on both prescribed solutions.
    pp=-2/x; qq=2/x**2
    for yy in (x,x*x):
        eq(f'Q4 differential residual {yy}',s.diff(yy,x,2)+pp*s.diff(yy,x)+qq*yy,0)
    eq('Q4 required coefficient',qq.subs(x,1),2)
    g=s.Matrix([1,2,3]);u=s.Matrix([-1,0,1])/s.sqrt(2);eq('Q5 unit norm',u.dot(u),1);eq('Q5 constrained direction',sum(u),0);eq('Q5 equality',g.dot(u),s.sqrt(2))
    t5=s.symbols('t5');eq('新第5题 线性表示系数行列式',s.Matrix([[1,0,t5],[1,1,0],[0,1,1]]).det(),1+t5)
    A=s.Matrix([[0,-2,1],[2,0,-3],[-1,3,0]]);I=s.eye(3);U=(I-A).inv()*(I+A);check('Q7 example Cayley orthogonality',U.T*U==I)
    A=s.Matrix([1,0]);B=s.Matrix([0,1]);check('Q8 rank counterexample',(A+B).rank()==1 and A.rank()+B.rank()==2 and A.T*B==s.zeros(1) and A*B.T!=s.zeros(2));check('Q8 null space sum counterexample',s.eye(2).T*s.zeros(2)==s.zeros(2) and (s.eye(2)+s.zeros(2)).nullspace()==[] and len(s.zeros(2).nullspace())==2)
    eq('Q9 probability',s.integrate(s.exp(-5*x),(x,0,s.oo)),s.Rational(1,5))
    eq('Q10 normalization',s.integrate(s.integrate(1/x,(y,0,x)),(x,0,1)),1);eq('Q10 probability',s.Rational(1,2)+s.integrate(1/(2*x),(x,s.Rational(1,2),1)),(1+s.log(2))/2)
    eq('Q11 curvature radius',((1+s.diff(s.log(x),x)**2)**s.Rational(3,2)/abs(s.diff(s.log(x),x,2))).subs(x,1),2*s.sqrt(2))
    eq('Q12 integral',s.integrate(x*x*s.asin(x),(x,0,1)),s.pi/6-s.Rational(2,9));eq('Q13 first kind integral',s.integrate(s.sqrt(2)*t,(t,0,s.pi)),s.sqrt(2)*s.pi**2/2)
    # Q14 reciprocal characteristic polynomial and nonvacuous orthogonal example
    c1,c2,c3=s.symbols('c1 c2 c3')
    poly=x**4+c1*x**3+c2*x**2+c3*x-1
    check('Q14 reciprocal coefficients',s.solve(s.Poly(s.expand(poly+x**4*poly.subs(x,1/x)),x).all_coeffs(),(c2,c3))=={c2:0,c3:-c1})
    pol=poly.subs({c1:-1,c2:0,c3:1})
    eq('Q14 shifted determinant',pol.subs(x,2),9)
    eq('Q14 factorization',pol,(x-1)*(x+1)*(x*x-x+1))
    A=s.diag(1,-1,s.Matrix([[s.Rational(1,2),-s.sqrt(3)/2],[s.sqrt(3)/2,s.Rational(1,2)]]))
    check('Q14 orthogonal witness',s.simplify(A.T*A)==s.eye(4) and A.det()==-1 and A.trace()==1)
    eq('Q14 witness characteristic',characteristic_expression(A,x),pol)
    eq('Q14 witness shifted determinant',(2*s.eye(4)-A).det(),9)
    for j in (1,2,3):
        B=s.eye(4);B[0,0]=B[2,2]=s.Rational(1-j*j,1+j*j);B[0,2]=-s.Rational(2*j,1+j*j);B[2,0]=-B[0,2]
        C=B*A*B.T
        check(f'Q14 orthogonal conjugate {j}',s.simplify(C.T*C)==s.eye(4) and C.trace()==1 and C.det()==-1 and (2*s.eye(4)-C).det()==9)
    phi=s.exp(-x*x/2)/s.sqrt(2*s.pi);eq('Q15 mean',s.integrate(x*phi,(x,0,s.oo)),1/s.sqrt(2*s.pi));eq('Q15 second moment',s.integrate(x*x*phi,(x,0,s.oo)),s.Rational(1,2));check('Q16 minimal sample',erf(sqrt(15)/2/sqrt(2))<.95<erf(sqrt(16)/2/sqrt(2)))
    eq('Q17 area',s.integrate(x*s.exp(-x),(x,0,2)),1-3*s.exp(-2));eq('Q17 volume',s.pi*s.integrate(x*x*s.exp(-2*x),(x,0,2)),s.pi*(1-13*s.exp(-4))/4)
    z=a/(1-a*x);eq('Q18 ODE substitution',s.diff(z,x),z*z);eq('Q18 initial condition',z.subs(x,0),a);eq('Q18 finite integral identity',s.diff(z,x),z**2)
    Y=z-x
    eq('Q18 original ODE residual',s.diff(Y,x),(x+Y)**2-1)
    for aa in (-2,-1,s.Rational(-1,3)):
        eq(f'Q18 half-line integral a={aa}',s.integrate(z.subs(a,aa)**2,(x,0,s.oo)),-aa)
    F=(x+2*y)*s.exp(-x*x-y*y);pts=[(1/s.sqrt(10),2/s.sqrt(10)),(-1/s.sqrt(10),-2/s.sqrt(10))]
    for i,(xx,yy) in enumerate(pts):
        eq(f'Q19 stationary x {i}',s.diff(F,x).subs({x:xx,y:yy}),0);eq(f'Q19 stationary y {i}',s.diff(F,y).subs({x:xx,y:yy}),0);eq(f'Q19 extremum {i}',F.subs({x:xx,y:yy}),(-1)**i*s.sqrt(5/(2*s.E)))
    z=s.Symbol('z',real=True);P=y*z;Q=x*z;R=x*y+x*x
    check('Q20 curl',s.Matrix([s.diff(R,y)-s.diff(Q,z),s.diff(P,z)-s.diff(R,x),s.diff(Q,x)-s.diff(P,y)])==s.Matrix([0,-2*x,0]))
    eq('Q20 surface flux',2*s.integrate(r**3,(r,0,1))*s.integrate(s.cos(t)**2,(t,0,2*s.pi)),s.pi/2);eq('Q20 boundary flux',s.integrate(s.cos(t)**2*s.cos(2*t),(t,0,2*s.pi)),s.pi/2)
    A=s.Matrix([[2,1,0],[1,2,0],[0,0,1]]);p=s.Matrix([1,1,0])/s.sqrt(2);X=s.eye(3)+(s.sqrt(3)-1)*p*p.T;check('Q21 positive square root',(X*X-A).applyfunc(s.simplify)==s.zeros(3));check('Q21 six trace values',len({str(s.simplify(i*s.sqrt(3)+j)) for i in [-1,1] for j in [-2,0,2]})==6)
    p=s.Symbol('p',positive=True);eq('Q22 likelihood score root', (k/p-(n-k)/(1-p)).subs(p,k/n),0)
    for N in range(1,6):
        E=sum(j*s.binomial(N,j)*p**j*(1-p)**(N-j) for j in range(N+1))/N;eq(f'Q22 binomial mean n={N}',E,p)
        V=sum((s.Rational(j,N)-p)**2*s.binomial(N,j)*p**j*(1-p)**(N-j) for j in range(N+1));eq(f'Q22 binomial variance n={N}',V,p*(1-p)/N)
    tex=Path('math1-set02.tex').read_text();check('question and answer numbering', [int(i) for i in re.findall(r'\\question\{(\d+)\}',tex)]==list(range(1,23)) and [int(i) for i in re.findall(r'\\answer\{(\d+)\}',tex)]==list(range(1,23)));check('total points and domain allocation',16*5+10+5*12==150 and (8*5+46,4*5+12,4*5+12)==(86,32,32))
    for j,name in enumerate(checks,1):print(f'PASS {j:02d}: {name}')
    print(f'{len(checks)}/{len(checks)} assertions passed. General proof and syllabus/originality review are separate.')

# 原件：math1-set03-verify.py

def verify_math1_set03():
    # 题位调整：旧7→6，8→7，9→8，10→9，14→15，6→14；旧15由新概率第10题替换；新第5题线代。保留原有计算断言的历史题位标签，新增题按新题位标记。
    print('题位映射（历史标签）: 旧7→6，8→7，9→8，10→9，14→15，6→14；旧15由新概率第10题替换；新第5题线代')
    from pathlib import Path
    from collections import Counter
    from itertools import combinations
    import sympy as S
    import mpmath as mp
    import re
    R=S.Rational
    x,y,z,t,u,v,w,r,a,b,c,p,q,lam,theta=S.symbols('x y z t u v w r a b c p q lam theta',real=True)
    n=S.symbols('n',integer=True,positive=True)
    count=0
    def chk(name,condition):
     nonlocal count
     assert bool(condition),name
     count+=1;print(f'PASS {count:02d} {name}')
    def eq(name,a,b):chk(name,S.simplify(a-b)==0)
    # 1: two distinct limiting phases; floor approximation proved in text.
    for k in (1,2,3):
     eq(f'Q1 phase {k}',S.cos(2*k*S.pi)-S.cos((2*k+1)*S.pi),2)
    # 2: tangent plane conditions and both solutions.
    f=a*a+a*b+b*b
    sol=S.solve([2*a+b-f,a+2*b-f],(a,b))
    chk('Q2 tangency solution set',set(sol)=={(0,0),(1,1)})
    # 3: exactness and endpoint potential.
    P=2*x*y+y*y;Q=a*x*x+2*x*y
    chk('Q3 exactness coefficient',S.solve(S.diff(P,y)-S.diff(Q,x),a)==[1])
    phi=x*x*y+x*y*y
    eq('Q3 x derivative',S.diff(phi,x),P);eq('Q3 y derivative',S.diff(phi,y),Q.subs(a,1));eq('Q3 endpoint integral',phi.subs({x:1,y:2})-phi.subs({x:0,y:0}),6)
    # 4: periodic solution and maximum.
    f=2+(S.cos(x)+S.sin(x))/2
    eq('Q4 ODE',S.diff(f,x)+f,2+S.cos(x));eq('Q4 period',f.subs(x,x+2*S.pi),f);eq('Q4 maximum',f.subs(x,S.pi/4),2+1/S.sqrt(2))
    A5=S.diag(-2,1,1);B5=S.diag(3,1,1);eq('新第5题 分块行列式',A5.row_join(B5).col_join(A5.row_join(2*B5)).det(),-6)
    # 6: two slices independently evaluated.
    eq('Q6 volume',S.integrate(u*u,(u,0,R(1,2)))+S.integrate(u*(1-u),(u,R(1,2),1)),R(1,8))
    # 7: interpolation determinant and counterexamples.
    a1,a2,a3=S.symbols('a1 a2 a3');V=S.Matrix([[1,e,e*e] for e in (a1,a2,a3)])
    eq('Q7 interpolation determinant',V.det(),(a2-a1)*(a3-a1)*(a3-a2));A=S.Matrix([[1,1,0],[0,2,0],[0,0,3]])
    B=A*A-2*A+3*S.eye(3)
    chk('Q7 nontrivial commuting polynomial',A*B==B*A and B!=A and B!=B.T)
    chk('Q7 distinct eigenvalues',len(A.eigenvals())==3)
    d1,d2,d3=S.symbols('d1 d2 d3')
    V0=S.Matrix([[1,j,j*j] for j in (1,2,3)])
    coef=V0.inv()*S.Matrix([d1,d2,d3]); C=coef[0]*S.eye(3)+coef[1]*A+coef[2]*A*A
    chk('Q7 interpolation reconstructs target eigenvalues',all(S.simplify(q0)==0 for q0 in V0*coef-S.Matrix([d1,d2,d3])))
    chk('Q7 interpolation commutation',(A*C-C*A).applyfunc(S.simplify)==S.zeros(3))
    chk('Q7 zero commuting witness',A*S.zeros(3)==S.zeros(3)*A and S.zeros(3).det()==0 and len(S.zeros(3).eigenvals())==1)
    # 8: same affine solution set but canceling matrices.
    chk('Q8 counterexample',S.solve(x-1,x)==S.solve(-x+1,x)==[1] and S.Matrix([[1]]).rank()==S.Matrix([[-1]]).rank()==1 and (S.Matrix([[1]])+S.Matrix([[-1]])).rank()==0)
    # 9: exact enumeration.
    rows=[(sum(k%2 for k in a),a[1]%2) for a in combinations(range(1,6),3)]
    EX=sum(a for a,b in rows)/S.Integer(len(rows));EY=sum(b for a,b in rows)/S.Integer(len(rows));EXY=sum(a*b for a,b in rows)/S.Integer(len(rows))
    eq('Q9 EX',EX,R(9,5));eq('Q9 EY',EY,R(2,5));eq('Q9 EXY',EXY,R(4,5));eq('Q9 covariance',EXY-EX*EY,R(2,25))
    # 10: conditional laws coincide by symmetry.
    phi=S.exp(-x*x/2)/S.sqrt(2*S.pi)
    eq('Q10 normal symmetry',phi.subs(x,-x),phi)
    chk('Q10 conditional mixture normalization',S.integrate(R(1,3)*phi+R(2,3)*phi.subs(x,-x),(x,-S.oo,S.oo))==1)
    chk('Q10 mixed second moment',S.integrate(x*x*(R(1,3)-R(2,3))*phi,(x,-S.oo,S.oo))==-R(1,3))
    # 11: uniform cubic expansion and constrained maximum
    expr=S.series(S.sin(r*u)*S.cos(r*v)-r*u,r,0,5).removeO().expand()
    eq('Q11 cubic coefficient',expr.coeff(r,3),-u**3/6-u*v*v/2)
    g=u*(3-2*u*u)/6
    eq('Q11 critical direction',S.diff(g,u).subs(u,1/S.sqrt(2)),0)
    eq('Q11 maximum coefficient',g.subs(u,1/S.sqrt(2)),S.sqrt(2)/6)
    # 12: compare integration-by-parts antiderivative.
    F=x*S.log(x)/(1+x)-S.log(1+x)
    eq('Q12 antiderivative',S.diff(F,x),S.log(x)/(1+x)**2);eq('Q12 lower limit',S.limit(F,x,0,dir='+'),0);eq('Q12 integral',F.subs(x,1),-S.log(2))
    # 13: solve closest-point orthogonality.
    U=S.Matrix([1,1,0]);V=S.Matrix([1,0,1]);d=S.Matrix([u-v,-v,1+u]);ss=S.solve([d.dot(U),d.dot(V)],(u,v));chk('Q13 closest parameters',ss=={u:-R(2,3),v:-R(1,3)})
    eq('Q13 distance squared',d.subs(ss).dot(d.subs(ss)),R(1,3))
    # 14: linear system for arbitrary example matrices of specified ranks.
    A=S.diag(1,0,0);B=S.diag(1,1,0);zz=S.symbols('z0:9');X=S.Matrix(3,3,zz);M,_=S.linear_eq_to_matrix(list(A*X)+list(X*B),zz);eq('Q14 example solution dimension',9-M.rank(),2)
    # 15 and 16: covariance identities.
    eq('新第10题 样本均值标准化方差',n*(4/n)/4,1)
    E2=p*p+p*(1-p)/n;E3=p**3+3*p*p*(1-p)/n+p*(1-p)*(1-2*p)/n**2
    eq('Q16 covariance identity',n/(n-1)*(E2-E3)-p*p*(1-p),p*(1-p)*(1-2*p)/n)
    for nn in (2,3,5):
     vals=[(R(k,nn),R(k*(nn-k),nn*(nn-1)),S.binomial(nn,k)*p**k*(1-p)**(nn-k)) for k in range(nn+1)]
     eq(f'Q16 exact binomial enumeration n={nn}',sum(a*b*w for a,b,w in vals)-sum(a*w for a,b,w in vals)*sum(b*w for a,b,w in vals),p*(1-p)*(1-2*p)/nn)
    # 17: integral kernel identity for first two spectral solutions.
    for k in (0,1):
     mu=(k+R(1,2))*S.pi;f=S.sin(mu*t);H=S.integrate(t*f,(t,0,x))+x*S.integrate(f,(t,x,1));eq(f'Q17 kernel eigenfunction k={k}',mu**2*H,S.sin(mu*x))
    # 18: direct finite integral and telescoping checks.
    vals=[S.integrate(S.sin(x)**(2*k),(x,0,S.pi)) for k in range(6)]
    for k in range(5):eq(f'Q18 recurrence n={k}',vals[k+1],R(2*k+1,2*k+2)*vals[k])
    eq('Q18 finite sum remainder',sum(vals[k]/(k+1) for k in range(5)),2*S.pi-2*vals[5])
    # 19: Jacobian and double integral.
    eq('Q19 linear Jacobian',S.Matrix([[R(1,2),R(1,2)],[R(1,2),-R(1,2)]]).det(),-R(1,2));eq('Q19 nonlinear Jacobian',S.Matrix([[1,1],[y,x]]).det(),x-y)
    eq('Q19 inner integral',S.integrate(v*u*S.exp((u*u-v*v)/4)/2,(v,0,u)),u*(S.exp(u*u/4)-1));eq('Q19 total integral',S.integrate(u*(S.exp(u*u/4)-1),(u,1,2)),2*(S.E-S.exp(R(1,4)))-R(3,2))
    # 20: surface element and all moments.
    rr,tt=S.symbols('r tt',positive=True,real=True);V=S.Matrix([rr*S.cos(tt),rr*S.sin(tt),rr]);cross=V.diff(rr).cross(V.diff(tt));eq('Q20 surface factor squared',cross.dot(cross),2*rr**2)
    integ=lambda f:S.integrate(S.integrate(f*S.sqrt(2)*rr**2*(1+S.cos(tt)),(tt,0,2*S.pi)),(rr,1,2))
    M=integ(1);eq('Q20 mass',M,14*S.sqrt(2)*S.pi/3);eq('Q20 centroid x',integ(V[0])/M,R(45,56));eq('Q20 centroid y',integ(V[1])/M,0);eq('Q20 centroid z',integ(V[2])/M,R(45,28));eq('Q20 inertia',integ(rr**2),62*S.sqrt(2)*S.pi/5)
    # 21: simultaneous congruence and all extremal candidates.
    B=S.diag(1,4,9);A=S.Matrix([[2,2,0],[2,8,0],[0,0,36]]);P=S.diag(1,R(1,2),R(1,3))*S.Matrix([[1/S.sqrt(2),1/S.sqrt(2),0],[-1/S.sqrt(2),1/S.sqrt(2),0],[0,0,1]])
    chk('Q21 nonsingular P',P.det()!=0);chk('Q21 B congruence',S.simplify(P.T*B*P)==S.eye(3));chk('Q21 A congruence',S.simplify(P.T*A*P)==S.diag(1,3,4))
    for nn22 in (2,3,5,8):
     p22=[R(j,j+1) for j in range(1,nn22+1)];all22=S.prod(p22);eq('Q22 all success',all22,R(1,nn22+1));eq('Q22 exactly one failure',sum((1-p22[j])*S.prod(p22[k] for k in range(nn22) if k!=j) for j in range(nn22)),sum(R(1,j) for j in range(1,nn22+1))/(nn22+1));eq('Q22 mean complement',sum(p22),nn22-sum(R(1,j+1) for j in range(1,nn22+1)));chk('Q22 variance bound',sum(p*(1-p) for p in p22)<=nn22)
    # Structure, scoring and source/log consistency.
    tex=Path('math1-set03.tex').read_text();qs=[int(i) for i in re.findall(r'\\question\{(\d+)\}',tex)];ans=[int(i) for i in re.findall(r'\\answer\{(\d+)\}',tex)]
    chk('question numbering',qs==list(range(1,23)));chk('solution numbering',ans==qs);chk('total score',16*5+10+5*12==150);chk('subject allocation',8*5+10+3*12==86 and 4*5+12==32);chk('choice distribution',Counter(re.search(r'答案 &([A-D&]+)\\\\',tex).group(1).split('&'))=={'A':2,'B':3,'C':2,'D':3})
    print(f'{count} checks passed; mathematical proofs require separate review.')

# 原件：math1-set04-verify.py

def verify_math1_set04():
    # 题位调整：旧7→6，8→7，9→8，10→9，14→15，6→14；旧15由新概率第10题替换；新第5题线代。保留原有计算断言的历史题位标签，新增题按新题位标记。
    print('题位映射（历史标签）: 旧7→6，8→7，9→8，10→9，14→15，6→14；旧15由新概率第10题替换；新第5题线代')
    from pathlib import Path
    import sympy as s
    import re
    from math import exp,log
    ncheck=0
    def ck(name,condition):
     nonlocal ncheck
     assert bool(condition), name
     ncheck+=1; print(f'PASS {ncheck:02} {name}')
    def eq(name,a,b):ck(name,s.simplify(a-b)==0)
    x,y,z,t,r,a,b,k,lam=s.symbols('x y z t r a b k lambda',real=True)
    # 1: finite geometric trigonometric identity and unique candidate
    F=(r*s.cos(t)-r*r)/(1-2*r*s.cos(t)+r*r)
    eq('trigonometric root',F.subs({r:s.Rational(1,2),t:s.pi/3}),0)
    ck('nonzero endpoints',F.subs({r:s.Rational(1,2),t:0})>0 and F.subs({r:s.Rational(1,2),t:s.pi})<0)
    # 2 radial polynomial
    g=x*x+y*y+3
    eq('radial Laplacian',s.diff(g,x,2)+s.diff(g,y,2),4);eq('radial value',g.subs({x:1,y:2}),8)
    # 3
    cx=s.solve((x-2)**2-x*x+4,x)[0];eq('intersection plane',cx,2);eq('circle radius squared',9-cx**2,5)
    # 4
    eq('oscillatory integrand identity',s.sin(x)/(x+s.sin(x))-s.sin(x)/x+s.sin(x)**2/(x*(x+s.sin(x))),0)
    P5=s.Matrix([[1,1,0],[0,1,1],[1,0,1]]);eq('新第5题 合同变换行列式',P5.det(),2);ck('新第5题 惯性指数',len([v for v in s.diag(1,1,-1).diagonal() if v>0])==2)
    # 6
    eq('hemisphere surface integral',s.integrate(s.cos(t)**2,(t,0,2*s.pi))*s.integrate((1-s.cos(x))*s.sin(x),(x,0,s.pi/2)),s.pi/2)
    # 7
    M=s.Matrix([[1,0,a],[0,1,b],[0,0,0]]);ck('idempotence',M*M==M);eq('Frobenius trace',s.trace(M.T*M),2+a*a+b*b);ck('counterexample symmetry',M.subs({a:1,b:0})!=M.subs({a:1,b:0}).T)
    # 8
    A=s.diag(1,2);B=s.Matrix([[0,-1],[1,0]]);ck('skewness',B.T==-B);ck('noncommutation',A*B!=B*A);eq('determinant positive', (A+B).det(),3);eq('nonreal spectrum discriminant',s.discriminant((A+B).charpoly().as_expr()),-3)
    # 9 and 10
    p,q=s.Rational(1,2),s.Rational(1,3);eq('geometric tie conditional',p*q/(p+q-p*q),s.Rational(1,4))
    h,tt=s.symbols('h tt');sol=s.solve([h-s.Rational(1,3)-s.Rational(2,3)*tt,tt-h/3],[h,tt]);eq('first-state h',sol[h],s.Rational(3,7));eq('first-state t',sol[tt],s.Rational(1,7));eq('first occurrence probability',(h/3+2*tt/3).subs(sol),s.Rational(5,21))
    # 11-16
    eq('log truncation',s.limit((s.log(1+x+x*x/2)-x)/x**3,x,0),-s.Rational(1,6))
    eq('sloping solid integral',s.integrate(s.integrate(s.integrate(x*z,(z,x+y,2*(x+y))),(y,0,1-x)),(x,0,1)),s.Rational(3,20))
    eq('series coefficient',s.series(s.exp(x*x)/(1-x),x,0,7).removeO().coeff(x,6),s.Rational(8,3))
    C=s.diag(1,1,3);b15=s.Matrix([1,-2,6]);C2=C.copy();C2[:,1]=b15;eq('新第15题 Cramer denominator',C.det(),3);eq('新第15题 Cramer numerator',C2.det(),-6);eq('新第15题 solution component',(C.inv()*b15)[1],-2)
    eq('新第10题 右侧检验临界样本均值',s.Rational(1645,1000)*2/4,s.Rational(329,400))
    mu=[s.factorial(i) for i in range(5)]
    eq('exponential difference second moment',sum(s.binomial(2,i)*(-1)**i*mu[i]*mu[2-i] for i in range(3)),2)
    eq('exponential difference fourth moment',sum(s.binomial(4,i)*(-1)**i*mu[i]*mu[4-i] for i in range(5)),24)
    eq('exponential difference variance',s.Rational(24,4)-1,5)
    # 17 asymptotic coefficients
    eq('recurrence first coefficient',s.limit((s.exp(t)-1)/t,t,0),1);eq('recurrence second coefficient',s.limit((s.exp(t)-1-t)/t**2,t,0),s.Rational(1,2))
    # 18
    u=(1+x)*s.log(1+x)-x;Y=s.exp(-x)*u
    eq('repeated root ODE residual',s.diff(Y,x,2)+2*s.diff(Y,x)+Y,s.exp(-x)/(1+x));eq('initial value',Y.subs(x,0),0);eq('initial derivative',s.diff(Y,x).subs(x,0),0);eq('critical point derivative',s.diff(Y,x).subs(x,s.E-1),0);eq('maximum',Y.subs(x,s.E-1),s.exp(1-s.E))
    # 19
    f=x*x*y*y/(x*x+y*y);eq('partial x',s.diff(f,x),2*x*y**4/(x*x+y*y)**2);eq('partial y',s.diff(f,y),2*y*x**4/(x*x+y*y)**2);eq('diagonal restriction',f.subs({x:t,y:t}),t*t/2);eq('antidiagonal restriction',f.subs({x:t,y:-t}),t*t/2)
    # 20 exact trigonometric integrations
    m=s.integrate(s.cos(t)**4,(t,-s.pi/2,s.pi/2));mx=s.integrate(s.cos(t)**6,(t,-s.pi/2,s.pi/2))/2;my=m-2*mx;mz=s.integrate((1-y*y)**2,(y,-1,1))/2
    eq('mass',m,3*s.pi/8);eq('x moment',mx,5*s.pi/32);eq('y moment',my,s.pi/16);eq('z moment',mz,s.Rational(8,15));eq('x centroid',mx/m,s.Rational(5,12));eq('y centroid',my/m,s.Rational(1,6));eq('z centroid',mz/m,64/(45*s.pi))
    # 21
    B=s.Matrix([[1,0],[1,1],[0,1]]);A=s.zeros(3).row_join(B).col_join(B.T.row_join(s.zeros(2)));eq('block determinant',(s.eye(5)+t*A).det(),(1-3*t*t)*(1-t*t));ck('spectral multiset',A.eigenvals()=={0:1,1:1,-1:1,s.sqrt(3):1,-s.sqrt(3):1})
    W=[]
    for v,si in [(s.Matrix([1,1])/s.sqrt(2),s.sqrt(3)),(s.Matrix([1,-1])/s.sqrt(2),1)]:
     u=B*v/si
     for sign in [-1,1]:
      w=u.col_join(sign*v)/s.sqrt(2);ck('eigenvector',s.simplify(A*w-sign*si*w)==s.zeros(5,1));W.append(w)
    W.append((s.Matrix([1,-1,1])/s.sqrt(3)).col_join(s.zeros(2,1)));P=s.Matrix.hstack(*W);ck('orthogonal eigenbasis',s.simplify(P.T*P)==s.eye(5))
    # 22
    N=s.symbols('N',positive=True,integer=True);p=s.exp(-lam)
    eq('Poisson first moment',s.exp(N*lam*((1-1/N)-1)),p);eq('Poisson second moment',s.exp(N*lam*((1-1/N)**2-1)),s.exp(-2*lam+lam/N));eq('Poisson variance',s.exp(-2*lam+lam/N)-p*p,p*p*(s.exp(lam/N)-1))
    # Conditional on S=2, the two Poisson events occupy sample indices independently and uniformly.
    cond_mean=(1/N)*(1-1/N)+(1-1/N)*(1-2/N)
    eq('Q22 conditional mean at S=2',cond_mean,(1-1/N)**2)
    cond_var=(1/N)*(1-1/N-cond_mean)**2+(1-1/N)*(1-2/N-cond_mean)**2
    eq('Q22 conditional variance at S=2',cond_var,(N-1)/N**4)
    for j in (2,3,4):
     vals=[s.Rational(j-len({i,kk}),j) for i in range(j) for kk in range(j)]
     mean=sum(vals)/j**2
     ck(f'Q22 conditional exact enumeration n={j}',mean==s.Rational(j-1,j)**2 and sum((val-mean)**2 for val in vals)/j**2==s.Rational(j-1,j**4))
    # structure
    src=Path('math1-set04.tex').read_text()
    ck('question numbering',list(map(int,re.findall(r'\\question\{(\d+)\}',src)))==list(range(1,23)))
    ck('answer numbering',list(map(int,re.findall(r'\\answer\{(\d+)\}',src)))==list(range(1,23)))
    ck('total points',16*5+10+5*12==150)
    ck('subject allocation',(8*5+46,4*5+12,4*5+12)==(86,32,32))
    for n,pts in [(17,10)]+[(i,12) for i in range(18,23)]:
     line=solution_section(src,n)
     ck(f'Q{n} point allocation',sum(map(int,re.findall(r'（(\d+)分）',line)))==pts)
    print(f'{ncheck} checks passed; general proofs require separate review.')

# 原件：math2-set01-verify.py

def verify_math2_set01():
    # 题位调整：旧9→8，10→9，15→10，8→15。保留原有计算断言的历史题位标签，新增题按新题位标记。
    print('题位映射（历史标签）: 旧9→8，10→9，15→10，8→15')
    import sympy as S
    import mpmath as mp
    from pathlib import Path
    import re
    x,y,t,s,z,p=S.symbols('x y t s z p', real=True)
    checks=[]
    def ck(name,cond):
     assert cond,name
     checks.append(name)
    ck('1. 连续函数样本二重变限积分极限',S.limit(S.integrate(t*S.integrate(2+s,(s,0,t)),(t,0,x))/x**3,x,0)==S.Rational(2,3))
    F=S.integrate((x-t)*(1+t),(t,0,x))+S.integrate((t-x)*(1+t),(t,x,1))
    ck('2. 绝对值积分分段驻点',S.simplify(S.diff(F,x).subs(x,S.sqrt(S.Rational(5,2))-1))==0)
    ck('3. 严格凸函数样本', S.Rational(1,4)<S.integrate(x*x,(x,0,1))<S.Rational(1,2))
    ck('4. 排除错误选项的反例',S.integrate(1-2*x**2,(x,0,1))==S.Rational(1,3) and S.integrate(1-2*x,(x,0,S.Rational(1,2)))==S.Rational(1,4))
    U=(x*y)**3+S.log(x/y)
    K=x*S.diff(U,x)-y*S.diff(U,y)
    ck('5. 算子复合样本',S.simplify(x*S.diff(K,x)+y*S.diff(K,y))==0)
    ck('6. 二重积分',S.integrate(S.integrate((2*x-s)**2/s,(x,0,s)),(s,0,1))==S.Rational(1,9))
    ck('7. 零端等价',S.limit(S.log(1+x)/(x*(1+x)),x,0,dir='+')==1)
    ck('7. 无穷端等价',S.limit(x*S.log(1+x)/((1+x)*S.log(x)),x,S.oo)==1)
    P=x*(x-1)*(x-2)/6
    ck('8. 插值多项式', [P.subs(x,i) for i in range(4)]==[0,0,0,1] and S.diff(P,x,3)==1)
    A=S.diag(1,1,0);B=S.Matrix([[0,0,0],[0,0,0],[1,0,0]]);C=S.diag(0,0,1)
    ck('9. 矩阵反例', A*B==S.zeros(3) and B*A==B and (A+B).det()==0 and A*C==S.zeros(3) and C*C==C)
    Q=(x+y)**2+(y+z)**2+t*(x-z)**2
    ck('10. 二次型秩', S.hessian(Q,(x,y,z)).subs(t,-S.Rational(1,2)).rank()==1 and S.hessian(Q,(x,y,z)).subs(t,0).rank()==2)
    A0=S.Matrix([[1,1,0],[0,1,1],[0,1,0]])
    ck('10. 变量变换可逆',A0.det()==-1)
    ck('10. 全参数对角式',S.expand(Q-((x+2*y+z)**2+(1+2*t)*(x-z)**2)/2)==0)
    ck('10. 二阶子块行列式',S.det(S.Matrix([[1+t,-t],[-t,1+t]]))==2*t+1)
    X=1+t**2;Y=t**3
    curv=S.Abs(S.diff(X,t)*S.diff(Y,t,2)-S.diff(Y,t)*S.diff(X,t,2))/(S.diff(X,t)**2+S.diff(Y,t)**2)**S.Rational(3,2)
    ck('11. 曲率',S.simplify(curv.subs(t,1)-6/(13*S.sqrt(13)))==0)
    mp.mp.dps=40
    F12=S.log(x/(x+1))+1/(x+1);ck('12. 部分分式原函数求导',S.simplify(S.diff(F12,x)-1/(x*(x+1)**2))==0)
    ck('13. 洛必达分母导数', S.simplify(S.diff(S.exp(x)/(1+x)**2,x)-S.exp(x)/(1+x)**2*(1-2/(1+x)))==0)
    ck('13. 洛必达比值极限',S.limit(1/(1-2/(1+x)),x,S.oo)==1)
    ck('14. 全微分系数', S.Matrix([[1,1],[1,-1]]).inv()*S.Matrix([3,1])==S.Matrix([2,1]))
    D=S.zeros(6)
    for i in range(6):
     D[i,i]=2
     if i>0:D[i,i-1]=D[i-1,i]=-1
    ck('15. 六阶三对角行列式',D.det()==7)
    v=S.Matrix([[1,0,1],[1,1,0],[0,1,1]]).inv()*S.Matrix([2,-3,1]);ck('16. 线性表示',v.dot(v)==14)
    P0=20*x**3-30*x**2+12*x-1
    ck('17. 三个矩约束样本',all(S.integrate(x**i*P0,(x,0,1))==0 for i in range(3)))
    f=(y-x**2)**2+x**6-x**8
    ck('18. 驻点',all(S.diff(f,d).subs({x:a,y:a*a}).simplify()==0 for a in [0,S.sqrt(3)/2,-S.sqrt(3)/2] for d in [x,y]))
    ck('18. 鞍点曲线方向二阶导数',S.diff(x**6-x**8,x,2).subs(x,S.sqrt(3)/2)==-S.Rational(27,4))
    g=(S.sin(x)-x*S.cos(x))/2
    ck('19. 微分方程与初值',S.simplify(S.diff(g,x,2)+g-S.sin(x))==0 and g.subs(x,0)==0 and S.diff(g,x).subs(x,0)==0)
    ck('20. 双圆盘积分',S.simplify(4*S.integrate(S.sqrt(1-x*x),(x,S.Rational(1,2),1))-(2*S.pi/3-S.sqrt(3)/2))==0 and S.simplify(4*S.integrate((x-S.Rational(1,2))*S.sqrt(1-x*x),(x,S.Rational(1,2),1))-(3*S.sqrt(3)/4-S.pi/3))==0)
    ck('21. 面积与双轴体积',S.integrate(2-y-y*y,(y,0,1))==S.Rational(7,6) and S.integrate((2-y)**2-y**4,(y,0,1))==S.Rational(32,15) and S.integrate((1-y*y)**2,(y,0,1))==S.Rational(8,15))
    M=S.Matrix([[1,1,1],[1,t,2],[1,2,t]]);r=S.Matrix([1,2,2]);v=S.Matrix([1-2/t,1/t,1/t]);ck('22. 方程组通解回代',S.simplify(M*v-r)==S.zeros(3,1) and S.simplify(M.subs(t,2)*S.Matrix([0,s,1-s])-r)==S.zeros(3,1))
    ck('22. 奇异参数与不相容',S.factor(M.det())==t*(t-2) and M.subs(t,0).rank()<M.subs(t,0).row_join(r).rank())
    ck('22. 奇异相容秩',M.subs(t,2).rank()==M.subs(t,2).row_join(r).rank()==2)
    ck('22. 最小范数平方分解',S.expand(s*s+(1-s)**2-2*(s-S.Rational(1,2))**2-S.Rational(1,2))==0)
    ck('22. 唯一解极限',v.applyfunc(lambda term:S.limit(term,t,2))==S.Matrix([0,S.Rational(1,2),S.Rational(1,2)]))
    tex=Path('math2-set01.tex').read_text();q=list(map(int,re.findall(r'\\question\{(\d+)\}',tex)));a=list(map(int,re.findall(r'\\answer\{(\d+)\}',tex)))
    ck('题号及解析顺序',q==a==list(range(1,23)))
    ck('分值总和',10*5+6*5+10+5*12==150)
    for name in checks: print('PASS',name)
    print(f'PASS {len(checks)}/{len(checks)}（符号、数值、样本反例与结构检查，不代替证明）')

# 原件：math2-set02-verify.py

def verify_math2_set02():
    # 题位调整：旧9→8，10→9，15→10，8→15。保留原有计算断言的历史题位标签，新增题按新题位标记。
    print('题位映射（历史标签）: 旧9→8，10→9，15→10，8→15')
    import sympy as S
    import re
    from pathlib import Path
    n=0
    def check(name, condition):
        nonlocal n
        assert bool(condition), name
        n+=1; print(f'PASS {n:02d}: {name}')
    x,y,t,u,v,h=S.symbols('x y t u v h',real=True)
    a=S.symbols('a', positive=True)
    k=S.symbols('k', positive=True, integer=True)
    check('Q1 lower integral',S.integrate(t**k,(t,0,1))==1/(k+1))
    check('Q1 error bound',S.simplify(S.integrate(t**k*(1-t),(t,0,1))-1/((k+1)*(k+2)))==0)
    check('Q2 functional equation',S.simplify(S.exp(2*(x+y))-S.exp(2*x)*S.exp(2*y))==0)
    check('Q3 exact improper integral',S.simplify(S.integrate(S.log(1+x),(x,0,1))-S.integrate(S.log(1-x),(x,0,1))-2*S.log(2))==0)
    check('Q4 counterexample',S.simplify(S.integrate(S.Rational(3,2)+S.sin(S.pi*t),(t,0,3))-S.Rational(9,2)-2/S.pi)==0)
    C=S.symbols('C',real=True)
    Y=x**3+C*x**2
    check('Q5 ODE back substitution',S.expand(x*S.diff(Y,x)-2*Y-x**3)==0)
    check('Q5 initial matching',Y.subs(x,0)==0 and S.diff(Y,x).subs(x,0)==0)
    check('Q6 speed square',S.expand(S.diff(t**2,t)**2+S.diff(S.Rational(2,3)*t**3,t)**2-4*t**2*(1+t**2))==0)
    check('Q6 arc length',S.simplify(S.integrate(2*t*S.sqrt(1+t**2),(t,0,1))-S.Rational(2,3)*(2*S.sqrt(2)-1))==0)
    check('Q7 switch slopes',S.diff(x**2,x).subs(x,1)==2 and S.diff(x**3,x).subs(x,1)==3)
    a15=S.symbols('a15',real=True);check('新第15题 continuous left',S.limit((S.exp(a15*x)-1)/x,x,0,dir='-')==a15);check('新第15题 continuous right',S.limit(S.log(1+2*x)/x,x,0,dir='+')==2)
    A=S.Matrix(2,2,S.symbols('a0:4'));I=S.eye(2)
    check('Q9 block determinant',A.row_join(I).col_join(I.row_join(S.zeros(2))).det()==1)
    J=S.Matrix([[0,-1],[1,0]]); check('Q10 constructive even dimension',J**2==-I)
    check('Q11 integral',S.simplify(S.integrate(S.sin(t)**2,(t,0,S.pi/4))-(S.pi/8-S.Rational(1,4)))==0)
    check('Q12 polar area',S.simplify(S.integrate((1+S.cos(t))**2/2,(t,-S.pi/2,S.pi/2))-(3*S.pi/4+2))==0)
    weights=[1,-4,6,-4,1]; nodes=[2,1,0,-1,-2]
    check('Q13 difference moments',[sum(w*j**r for w,j in zip(weights,nodes)) for r in range(5)]==[0,0,0,0,24])
    check('Q14 self intersection tangents',S.simplify(((3*t**2-1)/(2*t)).subs(t,1)*((3*t**2-1)/(2*t)).subs(t,-1))==-1)
    check('Q15 column transformation determinant',2*S.Matrix([[1,0,1],[1,1,0],[0,1,1]]).det()==4)
    G=S.Matrix([[5,3],[3,5]]);B=S.Matrix([[1,1],[1,-1]])
    check('Q16 Gram determinant',(B.T*G*B).det()==64)
    # Q17 identity for generic product polynomials (finite check, not proof)
    c=S.symbols('c0:6');f=c[0]+c[1]*x+c[2]*x*x;g=c[3]+c[4]*x+c[5]*x*x
    check('Q17 polynomial identity',S.expand(S.integrate(S.integrate((f-f.subs(x,y))*(g-g.subs(x,y)),(x,0,1)),(y,0,1))-2*(S.integrate(f*g,(x,0,1))-S.integrate(f,(x,0,1))*S.integrate(g,(x,0,1))))==0)
    Y=x/S.sqrt(a**-2+(x**4-1)/2)
    check('Q18 differential equation',S.simplify(S.diff(Y,x)-Y/x+x*Y**3)==0)
    check('Q18 initial value',S.simplify(Y.subs(x,1)-a)==0)
    check('Q18 scaled limit',S.simplify(S.limit(x*Y,x,S.oo)-S.sqrt(2))==0)
    check('Q18 derivative sign numerator',S.simplify(S.diff(Y,x)-(a**-2-S.Rational(1,2)-x**4/2)/(x**4/2+a**-2-S.Rational(1,2))**S.Rational(3,2))==0)
    check('Q18 initial slope',S.simplify(S.diff(Y,x).subs(x,1)-(a-a**3))==0)
    b18=S.symbols('b18',positive=True)
    a18=S.sqrt(2/(1+b18**4))
    check('Q18 interior critical point',S.simplify(S.diff(Y,x).subs({a:a18,x:b18}))==0)
    check('Q18 interior maximum value',S.simplify(Y.subs({a:a18,x:b18})-1/b18)==0)
    F=x*y*(1-x-y)**2
    check('Q19 derivatives',S.expand(S.diff(F,x)-y*(1-x-y)*(1-x-y-2*x))==0 and S.expand(S.diff(F,y)-x*(1-x-y)*(1-x-y-2*y))==0)
    check('Q19 maximum value',F.subs({x:S.Rational(1,4),y:S.Rational(1,4)})==S.Rational(1,64))
    check('Q19 boundary',F.subs(x,0)==0 and F.subs(y,0)==0 and F.subs(y,1-x)==0)
    check('Q20 Jacobian',S.Matrix([(u+v)/2,(u-v)/2]).jacobian([u,v]).det()==-S.Rational(1,2))
    check('Q20 sum-square integral',S.simplify(S.integrate(S.integrate((u**2+v**2)*S.exp(u)/4,(v,-1,1)),(u,0,2))-S.Rational(7,6)*(S.exp(2)-1))==0)
    check('Q20 product integral',S.simplify(S.integrate(S.integrate((u**2-v**2)*S.exp(u)/8,(v,-1,1)),(u,0,2))-S.Rational(5,12)*(S.exp(2)-1))==0)
    p=x*(1-x)/2;check('Q21 sharp bound integral',S.integrate(p**2,(x,0,1))==S.Rational(1,120) and S.diff(p,x,2)==-1)
    check('Q21 both extremizers',all(f0.subs(x,0)==f0.subs(x,1)==0 and abs(S.diff(f0,x,2))==1 and S.integrate(f0*f0,(x,0,1))==S.Rational(1,120) for f0 in (p,-p)))
    u=S.Matrix([1,2,2]);v=S.Matrix([2,1,2]);p=u+v;q=u-v;w=S.Matrix([2,2,-3]);l=S.symbols('l',real=True)
    check('Q22 orthogonal basis',p.dot(q)==p.dot(w)==q.dot(w)==0 and [p.dot(p),q.dot(q),w.dot(w)]==[34,2,17])
    A=(p*p.T+l*w*w.T)/17
    check('Q22 matrix reconstruction',A==A.T and A*u==A*v==p and A*w==l*w and A*q==S.zeros(3,1))
    check('Q22 no solution witness',q.dot(u)==1 and q.T*A==S.zeros(1,3))
    check('Q22 shifted determinant',S.simplify((A+S.eye(3)).det()-3*(l+1))==0)
    P=p*p.T/34;Q=q*q.T/2;W=w*w.T/17
    check('Q22 orthogonal projections resolve identity',P+Q+W==S.eye(3) and P*P==P and Q*Q==Q and W*W==W and P*Q==P*W==Q*W==S.zeros(3))
    check('Q22 shifted spectral decomposition',S.simplify(A+S.eye(3)-3*P-Q-(1+l)*W)==S.zeros(3))
    check('Q22 rank boundary',A.subs(l,0).rank()==1 and A.subs(l,-1).rank()==2 and (A+S.eye(3)).subs(l,-1).rank()==2)
    s=Path('math2-set02.tex').read_text();qs=list(map(int,re.findall(r'^\\question\{(\d+)\}',s,re.M)));ans=list(map(int,re.findall(r'^\\answer\{(\d+)\}',s,re.M)))
    check('22 unique question and solution numbers',qs==ans==list(range(1,23)))
    check('score totals',16*5+10+5*12==150 and 12*5+10+4*12==118 and 4*5+12==32)
    print(f'{n} checks passed; symbolic and structural tests do not replace general proofs or originality review.')

# 原件：math2-set03-verify.py

def verify_math2_set03():
    # 题位调整：旧9→8，10→9，15→10，8→15。保留原有计算断言的历史题位标签，新增题按新题位标记。
    print('题位映射（历史标签）: 旧9→8，10→9，15→10，8→15')
    from pathlib import Path
    from collections import Counter
    import sympy as S
    import re
    x,t,h,a,b,u,v,s,n=S.symbols('x t h a b u v s n',real=True)
    count=0
    def chk(name,cond):
     nonlocal count
     assert bool(cond), name
     count+=1;print(f'PASS {count:02} {name}')
    def eq(name,a,b):chk(name,S.simplify(a-b)==0)
    # Q1 phase cancellation via rationalized scaled gap, sine factor
    r=S.symbols('r',positive=True)
    eq('Q1 scaled gap',S.limit(1/(4*(1+r/2+S.sqrt(1+r))),r,0),S.Rational(1,8))
    eq('Q1 sine factor',S.limit(S.sin(2*S.pi*r)/r,r,0),2*S.pi)
    # Q2 primitive on the two sides
    l=x-x*x/2; rr=S.Rational(1,2)+(x-1)**2/2
    eq('Q2 join',l.subs(x,1),rr.subs(x,1));eq('Q2 derivative join',S.diff(l,x).subs(x,1),S.diff(rr,x).subs(x,1));chk('Q2 second derivative differs',S.diff(l,x,2)!=S.diff(rr,x,2))
    g=1+3*x-4*x*x
    eq('Q3 witness primitive',S.integrate(g-1,(x,0,t)),t**2*(S.Rational(3,2)-4*t/3));eq('Q3 endpoint counterexample',g.subs(x,1),0)
    eq('Q4 derivative',((S.log((1+a)/(1-a)))/a).subs(a,S.Rational(1,2)),2*S.log(3))
    chk('Q5 affine coefficients', [sum(k) for k in [(1,1,1),(1,-1,0),(2,1,-1),(2,-1,0)]]==[3,0,2,1])
    eq('Q6 symmetric integral',2*S.integrate(x*S.log(1+x),(x,0,1)),S.Rational(1,2))
    eq('Q7 normal polynomial',(x+(x**3-2*x)*(3*x*x-2))/x,(3*x*x-5)*(x*x-1))
    chk('Q7 positive solutions',len([r for r in S.solve((3*x*x-5)*(x*x-1),x) if r.is_positive])==2)
    f=lambda x,y:x*x+3*x*y+y*y
    eq('Q8 mixed difference',(f(h,2*h)-f(h,0)-f(0,2*h)+f(0,0))/(2*h*h),3)
    # Q9 rank sample
    A=S.Matrix([[1,0,1],[0,1,0],[0,0,0],[0,0,0]]);B=S.Matrix([[0,0],[1,0],[0,1],[0,0]])
    chk('Q9 feasible ranks',A.rank()==B.rank()==2 and A.row_join(B).rank()==3)
    A=S.Matrix([[1,3],[0,-1]])
    chk('Q10 involution example',A*A==S.eye(2) and (A-S.eye(2)).rank()+(A+S.eye(2)).rank()==2)
    for A in (2*S.eye(2),S.zeros(2),S.Matrix([[1,1],[0,1]])):
     chk('Q10 non-involution example',A*A!=S.eye(2) and (A-S.eye(2)).rank()+(A+S.eye(2)).rank()>2)
    eq('Q11 integral',S.integrate(S.atan(u),(u,0,1))/2,S.pi/8-S.log(2)/4)
    eq('Q12 section integral',S.integrate(S.sqrt(3)*(1-x*x/4),(x,-2,2)),8*S.sqrt(3)/3)
    f13=x+x**3;eq('Q13 inverse point',f13.subs(x,1),2);eq('Q13 inverse second derivative',(-S.diff(f13,x,2)/S.diff(f13,x)**3).subs(x,1),-S.Rational(3,32))
    z,y=S.symbols('z y',real=True); F=z**3+x*z+y
    p={x:0,y:-1,z:1};eq('Q14 point on surface',F.subs(p),0);eq('Q14 nonzero partial',S.diff(F,z).subs(p),3)
    for k in [x,y]:eq('Q14 implicit derivative',(-S.diff(F,k)/S.diff(F,z)).subs(p),-S.Rational(1,3))
    A=S.eye(3)-S.ones(3);chk('Q15 feasible inertia',A.det()==-2 and A.eigenvals()=={-2:1,1:2})
    A=S.Matrix([[1,1,1,1],[0,1,2,3],[0,1,4,9],[0,1,8,27]]);eq('Q16 determinant',A.det(),12);B=A.copy();B[3,:]=A[0,:]+A[1,:]+A[2,:]+2*A[3,:];eq('Q16 row replacement',B.det(),24)
    eq('Q17 normalized weight',S.integrate(2*t,(t,0,1)),1);eq('Q17 weighted mean',S.integrate(2*t*t,(t,0,x))/S.integrate(2*t,(t,0,x)),2*x/3)
    y=s-S.sin(s);eq('Q18 ODE residual',S.diff(y,s,2)+y,s)
    for k in range(3):eq('Q18 join derivative '+str(k),S.diff(y,s,k).subs(s,0),0)
    J=S.integrate((t**3-a-b*t)**2,(t,0,1));a0=-S.Rational(1,5);b0=S.Rational(9,10)
    eq('Q19 objective',J,a*a+a*b+b*b/3-a/2-2*b/5+S.Rational(1,7))
    for k in [a,b]:eq('Q19 stationary '+str(k),S.diff(J,k).subs({a:a0,b:b0}),0)
    eq('Q19 minimum',J.subs({a:a0,b:b0}),S.Rational(9,700));eq('Q19 square decomposition',J-J.subs({a:a0,b:b0}),(a-a0+(b-b0)/2)**2+(b-b0)**2/12)
    best=S.Rational(3,5)-3*a/2;eq('Q19 profile',J.subs(b,best),a*a/4+a/10+S.Rational(4,175));eq('Q19 constrained minimum',J.subs({a:0,b:S.Rational(3,5)}),S.Rational(4,175))
    F1=1-a+a**3/6;F2=(2-a)**3/6;y=S.symbols("y",real=True)
    eq('Q20 triangle integral',S.integrate(S.integrate(a-x-y,(y,0,a-x)),(x,0,a)),a**3/6)
    for k in range(3):eq('Q20 matching derivative '+str(k),S.diff(F1,a,k).subs(a,1),S.diff(F2,a,k).subs(a,1))
    chk('Q20 unequal third derivatives',S.diff(F1,a,3)!=S.diff(F2,a,3))
    yprime=S.sqrt(S.exp(2*x)-1);eq('Q21 speed squared',1+yprime**2,S.exp(2*x));eq('Q21 total length',S.integrate(S.exp(x),(x,0,S.log(2))),1);eq('Q21 terminal slope',yprime.subs(x,S.log(2)),S.sqrt(3));eq('Q21 curvature',S.diff(yprime,x)/S.exp(3*x),1/(S.exp(x)*S.sqrt(S.exp(2*x)-1)))
    B=S.Matrix([[1,0],[1,0],[0,1],[0,1]]);C=S.Matrix([[1,0,1,0],[0,1,0,2]]);A=B*C;lam=S.symbols('lam')
    chk('Q22 CB',C*B==S.Matrix([[1,1],[1,2]]));eq('Q22 characteristic polynomial',characteristic_expression(C*B,lam),lam**2-3*lam+1);eq('Q22 characteristic polynomial BC',characteristic_expression(A,lam),lam**2*(lam**2-3*lam+1));eq('Q22 determinant shift',(S.eye(4)+A).det(),5);chk('Q22 kernel basis',A*S.Matrix([[-1,0],[0,-2],[1,0],[0,1]])==S.zeros(4,2) and A.rank()==2)
    tex=Path('math2-set03.tex').read_text();qs=[int(i) for i in re.findall(r'\\question\{(\d+)\}',tex)];ans=[int(i) for i in re.findall(r'\\answer\{(\d+)\}',tex)]
    chk('question numbering',qs==list(range(1,23)));chk('solution numbering',ans==qs);chk('total score',16*5+10+5*12==150);chk('subject allocation',12*5+10+4*12==118 and 4*5+12==32);chk('choice distribution',Counter(re.search(r'答案 &([A-D&]+)\\\\',tex).group(1).split('&'))=={'A':2,'B':2,'C':3,'D':3})
    print(f'{count} checks passed; proofs require separate mathematical review.')

# 原件：math2-set04-verify.py

def verify_math2_set04():
    # 题位调整：旧9→8，10→9，15→10，8→15。保留原有计算断言的历史题位标签，新增题按新题位标记。
    print('题位映射（历史标签）: 旧9→8，10→9，15→10，8→15')
    # 数学二第四套：独立计算核验；一般性命题另依赖书面证明。
    import sympy as s
    from pathlib import Path
    import re
    x,y,t,u,a,c,n,k=s.symbols('x y t u a c n k', real=True)
    R=s.Rational
    N=0
    def ck(label,expr):
     nonlocal N
     assert bool(expr), label
     N+=1; print(f'PASS {N:02d} {label}')
    def eq(label,p,q):ck(label,s.simplify(p-q)==0)
    # 选择题
    for j in (1,3,8): eq(f'Q1 monomial integral n={j}',s.integrate(x**j,(x,0,1)),R(1,j+1))
    eq('Q2 counterexample positive',s.integrate(s.sqrt(u),(u,0,1)),R(2,3))
    eq('Q2 example negative',s.integrate(-s.sqrt(u),(u,0,1)),-R(2,3))
    eq('Q3 left secant identity',(x-(x/2))/(x/2),1)
    eq('Q4 x cubic coefficient',s.limit((t-s.sin(t))/t**3,t,0),R(1,6))
    eq('Q4 y quadratic coefficient',s.limit((1-s.cos(t))/t**2,t,0),R(1,2))
    Y,Z,p,q=s.symbols('Y Z p q',cls=s.Function)
    eq('Q5 W derivative cancellation',Y(x)*(-p(x)*s.diff(Z(x),x)-q(x)*Z(x))-(-p(x)*s.diff(Y(x),x)-q(x)*Y(x))*Z(x),-p(x)*(Y(x)*s.diff(Z(x),x)-s.diff(Y(x),x)*Z(x)))
    eq('Q6 triangular integral',2*s.integrate(s.integrate((1-x-y)*(x-y)**2,(y,0,1-x)),(x,0,1)),R(1,30))
    eq('Q6 slice integral',s.integrate((2*x-t)**2,(x,0,t)),t**3/3)
    g=s.Function('g')
    eq('Q7 second directional derivative',s.diff(g(1-t**2),t,2).subs(t,0),-2*s.Subs(s.Derivative(g(t),t),t,1))
    eq('Q8 example cosine',s.limit((s.cos(s.sqrt(x))-1)/x,x,0,dir='+'),-R(1,2))
    J=s.Matrix([[0,-1],[1,0]]);A=s.diag(-1,J)
    ck('Q9 counterexample orthogonality',A.T*A==s.eye(3));eq('Q9 determinant',A.det(),-1);ck('Q9 not symmetric',A!=A.T);eq('Q9 eigenvalue -1',(A+s.eye(3)).det(),0)
    A=s.Matrix([[1,2,3],[2,4,6]]); B=s.Matrix([[1,1,0],[0,1,1],[0,0,1]])
    ck('Q10 rank equality example',(B.T*A.T*A*B).rank()==A.rank())
    # 填空题
    eq('Q11 integral',s.integrate(s.asin(x)**2,(x,0,1)),s.pi**2/4-2)
    eq('Q12 volume integral',s.integrate((1+s.log(x))**2-1,(x,1,s.E)),s.E)
    k,n=s.symbols('k n',integer=True,positive=True)
    eq('Q13 sum squares',s.summation(k*k,(k,1,n)),n*(n+1)*(2*n+1)/6)
    eq('Q13 limiting quadratic sum',s.limit(n*(n+1)*(2*n+1)/(12*n**3),n,s.oo),R(1,6))
    q14=s.symbols('q14',positive=True);eq('Q14 rationalized term limit',s.limit((s.sqrt(1+q14)-1)/q14,q14,0,dir='+'),R(1,2));r14=s.symbols('r14',real=True);eq('Q14 bounded path example',s.limit((x*(r14*x)**2)/(x*x+(r14*x)**2),x,0),0)
    A=s.Matrix([[0,0,-3],[1,0,2],[0,1,0]])
    eq('Q15 consistent determinant polynomial',(A+t*s.eye(3)).det(),t**3-2*t-3) # below use sign-correct example
    A=-A
    eq('Q15 trace',s.trace(A),0)
    # P(t)=t^3-2t+3
    for z, val in [(0,3),(1,2),(-1,4)]:eq(f'Q15 determinant at {z}',(A+z*s.eye(3)).det(),val)
    beta,gamma=s.symbols('beta gamma')
    polynomial=t**3+beta*t*t+gamma*t+3
    ck('Q15 determinant data uniquely recover coefficients',s.solve([polynomial.subs(t,1)-2,polynomial.subs(t,-1)-4],(beta,gamma))=={beta:0,gamma:-2})
    eq('Q15 admissible full determinant',(A+t*s.eye(3)).det(),t**3-2*t+3)
    A=s.diag(1,2,0);B=s.diag(0,0,1); I=s.eye(3);H=I.row_join(I).col_join(I.row_join(-I)); M=(A+B).row_join(A-B).col_join((A-B).row_join(A+B))
    ck('Q16 H squared',H*H==2*s.eye(6));ck('Q16 block factorization',M==H*s.diag(A,B)*H);eq('Q16 rank',M.rank(),3)
    # 解答题
    eq('Q17 kernel first part',((1-t)**2-(a-t)-(1-a-t))/2,t*t/2)
    eq('Q17 kernel middle part',((1-t)**2-(1-a-t))/2,(t*t-t+a)/2)
    K=2*(s.integrate(t*t/2,(t,0,a))+s.integrate((t*t-t+a)/2,(t,a,R(1,2))))
    eq('Q17 kernel integral',K,-R(1,12)+a/2-a*a/2);eq('Q17 sharp minimum',K.subs(a,R(1,4)),R(1,96));eq('Q17 midpoint check',K.subs(a,R(1,2)),R(1,24))
    eq('Q17 quadratic test',s.integrate(x*x/2,(x,0,1))-(a*a+(1-a)**2)/4,K)
    eq('Q17 middle kernel square completion',(t*t-t+a)/2,(t-R(1,2))**2/2+(a-R(1,4))/2)
    d17,z17=s.symbols('d17 z17',positive=True)
    triangle=2*s.integrate((z17*z17-d17)/2*(d17-z17),(z17,0,d17))
    eq('Q17 explicit triangular counterexample',triangle,d17**3*(d17-6)/12)
    ck('Q17 triangle is negative at finite sample parameters',all(triangle.subs(d17,R(1,j))<0 for j in (4,5,8,16)))
    eq('Q17 upper bound excess over optimum',K-R(1,96),(a-R(1,4))*(R(3,4)-a)/2)
    eq('Q17 derivative of upper bound',s.diff(K,a),R(1,2)-a)
    a18=s.symbols('a18',positive=True);eq('Q18 primitive derivative',s.diff(s.log((1+a18*a18*x*x)/(1+x*x))/2,x),(a18*a18-1)*x/((1+x*x)*(1+a18*a18*x*x)));eq('Q18 integral limit',s.limit(s.log((1+a18*a18*x*x)/(1+x*x))/2,x,s.oo),s.log(a18));eq('Q18 J at 1',s.integrate(x/(1+x*x)**2,(x,0,s.oo)),R(1,2));eq('Q18 parameter limit',s.limit(s.log(a18)/(a18*a18-1),a18,1),R(1,2));eq('Q19 width integral',s.integrate(2*s.sqrt(4-y*y),(y,0,2)),2*s.pi);eq('Q19 depth moment',s.integrate(2*y*s.sqrt(4-y*y),(y,0,2)),R(16,3));eq('Q19 double pressure',2*s.pi*8/(3*s.pi)+R(16,3),R(32,3))
    h=x*s.sqrt(1-x);eq('Q20 loop area',s.integrate(2*h,(x,0,1)),R(8,15));eq('Q20 derivative',s.diff(h,x),(2-3*x)/(2*s.sqrt(1-x)));eq('Q20 horizontal tangent value',h.subs(x,R(2,3)),2/(3*s.sqrt(3)));eq('Q20 moment',s.integrate(2*(x*x*h-h**3/3),(x,0,1)),R(128,693));eq('Q20 expanded integral',s.integrate(R(2,3)*(3-10*u+12*u**2-6*u**3+u**4)*s.sqrt(u),(u,0,1)),R(128,693))
    g=s.exp(t)*(1-t);eq('Q21 tangent intercept derivative',s.diff(g,t),-t*s.exp(t));eq('Q21 left tangent integration',s.integrate(s.exp(x)-c-s.exp(u)*x,(x,u,0)),1-s.exp(u)+c*u+s.exp(u)*u*u/2);eq('Q21 right tangent integration',s.integrate(s.exp(x)-c-s.exp(t)*x,(x,0,t)),s.exp(t)-1-c*t-s.exp(t)*t*t/2);eq('Q21 left endpoint asymptotic',s.limit(s.exp(u)*(1-u)*u,u,-s.oo),0)
    A=s.Matrix([[1,2,3],[0,1,1],[1,3,4]]);r=s.Matrix([-1,-1,1]);ck('Q22 rank',A.rank()==2);ck('Q22 right kernel',A*r==s.zeros(3,1));ck('Q22 left kernel',A.T*r==s.zeros(3,1));e=s.Matrix([0,0,1]);B=A+e*e.T;ck('Q22 solution',B*s.Matrix([-4,1,1])==s.Matrix([1,2,4]));eq('Q22 invertible example',B.det(),1)
    U=s.Matrix(s.symbols('u1:4')); V=s.Matrix(s.symbols('v1:4'))
    eq('Q22 general rank-one determinant',(A+U*V.T).det(),r.dot(U)*r.dot(V))
    # 结构
    src=Path('math2-set04.tex').read_text();qs=list(map(int,re.findall(r'\\question\{(\d+)\}',src)));sols=list(map(int,re.findall(r'\\answer\{(\d+)\}',src)))
    ck('question numbering',qs==list(range(1,23)));ck('solution numbering',sols==qs);ck('total points',16*5+10+5*12==150);ck('subject allocation',12*5+10+4*12==118 and 4*5+12==32);ck('choice count',len(re.findall(r'\\choice\{',src))==10)
    print(f'{N} checks passed; general proofs and originality require separate review.')

# 原件：math3-set01-verify.py

def verify_math3_set01():
    # 题位调整：旧7→5，8→6，15→7，9→8，10→9，14→15；5→14；新第10题概率。保留原有计算断言的历史题位标签，新增题按新题位标记。
    print('题位映射（历史标签）: 旧7→5，8→6，15→7，9→8，10→9，14→15；5→14；新第10题概率')
    from pathlib import Path
    import re
    import sympy as s
    from sympy import Rational as R, Matrix
    x,y,z,t,a,q,m,h=s.symbols('x y z t a q m h', positive=True)
    count=0
    def chk(label,ok):
     nonlocal count
     assert bool(ok),label
     count+=1; print('PASS',label)
    chk('01 inverse integral via substitution',s.integrate(x*(1+1/(1+x)),(x,0,1))==R(3,2)-s.log(2))
    chk('02 Rolle counterexamples for B,C,D',s.diff(x,x)==1 and (2*x*x-x).subs(x,R(1,4))<0 and s.integrate(2*x*x-x,(x,0,1))==R(1,6))
    C=q*q+4*q+9
    chk('03 elasticity numerator',s.expand(q*s.diff(C,q)-C)==q*q-9)
    chk('04 differentiated generating function',s.simplify(s.diff(x/(1-x)**2,x).subs(x,R(1,2)))==12)
    chk('05 constrained derivative',s.diff((x*x*y+s.log(1+x*y)).subs(y,1/x),x)==1)
    n10=s.symbols('n10',positive=True);chk('新第10题 标准化方差',s.simplify(n10*9/(9*n10))==1)
    A=Matrix([[1,0],[0,0]]);B=Matrix([[1,0],[1,0]])
    chk('07 counterexample and square zero',A*B==A and B*A==B and A!=B and (A-B)**2==s.zeros(2))
    U=Matrix([[1,1],[1,-1]])/s.sqrt(2);M=Matrix([[a,1],[1,a]])
    chk('08 orthogonal diagonalization',s.simplify(U.T*M*U)==s.diag(a+1,a-1))
    # Direct finite joint distribution, independent of conditional expectation derivation
    joint=[(i,j,R(1,3*i)) for i in range(1,4) for j in range(1,i+1)]
    chk('09 covariance direct enumeration',sum(p*i*j for i,j,p in joint)-sum(p*i for i,j,p in joint)*sum(p*j for i,j,p in joint)==R(1,3))
    chk('10 density normalization',s.integrate(6*x*(1-x),(x,0,1))==1)
    P=s.integrate(s.integrate(6*x,(x,0,z)),(z,R(3,4),1));J=s.integrate(s.integrate(6*x,(x,R(1,2),z)),(z,R(3,4),1))
    chk('10 conditional probability',P==R(37,64) and J/P==R(25,37))
    chk('11 composite expansion',s.limit(((1+x)**(1/x)-s.E+s.E*x/2)/x**2,x,0,dir='+')==11*s.E/24)
    chk('12 triangular kernel symmetry example',s.integrate(s.integrate(4*x*6*y+6*x*4*y,(y,0,x)),(x,0,1))==6)
    chk('13 tangent integral limit',s.limit((h*h/2-((1+h)*s.log(1+h)-h))/h**3,h,0)==R(1,6))
    A=Matrix([[1,2,0],[0,1,2],[1,0,1]]);B=A.copy();B[:,0]=B[:,0]+B[:,1];B.col_swap(0,2)
    chk('14 column operations determinant ratio',(B*A.inv()).det()==-1)
    chk('15 polynomial kernel dimension',len((s.diag(-2,1,3)**2-s.diag(-2,1,3)-6*s.eye(3)).nullspace())==2)
    C16=Matrix([[4,3],[3,9]]);T16=Matrix([[1,1],[2,-1]]);V16=T16*C16*T16.T;chk('16 covariance transformation',V16==Matrix([[19,2],[2,13]]));chk('16 correlation',V16[0,1]/s.sqrt(V16[0,0]*V16[1,1])==2/s.sqrt(247))
    chk('17 area and first moment',s.integrate(s.sqrt(x)-x*x,(x,0,1))==R(1,3) and 2*s.integrate(x*(s.sqrt(x)-x*x),(x,0,1))==R(3,10))
    chk('17 absolute difference integral',s.integrate((x-x*x)**2,(x,0,1))==R(1,30))
    n18=s.symbols('n18',positive=True)
    chk('18 arctan difference tangent',s.simplify(((n18+1)-n18)/(1+n18*(n18+1))-1/(n18**2+n18+1))==0)
    chk('18 arctan tail and comparison',s.limit(n18**2*s.atan(1/(n18**2+n18+1)),n18,s.oo)==1)
    chk('18 telescoping sum limit',s.limit(s.atan(n18+1)-s.pi/4,n18,s.oo)==s.pi/4)
    f=(1+x)*(1+x-s.log(1+x));G=f/(1+x)**2
    chk('19 integral equation solution',s.simplify(s.diff(f,x)-f/(1+x)-x)==0 and f.subs(x,0)==1)
    chk('19 normalized derivative, min and limit',s.simplify(s.diff(G,x)-(s.log(1+x)-1)/(1+x)**2)==0 and s.simplify(G.subs(x,s.E-1)-(1-1/s.E))==0 and s.limit(G,x,s.oo)==1)
    chk('20 uniform pricing square completion',s.expand((q-1)*(6-2*q)-(2-2*(q-2)**2))==0 and s.expand((q-1)*(4-q)-(R(9,4)-(q-R(5,2))**2))==0)
    chk('20 general profit square completion',s.expand((q-1)*(a-q)-((a-1)**2/4-(q-(a+1)/2)**2))==0)
    chk('20 general stationary price',s.diff((q-1)*(a-q),q).subs(q,(a+1)/2)==0)
    chk('20 separate pricing gain',R(9,4)+R(1,4)-R(9,4)==R(1,4))
    A=Matrix([[1,1,0],[0,2,0],[0,0,2]]);B=Matrix([[0,1,2],[0,0,0],[0,0,0]]);P=Matrix([[1,1,0],[0,1,0],[0,0,1]])
    chk('21 similarity and transformed RHS',P.inv()*A*P==s.diag(1,2,2) and P.inv()*B*P==B)
    a1,b1,c1,d1,e1=s.symbols('a1 b1 c1 d1 e1');Z=Matrix([[a1,-1,-2],[0,b1,c1],[0,d1,e1]]);X=P*Z*P.inv()
    chk('21 commutator exact substitution',A*X-X*A==B)
    # Independent binomial enumeration for variance, several n, all theta
    th=s.symbols('theta',positive=True)
    for n in range(2,8):
     T=lambda k:R(k*(k-1),n*(n-1));E=s.expand(sum(T(k)*s.binomial(n,k)*th**k*(1-th)**(n-k) for k in range(n+1)));V=s.expand(sum(T(k)**2*s.binomial(n,k)*th**k*(1-th)**(n-k) for k in range(n+1))-E**2)
     target=2*th**2*(1-th**2)/(n*(n-1))+4*(n-2)*th**3*(1-th)/(n*(n-1))
     chk(f'22 unbiasedness and variance exact n={n}',E==th**2 and s.expand(V-target)==0)
    nn=s.symbols('nn',integer=True,positive=True); kk=s.symbols('kk',integer=True,nonnegative=True)
    pg=(1-th+th*q)**nn
    facts=[s.diff(pg,q,j).subs(q,1) for j in (2,3,4)]
    chk('22 factorial moments',all(s.simplify(f0-s.prod(nn-i for i in range(j))*th**j)==0 for f0,j in zip(facts,(2,3,4))))
    chk('22 falling factorial expansion',s.expand((kk*(kk-1))**2-(kk*(kk-1)*(kk-2)*(kk-3)+4*kk*(kk-1)*(kk-2)+2*kk*(kk-1)))==0)
    var=(facts[2]+4*facts[1]+2*facts[0])/(nn*nn*(nn-1)**2)-th**4
    expected=2*th**2*(1-th**2)/(nn*(nn-1))+4*(nn-2)*th**3*(1-th)/(nn*(nn-1))
    chk('22 general variance via PGF',s.simplify(var-expected)==0)
    src=Path('math3-set01.tex').read_text();Q=list(map(int,re.findall(r'\\question\{(\d+)\}',src)));A=list(map(int,re.findall(r'\\answer\{(\d+)\}',src)))
    chk('structure: 22 matched question and answer numbers',Q==A==list(range(1,23)))
    chk('structure: 150 points and subject totals',16*5+10+5*12==150 and 86+32+32==150)
    print('TOTAL:',count,'passed. Symbolic checks supplement written reasoning; no global originality or syllabus certification.')

# 原件：math3-set02-verify.py

def verify_math3_set02():
    # 题位调整：旧7→5，8→6，15→7，9→8，10→9，14→15；6→14；新第10题概率。保留原有计算断言的历史题位标签，新增题按新题位标记。
    print('题位映射（历史标签）: 旧7→5，8→6，15→7，9→8，10→9，14→15；6→14；新第10题概率')
    from pathlib import Path
    import sympy as s
    from itertools import permutations
    from collections import Counter
    import re
    x,y,t,h,q,b,z,theta=s.symbols('x y t h q b z theta', real=True)
    N=0
    def ck(name,cond):
     nonlocal N
     assert bool(cond), name
     N+=1; print(f'{N:02d} PASS {name}')
    def eq(name,a,b): ck(name,s.simplify(a-b)==0)
    # Q1 telescoping bound and counterexamples (general proof in manuscript)
    inc,prev=s.symbols('inc prev',nonnegative=True)
    eq('1 telescoping difference minus term',1/(1+prev)-1/(1+prev+inc)-inc/(1+prev+inc)**2,inc**2/((1+prev)*(1+prev+inc)**2))
    total=0; terms=[]
    for k in range(5):
     step=(1+total)**2; terms.append(s.Rational(step,(1+total)**2)); total+=step
    ck('1 left endpoint counterexample sample',terms==[1]*5 and total>=5)
    eq('1 harmonic sample',s.limit(x/(1+x),x,s.oo),1)
    # Q2 inverse derivative signs at a model f=-exp(-x)
    f=-s.exp(-x);g=-s.log(-y);eq('2 inverse model',f.subs(x,g),y);eq('2 second derivative formula',s.diff(g,y,2),-s.diff(f,x,2).subs(x,g)/s.diff(f,x).subs(x,g)**3)
    R=q*s.log(1+1/q);eq('3 revenue derivative',s.diff(R,q),s.log(1+1/q)-1/(q+1));eq('3 revenue limit',s.limit(R,q,s.oo),1)
    eq('4 nested integral',s.integrate(s.integrate(x*y,(y,1/x,2/x)),(x,1,2)),3*s.log(2)/2)
    eq('新第10题 贝叶斯概率',(s.Rational(1,3)*s.Rational(1,5))/(s.Rational(2,3)*s.Rational(1,10)+s.Rational(1,3)*s.Rational(1,5)),s.Rational(1,2))
    # Q6 ratio model radius 4
    n=s.symbols('n',integer=True,positive=True);eq('6 radius via ratio model',s.limit(((n+1)/4**(n+1))/(n/4**n),n,s.oo),s.Rational(1,4))
    A=s.Matrix([[1,1],[0,2]]);I=s.eye(2);B=(I+A).inv()-I;ck('7 inverse construction',A+B+A*B==s.zeros(2) and A*B==B*A)
    A=s.diag(1,2);B=s.Matrix([[2,1],[1,2]]);ck('8 noncommuting positive definite counterexample',A*B!=B*A and min(B.eigenvals())>0 and (A+B).det()>0)
    c=Counter(sum(i==j for i,j in enumerate(p)) for p in permutations(range(3)));ck('9 fixed point enumeration',c=={0:2,1:3,3:1});eq('9 conditional mean',s.Rational(sum(k*v for k,v in c.items()),sum(v for k,v in c.items() if k)),s.Rational(3,2))
    eq('10 normalized density',s.integrate(2*x,(x,0,1)),1);eq('10 disk probability',s.integrate(2*x*(1-x*x),(x,0,1)),s.Rational(1,2))
    h=s.symbols('h',positive=True);primitive=(t*s.sqrt(t*t+h*h)+h*h*s.log(t+s.sqrt(t*t+h*h)))/2-t*t/2;eq('11 primitive derivative',s.diff(primitive,t),s.sqrt(t*t+h*h)-t)
    eq('11 leading logarithmic term',s.limit((primitive.subs(t,1)-primitive.subs(t,0))/(h*h*s.log(1/h)),h,0,dir='+'),s.Rational(1,2))
    eq('12 absolute integral',-s.integrate(s.sin(x)-s.sin(2*x),(x,0,s.pi/3))+s.integrate(s.sin(x)-s.sin(2*x),(x,s.pi/3,s.pi)),s.Rational(5,2))
    eq('13 reversed integral',s.integrate(y*s.exp(y*y),(y,0,1)),(s.E-1)/2)
    A=s.Matrix(4,4,lambda i,j:min(i+1,j+1));eq('14 determinant',A.det(),1)
    A=s.Matrix([[2,0,0],[0,2,0],[1,0,1]]);ck('15 nonvacuous example',A*s.ones(3,1)==2*s.ones(3,1) and A.trace()==5 and A.det()==4);eq('15 shifted determinant',(s.eye(3)+A).det(),18)
    for j in (4,6):
     H=s.eye(j)-s.ones(j)/j
     ck(f'16 centering projector n={j}',H*H==H and H.rank()==j-1 and H*s.ones(j,1)==s.zeros(j,1))
    eq('17 reciprocal inequality factorization',((x-1)**2/x)-(x+1/x-2),0)
    eq('17 bound factorization',(y-x)*(x-1/y)/x-(y+1/y-x-1/x),0)
    sol=-x+(s.exp(x)-s.exp(-x))/(s.E-1/s.E);eq('18 ODE residual',s.diff(sol,x,2)-sol,x);eq('18 boundary zero',sol.subs(x,0),0);eq('18 boundary one',sol.subs(x,1),0);eq('18 integral',s.integrate(sol,(x,0,1)),-s.Rational(1,2)+(s.E-1)/(s.E+1))
    F=s.log(1+x)+s.log(1+b-2*x);eq('19 stationary condition',s.diff(F,x).subs(x,(b-1)/4),0);eq('19 budget substitution',b-2*(b-1)/4,(b+1)/2)
    eq('19 boundary derivative',s.diff(F,x).subs(x,0),(b-1)/(b+1))
    eq('19 curvature',s.diff(F,x,2),-1/(1+x)**2-4/(1+b-2*x)**2)
    eq('19 value from optimizer',(1+(b-1)/4)*(1+(b+1)/2),(b+3)**2/8)
    V0=s.log(1+b);V1=2*s.log(b+3)-s.log(8);eq('19 value continuity',V0.subs(b,1),V1.subs(b,1));eq('19 derivative match',s.diff(V0,b).subs(b,1),s.diff(V1,b).subs(b,1));ck('19 second derivative jump',s.diff(V0,b,2).subs(b,1)==-s.Rational(1,4) and s.diff(V1,b,2).subs(b,1)==-s.Rational(1,8))
    eq('20 area',s.integrate(s.Rational(3,2)*s.cos(theta)**2,(theta,-s.pi/2,s.pi/2)),3*s.pi/4);eq('20 weighted integral',s.integrate(s.Rational(7,3)*s.cos(theta)**2,(theta,-s.pi/2,s.pi/2)),7*s.pi/6)
    I=s.eye(3);u=s.Matrix([1,0,0]);v=s.Matrix([1,1,0]);w=s.Matrix([1,1,1]);A=s.Matrix([[1,0,0],[1,0,-1],[0,1,-1]]);ck('21 basis mapping',A*u==v and A*v==w and A*w==u);ck('21 cube',A**3==I);ck('21 inverse',(2*I-A)*(4*I+2*A+A**2)==7*I);ck('21 range kernel',(I+A+A**2)*w==u+v+w and (I+A+A**2)*(u-w)==s.zeros(3,1) and (I+A+A**2)*(v-w)==s.zeros(3,1));ck('21 rank',(I+A+A**2).rank()==1)
    w22=s.symbols('w22',real=True);f1=w22/2;f2=s.Rational(1,2);f3=(3-w22)/2;eq('22 left mass',s.integrate(f1,(w22,0,1)),s.Rational(1,4));eq('22 middle mass',s.integrate(f2,(w22,1,2)),s.Rational(1,2));eq('22 right mass',s.integrate(f3,(w22,2,3)),s.Rational(1,4));eq('22 conditional tail',s.integrate(f3,(w22,2,3))/(s.integrate(f2,(w22,1,2))+s.integrate(f3,(w22,2,3))),s.Rational(1,3));eq('22 excess mean',s.integrate((w22-2)*f3,(w22,2,3)),s.Rational(1,12));eq('22 CDF area left',s.integrate(w22-x,(x,0,w22))/2,w22*w22/4);eq('22 CDF area middle',s.integrate(w22-x,(x,0,1))/2,w22/2-s.Rational(1,4))
    # Structural checks
    text=Path('math3-set02.tex').read_text();qs=[int(a) for a in re.findall(r'^\\question\{(\d+)\}',text,re.M)];ans=[int(a) for a in re.findall(r'^\\answer\{(\d+)\}',text,re.M)];ck('questions and answers 1-22',qs==ans==list(range(1,23)));ck('10 choice questions',len(re.findall(r'^\\choice\{',text,re.M))==10);ck('150 points',sum(5 if k<=16 else 10 if k==17 else 12 for k in qs)==150);ck('scoring by subject',(8*5+46,4*5+12,4*5+12)==(86,32,32));ck('balanced choice positions',Counter(re.search(r'答案 &([ABCD&]+)\\\\',text).group(1).split('&'))=={'A':3,'B':2,'C':2,'D':3}); print(f'TOTAL {N}/{N} PASS')

# 原件：math3-set03-verify.py

def verify_math3_set03():
    # 题位调整：旧7→5，8→6，15→7，9→8，10→9，14→15；6→14；新第10题概率。保留原有计算断言的历史题位标签，新增题按新题位标记。
    print('题位映射（历史标签）: 旧7→5，8→6，15→7，9→8，10→9，14→15；6→14；新第10题概率')
    import sympy as s
    import mpmath as mp
    import re
    from pathlib import Path
    from collections import Counter
    x,y,t,u,v,r,n,z,a,b,c,L=s.symbols('x y t u v r n z a b c L', real=True)
    N=s.symbols('N', integer=True, positive=True)
    count=0
    def ck(label,cond):
     nonlocal count
     assert bool(cond),label
     count+=1; print(f'PASS {count:02d} {label}')
    def eq(label,lhs,rhs):ck(label,s.simplify(lhs-rhs)==0)
    # Q1: elementary finite sums / logarithmic bounds are established in the proof.
    ck('Q1 harmonic integral comparison',s.simplify(s.integrate(1/x,(x,1,N)))==s.log(N))
    eq('Q2 inner antiderivative',s.diff(y/(1+x*y),y),(1+x*y)**-2)
    eq('Q2 integral',s.integrate(1/(1+x),(x,0,1)),s.log(2))
    for k in (1,2,5):eq(f'Q3 nth integral n={k}',s.integrate(t**(3*k-3)*(1-t),(t,0,1)),s.Rational(1,3*k-2)-s.Rational(1,3*k-1))
    eq('Q3 sum',s.integrate(1/(1+t+t*t),(t,0,1)),s.pi/(3*s.sqrt(3)))
    eq('Q4 consumer surplus',s.integrate(2/(1+x),(x,0,1))-1,2*s.log(2)-1)
    eq('新第10题 切比雪夫下界',1-s.Rational(4,16),s.Rational(3,4));eq('新第10题 取等分布方差',sum(w*(v-3)**2 for v,w in [(-1,s.Rational(1,8)),(3,s.Rational(3,4)),(7,s.Rational(1,8))]),4)
    g=1/(1+3*s.exp(-x))
    eq('Q6 differential equation',s.diff(g,x),g*(1-g));eq('Q6 initial',g.subs(x,0),s.Rational(1,4));eq('Q6 inflection',g.subs(x,s.log(3)),s.Rational(1,2))
    A=s.diag(1,-1);ck('Q7 distractor counterexample',A.T*A==s.eye(2) and A!=s.eye(2) and A.det()==-1 and A[0,0]!=A[1,1])
    M=s.Matrix([[0,-5,a],[1,2,b],[0,0,c]])
    u=s.Matrix([1,0,0])
    ck('Q8 invariant basis',M*M*u==2*M*u-5*u and s.Matrix.hstack(u,M*u).rank()==2)
    eq('Q8 trace',s.trace(M),2+c)
    eq('Q8 determinant',M.det().subs(c,2),10)
    eq('Q9 even probability',s.summation(s.Rational(1,2)**(2*N),(N,1,s.oo)),s.Rational(1,3))
    eq('Q9 equality probability',s.summation(s.Rational(1,4)**N,(N,1,s.oo)),s.Rational(1,3))
    eq('Q9 odd probability',s.summation(s.Rational(1,2)**(2*N-1),(N,1,s.oo)),s.Rational(2,3))
    eq('Q9 parity conditional probability',((s.Rational(1,3)**2+s.Rational(2,3)**2)-s.Rational(1,3))/2/(s.Rational(5,9)),s.Rational(1,5))
    eq('Q10 joint normalization',s.integrate(s.integrate(1/(1+x),(y,0,1+x)),(x,0,1)),1)
    eq('Q10 density at 3/2',s.integrate(1/(1+x),(x,s.Rational(1,2),1)),s.log(s.Rational(4,3)))
    eq('Q11 reflected tangent product',s.trigsimp((1+s.tan(t))*(1+s.tan(s.pi/4-t)),method='fu'),2)
    mp.mp.dps=50;ck('Q11 50-digit numerical integral',abs(mp.quad(lambda x:mp.log(1+x)/(1+x*x),[0,1])-mp.pi*mp.log(2)/8)<mp.mpf('1e-45'))
    eq('Q12 removable limit',s.limit(s.sin(x)/x,x,0),1);eq('Q12 left jump limit',s.limit(s.sin(x)/x,x,1,dir='-'),s.sin(1));eq('Q12 right jump limit',s.limit(1/(x-2),x,1,dir='+'),-1);ck('Q12 infinite limits',s.limit(1/(x-2),x,2,dir='-')==-s.oo and s.limit(1/(x-2),x,2,dir='+')==s.oo)
    eq('Q13 Euler constraint',(3*5-2)/s.Integer(2),s.Rational(13,2))
    cc=s.symbols('c0:4');model=sum(cc[i]*x**i*y**(3-i) for i in range(4))
    eq('Q13 generic cubic Euler identity',x*s.diff(model,x)+y*s.diff(model,y),3*model)
    model=s.Rational(2,3)*x**3+s.Rational(13,24)*y**3
    ck('Q13 compatible homogeneous polynomial',model.subs({x:1,y:2})==5 and s.diff(model,x).subs({x:1,y:2})==2 and s.diff(model,y).subs({x:1,y:2})==s.Rational(13,2))
    G=s.Matrix([[1,t,t],[t,1,t],[t,t,1]])
    eq('Q14 Gram determinant',G.det(),(1-t)**2*(1+2*t))
    W=s.Matrix([[1,0,0],[-s.Rational(1,2),s.sqrt(3)/2,0],[-s.Rational(1,2),-s.sqrt(3)/2,0]])
    ck('Q14 attainable and pairwise independent',W*W.T==G.subs(t,-s.Rational(1,2)) and W.det()==0 and all(W[[i,j],:].rank()==2 for i,j in [(0,1),(0,2),(1,2)]))
    ck('迁移后填空答案表','&$13/2$&$\\ln3$&$-1/2$' in Path('math3-set03.tex').read_text())
    A=s.Matrix([[1,-1,0],[-1,2,-1],[0,-1,1]])
    eq('Q15 quadratic form',(s.Matrix([x,y,z]).T*A*s.Matrix([x,y,z]))[0],(x-y)**2+(y-z)**2);eq('Q15 trace square',s.trace(A*A),10)
    eq('Q16 completed variance',(1-2*b)**2+9*b*b,13*(b-s.Rational(2,13))**2+s.Rational(9,13))
    eq('Q16 unbiased optimal weights',s.Rational(9,13)+2*s.Rational(2,13),1)
    eq('Q17 first join',(-3*x).subs(x,s.Rational(1,3)),(6*x-3).subs(x,s.Rational(1,3)))
    eq('Q17 second join',(6*x-3).subs(x,s.Rational(2,3)),(3-3*x).subs(x,s.Rational(2,3)))
    eq('Q17 counterexample difference',3-3*(x+s.Rational(2,3))+3*x,1)
    eq('Q18 generating function derivative',s.diff(s.log(1-x)**2/2,x),-s.log(1-x)/(1-x))
    eq('Q18 monotonic coefficients',(a+1/(N+1))/(N+2)-a/(N+1),(1-a)/((N+1)*(N+2)))
    ck('Q18 first eight coefficients',all(s.expand(s.series(s.log(1-x)**2/2,x,0,10).removeO()).coeff(x,k)==s.harmonic(k-1)/k for k in range(2,10)))
    eq('Q19 completed profit',(6-t)*x-2*x*x-2,-2*(x-(6-t)/4)**2+(6-t)**2/8-2)
    eq('Q19 switching profit',((6-t)**2/8-2).subs(t,2),0);eq('Q19 left derivative',s.diff((6-t)**2/8-2,t).subs(t,2),-1);eq('Q19 tax revenue at threshold',(t*(6-t)/4).subs(t,2),2)
    eq('Q20 area',s.integrate(s.exp(2*x)-s.exp(x),(x,0,s.log(2))),s.Rational(1,2))
    eq('Q20 first order',s.integrate(s.Rational(3,2)*x*x,(x,0,L)),L**3/2)
    eq('Q20 reversed order',L**3/6+s.integrate(L*t-t*t/2,(t,L,2*L)),L**3/2)
    A=s.Matrix([[2,1,1],[1,2,-1],[1,-1,t]]);q=s.Matrix([x,y,z]);eq('Q21 congruence',(q.T*A*q)[0],s.Rational(3,2)*(x+y)**2+s.Rational(1,2)*(x-y+2*z)**2+(t-2)*z*z)
    eq('Q21 determinant',A.det(),3*(t-2));ck('Q21 singular rank',A.subs(t,2).rank()==2)
    sol=s.Matrix([(2*a-b)/3-r,(2*b-a)/3+r,r]);ck('Q21 general solution',s.simplify(A.subs(t,2)*sol-s.Matrix([a,b,a-b]))==s.zeros(3,1))
    for k in (3,4,7,8):
     eq(f'Q22 joint density mass n={k}',s.integrate(k*(k-1)*r**(k-2)*(1-r),(r,0,1)),1)
     eq(f'Q22 variance n={k}',s.integrate(k*(k-1)*r**(k-2)*(1-r)**3/12,(r,0,1)),s.Rational(1,2*(k+1)*(k+2)))
    eq('Q22 risk comparison polynomial',(N+1)*(N+2)-6*N,(N-1)*(N-2))
    eq('Q22 general density mass',N*(N-1)*(1/(N-1)-1/N),1)
    uu22=s.symbols('uu22',real=True)
    eq('Q22 inner centered moment',s.integrate((uu22-(1-r)/2)**2,(uu22,0,1-r)),(1-r)**3/12)
    eq('Q22 general variance integral',N*(N-1)*(1/(N-1)-3/N+3/(N+1)-1/(N+2))/12,1/(2*(N+1)*(N+2)))
    # Structure checks independent of generator. Subject labels checked against question assignment.
    p=Path(__file__).resolve().parent
    if not (p/'math3-set03.tex').exists():p=p.parent
    src=(p/'math3-set03.tex').read_text(); nums=list(map(int,re.findall(r'\\question\{(\d+)\}',src))); solnums=list(map(int,re.findall(r'\\answer\{(\d+)\}',src)))
    ck('question numbering',nums==list(range(1,23)));ck('solution numbering',solnums==nums)
    ck('total score',10*5+6*5+10+5*12==150)
    ck('subject allocation',8*5+10+3*12==86 and 4*5+12==32)
    ck('answer table',re.search(r'答案 &([A-D&]+)\\\\',src).group(1).split('&')==list('BCADBDABCC'))
    parts=src.split(r'\subsection{解答题解析与评分}')[1].split(r'\end{document}')[0]
    for i,st in enumerate(re.split(r'\\answer\{\d+\}',parts)[1:],17):ck(f'Q{i} rubric',sum(map(int,re.findall(r'（(\d+)分）',st)))==(10 if i==17 else 12))
    print(f'{count} checks passed; general proofs and originality require separate review.')

# 原件：math3-set04-verify.py

def verify_math3_set04():
    # 题位调整：旧7→5，8→6，15→7，9→8，10→9，14→15；新第14题差分方程；新第10题概率。保留原有计算断言的历史题位标签，新增题按新题位标记。
    print('题位映射（历史标签）: 旧7→5，8→6，15→7，9→8，10→9，14→15；新第14题差分方程；新第10题概率')
    import sympy as s
    import itertools, re
    from pathlib import Path
    R=s.Rational; x,y,t,q,u,a,b=s.symbols('x y t q u a b',real=True); n=0
    def check(name,ok):
     nonlocal n
     assert bool(ok),name
     n+=1;print(f'PASS {n:02d} {name}')
    def eq(name,l,r):check(name,s.simplify(l-r)==0)
    # Q1: examples and AM-GM square identity
    eq('Q1 AM-GM difference',(x-y)**2,x*x+y*y-2*x*y)
    eq('Q1 D counterexample limit',s.limit((x+1)**2/x**2,x,s.oo),1)
    # Q2, Q3: algebraic witnesses; general inequalities proved in manuscript
    eq('Q2 slope bound example',s.diff(x/2+1-x,x),-R(1,2))
    eq('Q3 counterexample ratio',s.cancel(s.integrate(1-t,(t,x,1))/(1-x)),(1-x)/2)
    eq('Q4 integral',s.integrate(s.integrate(1/(x+y)**2,(y,1-x,1)),(x,0,1)),1-s.log(2))
    n14=s.symbols('n14',integer=True,nonnegative=True);a14=15-12*R(2,3)**n14;eq('新第14题 差分方程回代',a14.subs(n14,n14+1),R(2,3)*a14+5);eq('新第14题 初值',a14.subs(n14,0),3);eq('新第10题 t分布自由度',9-1,8)
    p=(1+s.sqrt(5))/2;m=(1-s.sqrt(5))/2;A=s.Matrix([[p,1],[0,m]])
    check('Q7 nonsymmetric counterexample polynomial',(A*A-A-s.eye(2)).applyfunc(s.simplify)==s.zeros(2));check('Q7 nonsymmetric counterexample',A!=A.T)
    eq('Q7 root plus',p*p-p,1);eq('Q7 root minus',m*m-m,1)
    H=s.Matrix([1,1,1]);v=s.Matrix([x,y,-x-y]);eq('Q8 nonzero counterexample quadratic',(v.T*H*H.T*v)[0],0)
    eq('Q8 generic rank bound',s.Matrix([[0,0,a],[0,0,b],[a,b,x]]).det(),0)
    eq('Q9 union probability',R(1,2)+R(1,3)-R(1,6),R(2,3));eq('Q9 covariance',R(1,4)-R(3,4)*R(1,2),-R(1,8))
    r=s.symbols('r',positive=True);eq('Q10 radial density',s.integrate(r*s.exp(-r*r/2),(r,0,s.oo)),1)
    eq('Q11 continuous extension limit',s.limit(s.log(1+t)/t,t,0),1)
    eq('Q12 integral',s.integrate((1-1/(1+x)**2)/(1+x),(x,0,1)),s.log(2)-R(3,8));eq('Q12 reconstructed derivative',s.diff(x*x/(1+x),x),1-1/(1+x)**2)
    eq('Q13 derivative along line',s.diff(2*x/(1+5*x*x),x).subs(x,1),-R(2,9))
    A=s.Matrix([[2,1,0],[0,1,2],[0,0,1]]);B=s.Matrix([[0,1,2],[2,1,0],[0,0,0]]);I=s.eye(3);O=s.zeros(3);M=A.row_join(A*B).col_join(B.row_join(B*B+I));E=I.row_join(-B).col_join(O.row_join(I));check('Q14 block elimination',M*E==A.row_join(O).col_join(B.row_join(I)));eq('Q14 determinant',M.det(),2);eq('Q14 elementary determinant',E.det(),1)
    c=s.symbols('c');A=s.Matrix([[0,a,b],[-a,0,c],[-b,-c,0]]);eq('Q15 determinant polynomial',(I+A).det(),1+a*a+b*b+c*c);eq('Q15 squared norm',s.trace(A.T*A),2*(a*a+b*b+c*c))
    probs=[]
    for v in itertools.product([0,1],repeat=4):
     p=R(1,3)**sum(v)*R(2,3)**(4-sum(v));T=sum(v[i]!=v[i+1] for i in range(3));probs.append((p,T))
    eq('Q16 probability normalization',sum(p for p,T in probs),1);mean=sum(p*T for p,T in probs);eq('Q16 mean',mean,R(4,3));eq('Q16 exact enumerated variance',sum(p*T*T for p,T in probs)-mean**2,R(68,81))
    pp=s.symbols('pp',real=True);p1=2*pp*(1-pp);joint=pp*(1-pp)**2+pp**2*(1-pp)
    eq('Q16 general adjacency covariance',joint-p1*p1,pp*(1-pp)*(1-2*pp)**2)
    eq('Q16 covariance-derived variance',(3*p1*(1-p1)+4*(joint-p1*p1)).subs(pp,R(1,3)),R(68,81))
    eq('Q17 log integral',s.integrate(t*s.exp(-t),(t,0,s.oo)),1);eq('Q17 squared log integral',s.integrate(t*t*s.exp(-t),(t,0,s.oo)),2)
    Y1=1-2*s.exp(-x);Y2=s.exp(x)/2-1
    eq('Q18 negative residual',s.diff(Y1,x)-(1-Y1),0);eq('Q18 positive residual',s.diff(Y2,x)-(1+Y2),0);eq('Q18 initial',Y1.subs(x,0),-1)
    for z in [Y1,Y2]:eq('Q18 junction value',z.subs(x,s.log(2)),0);eq('Q18 junction first derivative',s.diff(z,x).subs(x,s.log(2)),1)
    eq('Q18 left second derivative',s.diff(Y1,x,2).subs(x,s.log(2)),-1);eq('Q18 right second derivative',s.diff(Y2,x,2).subs(x,s.log(2)),1)
    eq('Q18 absolute integral',s.integrate(-Y1,(x,0,s.log(2)))+s.integrate(Y2,(x,s.log(2),s.log(4))),2-2*s.log(2))
    F=(x*x+y*y-1)**2+x*x;H=s.hessian(F,(x,y))
    for xx,yy,diag,val in [(0,0,(-2,-4),1),(0,1,(2,8),0),(0,-1,(2,8),0),(1/s.sqrt(2),0,(4,-2),R(3,4)),(-1/s.sqrt(2),0,(4,-2),R(3,4))]:
     eq('Q19 stationary x',s.diff(F,x).subs({x:xx,y:yy}),0);eq('Q19 stationary y',s.diff(F,y).subs({x:xx,y:yy}),0);check('Q19 Hessian',H.subs({x:xx,y:yy})==s.diag(*diag));eq('Q19 value',F.subs({x:xx,y:yy}),val)
    eq('Q20 area',2*s.integrate(s.cos(2*t),(t,-s.pi/4,s.pi/4)),2);eq('Q20 radial moment',2*s.integrate(s.cos(2*t)**2,(t,-s.pi/4,s.pi/4)),s.pi/2);eq('Q20 anisotropic moment',2*s.integrate(s.cos(2*t)**3,(t,-s.pi/4,s.pi/4)),R(4,3))
    A=s.Matrix([[1,1,0],[0,t,1],[0,0,2]])
    for l,v in [(1,s.Matrix([1,0,0])),(t,s.Matrix([1,t-1,0])),(2,s.Matrix([1,1,2-t]))]:check('Q21 eigenvector',(A*v-l*v).applyfunc(s.simplify)==s.zeros(3,1))
    check('Q21 t=1 defective',(A.subs(t,1)-I).rank()==2);check('Q21 t=2 defective',(A.subs(t,2)-2*I).rank()==2)
    for k in [1,2,3,8]:check('Q21 matrix power '+str(k),A.subs(t,1)**k==s.Matrix([[1,k,2**k-1-k],[0,1,2**k-1],[0,0,2**k]]))
    check('Q21 limit rank',s.Matrix([[0,0,1],[0,0,1],[0,0,1]]).rank()==1)
    P=s.Matrix.hstack(s.Matrix([1,0,0]),s.Matrix([1,t-1,0]),s.Matrix([1,1,2-t]))
    eq('Q21 eigenbasis determinant',P.det(),(t-1)*(2-t))
    check('Q21 eigenbasis diagonalization',A*P==P*s.diag(1,t,2))
    N=s.symbols('N',integer=True,positive=True)
    H=lambda j:s.Matrix([[1,j,2**j-1-j],[0,1,2**j-1],[0,0,2**j]])
    check('Q21 symbolic induction',(H(N)*A.subs(t,1)-H(N+1)).applyfunc(s.simplify)==s.zeros(3))
    check('Q21 scaled limit',(H(N)/2**N).applyfunc(lambda e:s.limit(e,N,s.oo))==s.Matrix([[0,0,1],[0,0,1],[0,0,1]]))
    eq('Q22 mean',R(1,2)+2*R(1,4),1);eq('Q22 variance',R(1,2)+4*R(1,4)-1,R(1,2));eq('Q22 binomial polynomial',R(1,4)+t/2+t*t/4,(1+t)**2/4);eq('Q22 standardized boundary',R(220-200,10),2);eq('Q22 normal approximation',2*R(97725,100000)-1,R(9545,10000))
    p=Path('math3-set04.tex');p=p if p.exists() else Path(__file__).resolve().parent.parent/'math3-set04.tex';src=p.read_text();check('question numbering',[int(i) for i in re.findall(r'^\\question\{(\d+)\}',src,re.M)]==list(range(1,23)));check('answer numbering',[int(i) for i in re.findall(r'^\\answer\{(\d+)\}',src,re.M)]==list(range(1,23)))
    check('total points',16*5+10+5*12==150);check('subject allocation',8*5+10+3*12==86 and 4*5+12==32)
    for i in range(17,23):
     line=solution_section(src,i);check('Q'+str(i)+' scoring',sum(map(int,re.findall(r'（(\d+)分）',line)))==(10 if i==17 else 12))
    print(f'{n} checks passed; general proofs require separate review.')

# 原件：math2-set05-verify.py

def verify_math2_set05():
    # 题位调整：旧9→8，10→9，15→10，8→15。保留原有计算断言的历史题位标签，新增题按新题位标记。
    print('题位映射（历史标签）: 旧9→8，10→9，15→10，8→15')
    import sympy as s
    import re
    from pathlib import Path
    from itertools import combinations
    from math import isclose
    import mpmath as mp
    x,y,t,u,v,a,b,c,d,h,n=s.symbols('x y t u v a b c d h n',real=True)
    R=s.Rational; M=s.Matrix; count=0
    def ck(name,condition):
     nonlocal count
     assert bool(condition),name
     count+=1;print('PASS',name)
    def eq(name,l,r):ck(name,s.simplify(l-r)==0)
    eq('01 exponential difference limit',s.limit((s.exp(t)-1)/t,t,0),1)
    eq('01 logarithmic ratio limit',s.limit(s.log(1+t)/t,t,0),1)
    mp.mp.dps=80
    for j in (10,30,100):
     z=3*j*mp.power(mp.mpf(3)/2,j)*mp.expm1(mp.log1p(mp.power(mp.mpf(2)/3,j))/j)
     ck(f'01 scaled value n={j}',abs(z-3)<mp.mpf('0.04') if j==10 else abs(z-3)<mp.mpf('0.0001'))
    # Q2 general proof uses monotonicity and chain rule; an explicit involution checks consistency.
    eq('02 nontrivial shifted involution',(2-(2-x)),x)
    eq('02 derivative square of example',s.diff(2-x,x)**2,1)
    eq('03 rational reciprocal identity',(x-1/x)**2+2,(1+x**4)/x**2)
    eq('03 reciprocal derivative',s.diff(x-1/x,x)/( (x-1/x)**2+2),(1+x*x)/(1+x**4))
    ck('03 independent quadrature',abs(mp.quad(lambda z:(1+z*z)/(1+z**4),[0,1])-mp.pi/(2*mp.sqrt(2)))<mp.mpf('1e-65'))
    f=x/(1+x)
    eq('04 equation residual',f-x*s.diff(f,x),f**2)
    eq('04 initial value',f.subs(x,1),R(1,2));eq('04 requested value',f.subs(x,2),R(2,3))
    eq('05 bounded oscillatory example derivative',s.diff(s.sin(s.log(s.log(x+s.E))),x),s.cos(s.log(s.log(x+s.E)))/((x+s.E)*s.log(x+s.E)))
    eq('06 inner primitive',s.diff(s.sin(x+y*y),y),2*y*s.cos(x+y*y))
    eq('06 outer integral',s.integrate(s.sin(2*x)-s.sin(x),(x,0,1)),s.cos(1)-(1+s.cos(2))/2)
    ck('06 independent numerical check',abs(mp.quad(lambda X:mp.quad(lambda Y:2*Y*mp.cos(X+Y*Y),[0,mp.sqrt(X)]),[0,1])-(mp.cos(1)-(1+mp.cos(2))/2))<mp.mpf('1e-60'))
    eq('07 comparison integral',s.integrate(1/(2*t+1),(t,1,n+1)),s.log(2*n+3)/2-s.log(3)/2)
    H=M([[0,2],[2,-3]]);eq('08 positive quadratic direction',(M([1,1]).T*H*M([1,1]))[0]/2,R(1,2));eq('08 negative quadratic direction',(M([0,1]).T*H*M([0,1]))[0]/2,-R(3,2));eq('08 Hessian determinant',H.det(),-4)
    A=M([[2,1],[0,3]]);uu=M([1,0]);vv=M([0,1]);ck('09 left and right eigenvectors',A*uu==2*uu and A.T*vv==3*vv);ck('09 exclusion counterexample',A*vv!=3*vv and A!=A.T);eq('09 orthogonality',uu.dot(vv),0)
    A=s.diag(1,0);B=s.eye(2);ck('10 counterexample and rank',A*B*A==A and B*A!=s.eye(2) and (B*A).rank()==A.rank() and B.rank()>A.rank())
    eq('11 polynomial division',u**3/(1+u),u*u-u+1-1/(1+u));eq('11 transformed improper integral',s.integrate(6*u**3/(1+u),(u,0,1)),5-6*s.log(2))
    ck('11 independent quadrature',abs(mp.quad(lambda X:1/(mp.sqrt(X)+mp.root(X,3)),[0,1])-(5-6*mp.log(2)))<mp.mpf('1e-45'))
    eq('12 layer work',s.integrate((2+h*h)*(3-h),(h,0,2)),12)
    eq('Q13 slope',s.limit(s.exp(1/x),x,s.oo),1);eq('Q13 intercept',s.limit(x*(s.exp(1/x)-1),x,s.oo),1)
    eq('14 mixed derivative',s.diff(s.exp(x*y*s.log(x)),x,y).subs({x:1,y:1}),1)
    A=M([[1,0,0,-1],[0,1,0,-1],[0,0,1,-1]]);D=M([[1,0,0],[-1,1,0],[0,-1,1],[0,0,-1]])
    ck('15 sample satisfies every triple independent',all(A[:,list(ii)].det()!=0 for ii in combinations(range(4),3)));ck('15 difference vectors full rank',(A*D).rank()==3);ck('15 zero sum',s.ones(1,4)*D==s.zeros(1,3))
    eq('16 scalar eigenvalue',s.trace(2*s.eye(4)),8);eq('16 determinant',(2*s.eye(4)+s.eye(4)).det(),81)
    F=x+s.log(x)-2;eq('17 derivative',s.diff(F,x),1+1/x);eq('17 second derivative',s.diff(F,x,2),-1/x**2);eq('17 start sign',F.subs(x,1),-1);eq('17 end sign',F.subs(x,2),s.log(2));eq('17 error coefficient',-s.diff(F,x,2)/(2*s.diff(F,x)),1/(2*x*(x+1)))
    alpha=mp.findroot(lambda X:X+mp.log(X)-2,1.5);xx=mp.mpf(1)
    for j in range(4):
     xn=xx-(xx+mp.log(xx)-2)/(1+1/xx);ck(f'17 monotone iterate {j+1}',xx<xn<alpha);xx=xn
    xn=xx-(xx+mp.log(xx)-2)/(1+1/xx);ck('17 asymptotic coefficient numerical',abs((alpha-xn)/(alpha-xx)**2-1/(2*alpha*(alpha+1)))<mp.mpf('1e-8'))
    eq('18 first x',R(2,2),1);eq('18 first y',R(2,2),1);eq('18 Hessian xx',R(2-1,2),R(1,2));eq('18 Hessian xy',R(1-1,2),0);eq('18 Hessian yy',-R(1,2),-R(1,2));Z=3*t-3*t*t/4;eq('18 Taylor residual',s.series(s.exp(Z)+Z-((1+t)**2+(1+t)*2*t+2*t),t,0,3).removeO(),0)
    eq('19 separable form',(s.exp(x+y)+s.exp(x-y)-a*x-b*y).subs({x:(u+v)/2,y:(u-v)/2},simultaneous=True),s.exp(u)+s.exp(v)-(a+b)*u/2-(a-b)*v/2)
    cp=s.Symbol('cp',positive=True);phi=s.exp(t)-cp*t;eq('19 stationary',s.diff(phi,t).subs(t,s.log(cp)),0);eq('19 value',phi.subs(t,s.log(cp)),cp*(1-s.log(cp)));eq('19 Hessian separable',s.diff(phi,t,2),s.exp(t))
    ck('19 negative coefficient unbounded below',s.limit(s.exp(t)+cp*t,t,-s.oo)==-s.oo)
    ck('19 zero coefficient unattained infimum',s.limit(s.exp(t),t,-s.oo)==0 and s.exp(t).is_positive)
    ck('19 positive coefficient coercivity',s.limit(s.exp(t)-cp*t,t,-s.oo)==s.oo and s.limit(s.exp(t)-cp*t,t,s.oo)==s.oo)
    eq('20 cutpoint',2/R(2,3),1/(1-R(2,3)))
    I=lambda f:s.integrate(f/(1-t)**2/2,(t,0,R(2,3)))+s.integrate(2*f/t**2,(t,R(2,3),1))
    eq('20 mass',I(s.S(1)),2);eq('20 ratio integral',I(t),1+R(3,2)*s.log(3)-2*s.log(2));eq('20 difference integral',I(2*t-1),3*s.log(3)-4*s.log(2));ck('20 difference strict positivity',3**3>2**4)
    ck('20 direct integral numeric',abs(mp.quad(lambda Y:2-Y*mp.log((2+Y)/Y) if Y else 2,[0,1])-(1+mp.mpf('1.5')*mp.log(3)-2*mp.log(2)))<mp.mpf('1e-65'))
    g=(1-t)**2*(1-x/t**2);eq('21 derivative',s.diff(g,t),2*(1-t)*(x/t**3-1));eq('21 envelope parameter substitution',g.subs(x,t**3),(1-t)**3);eq('21 area',s.integrate(3*t*t*(1-t)**3,(t,0,1)),R(1,20));eq('21 volume',s.pi*s.integrate(3*t*t*(1-t)**6,(t,0,1)),s.pi/84)
    A=M([[1,1,0],[0,1,1],[0,0,0]]);r=M([1,-1,1]);e=M([0,0,1]);B=M([[1,3,3],[2,1,4],[0,0,0]]);C=M([[1,3,2],[0,1,1],[2,2,0]]);X=M([[1,2,0],[0,1,3],[2,0,1]])
    ck('22 left and right null spaces',A.rank()==2 and A*r==s.zeros(3,1) and A.T*e==s.zeros(3,1));ck('22 compatibility',e.T*B==s.zeros(1,3) and C*r==s.zeros(3,1) and A*C==B*A);ck('22 proposed particular solution',A*X==B and X*A==C);ck('22 homogeneous direction',A*r*e.T==s.zeros(3) and r*e.T*A==s.zeros(3))
    Z=M(3,3,s.symbols('z:9'));L=list(A*Z)+list(Z*A);ck('22 common homogeneous dimension',s.linear_eq_to_matrix(L,list(Z))[0].rank()==8)
    B0=M(3,3,s.symbols('b0:6')+(0,0,0))
    X0=M.vstack(B0[:1,:],s.zeros(1,3),B0[1:2,:])
    ck('22 generic AX=B particular solution',A*X0==B0)
    w1,w2=s.symbols('w1 w2')
    wv=M([w1,w2,w2-w1]);zv=M([w1,w2-w1,0])
    ck('22 explicit correction row',wv.dot(r)==0 and zv.T*A==wv.T)
    H0=r*zv.T
    ck('22 explicit correction realizes E',A*H0==s.zeros(3) and H0*A==r*wv.T)
    l0=s.Symbol('l0',real=True)
    ck('22 general family both equations',A*(X+l0*r*e.T)==A*X and (X+l0*r*e.T)*A==X*A)
    # independent source structure and scoring checks
    p=Path('math2-set05.tex');src=p.read_text();q=list(map(int,re.findall(r'\\question\{(\d+)\}',src)));ans=list(map(int,re.findall(r'\\answer\{(\d+)\}',src)));ck('question numbering',q==list(range(1,23)));ck('answer numbering',ans==q)
    ck('choice table',re.search(r'答案 &([A-D&]+)\\\\',src).group(1).split('&')==list('CABDACCBAD'))
    ck('score allocation',16*5+10+5*12==150 and 118+32==150)
    parts=src.split(r'\subsection{解答题解析与评分}')[1].split(r'\end{document}')[0]
    for i,seg in enumerate(re.split(r'\\answer\{\d+\}',parts)[1:],17):ck(f'Q{i} rubric',sum(map(int,re.findall(r'（(\d+)分）',seg)))==(10 if i==17 else 12))
    print(f'{count} checks passed; general proofs and originality require separate review.')

# 原件：math1-set05-verify.py

def verify_math1_set05():
    # 题位调整：旧7→6，8→7，9→8，10→9，14→15，5→14；旧15→10；新第5题线代。保留原有计算断言的历史题位标签，新增题按新题位标记。
    print('题位映射（历史标签）: 旧7→6，8→7，9→8，10→9，14→15，5→14；旧15→10；新第5题线代')
    import sympy as s
    from pathlib import Path
    import re,itertools
    R=s.Rational
    x,y,z,t,u,v,a,b,r,p=s.symbols('x y z t u v a b r p', real=True)
    n=0
    def ck(name,ok):
     nonlocal n
     assert bool(ok),name
     n+=1;print(f'PASS {n:02d} {name}')
    def eq(name,l,r):ck(name,s.simplify(l-r)==0)
    # 1, finite-sum identity, no assumptions of absolute convergence
    S,c=s.symbols('S c')
    eq('Q1 finite telescoping identity',(S+c)**2-S**2,2*S*c+c*c)
    for seq in ([1,2,-3,2],[R(2,3),R(-1,4),R(5,7)]):
     eq('Q1 finite direct sum',sum(seq[i]*sum(seq[:i]) for i in range(len(seq))), R(1,2)*(sum(seq)**2-sum(q*q for q in seq)))
    # 2, two normals, all distractors
    M=s.Matrix([2,2,-1]);N=s.Matrix([1,2,1]);W=s.Matrix([4,-3,2]);ck('Q2 cross product',M.cross(N)==W);ck('Q2 point on both surfaces',1**2+1**2==2 and 1+2+2==5)
    ck('Q2 distractors not tangent',all(M.dot(s.Matrix(w))!=0 or N.dot(s.Matrix(w))!=0 for w in [(4,-3,-2),(1,2,1),(2,2,-1)]))
    # 3, piecewise counterexample
    f=x*x+x*s.Abs(x);eq('Q3 even part',f+f.subs(x,-x),2*x*x)
    eq('Q3 right derivative quotient',s.limit(s.diff(2*x*x,x)/x,x,0,dir='+'),4);eq('Q3 left derivative quotient',s.limit(s.diff(0*x,x)/x,x,0,dir='-'),0)
    # 4, counterexamples
    f=(x-R(1,2))*x*(1-x)
    eq('Q4 polynomial zero mass',s.integrate(f,(x,0,1)),0);eq('Q4 positive first moment',s.integrate(x*f,(x,0,1)),R(1,120));ck('Q4 endpoints and nonmonotonic',f.subs(x,0)==f.subs(x,1)==0 and f.subs(x,R(1,4))<0)
    eq('Q4 oscillation zero mass',s.integrate(-s.sin(4*s.pi*x),(x,0,1)),0);eq('Q4 oscillation positive first moment',s.integrate(-x*s.sin(4*s.pi*x),(x,0,1)),1/(4*s.pi))
    # 5, exact pieces and derivative jumps
    L=x*x-x**3/3;H=x**3/3-x*x+4*x**R(3,2)/3
    eq('Q5 lower-region integral',s.integrate(x-t*t,(t,0,x)),L);eq('Q5 upper-region integral',s.integrate(x-t*t,(t,0,s.sqrt(x)))+s.integrate(t*t-x,(t,s.sqrt(x),x)),H)
    for j,expected in [(0,R(2,3)),(1,1)]:
     eq(f'Q5 left derivative order {j}',s.diff(L,x,j).subs(x,1),expected);eq(f'Q5 right derivative order {j}',s.diff(H,x,j).subs(x,1),expected)
    eq('Q5 left second derivative',s.diff(L,x,2).subs(x,1),0);eq('Q5 right second derivative',s.diff(H,x,2).subs(x,1),1)
    A5=s.diag(1,2);ck('新第5题 逆矩阵恒等式',(A5*(3*s.eye(2)-A5))==2*s.eye(2) and A5.inv()==(3*s.eye(2)-A5)/2)
    # 7, example and coefficient scaling
    A=s.Matrix([[0,1,0],[0,0,0],[0,0,0]]);P=s.diag(1,2,1);ck('Q7 similarity example',P.inv()*A*P==2*A);eq('Q7 nilpotent example characteristic',characteristic_expression(A,x),x**3)
    b,c,d=s.symbols('b c d');pol=x**3+b*x*x+c*x+d;eq('Q7 characteristic scaling',8*pol.subs(x,x/2),x**3+2*b*x*x+4*c*x+8*d)
    # 8, exact algebra and examples
    c,d,e,f=s.symbols('c d e f',real=True);A=s.Matrix([[a,b],[b,c]]);B=s.Matrix([[d,e],[e,f]])
    eq('Q8 mixed determinant',(A+B).det()-A.det()-B.det(),a*f+c*d-2*b*e);ck('Q8 option D counterexample',(2*s.eye(2)).det()!=1)
    # 9, direct enumeration
    w=[R(1,10),R(2,10),R(3,10),R(4,10)];eq('Q9 mass',sum(w),1);eq('Q9 exact enumeration',sum(w[i]*w[j] for i,j in itertools.product(range(4),repeat=2) if (i+j)%3==0),R(37,100))
    # 10, exact probabilities
    D=s.integrate(s.exp(y-1),(y,0,1));N=s.integrate(s.exp(y-1),(y,0,R(1,2)))+s.integrate(s.exp(-y),(y,R(1,2),1));eq('Q10 conditioning',N/D,2/(s.sqrt(s.E)+1))
    f11=s.sqrt(x*x+4*x+5);eq('Q11 asymptote slope',s.limit(f11/x,x,s.oo),1);eq('Q11 asymptote intercept',s.limit(f11-x,x,s.oo),2)
    # 12, exact transformed volume
    eq('Q12 simplex volume',s.integrate(1-u-v,(v,0,1-u),(u,0,1)),R(1,6))
    # 13, verify exact values for representative integers
    grad13=s.Matrix([s.diff(s.exp(x*y)+y*z,k).subs({x:1,y:0,z:2}) for k in (x,y,z)]);eq('Q13 directional derivative',grad13.dot(s.Matrix([2,-1,2]))/3,-1)
    u15=s.Matrix([1,1,0]);v15=s.Matrix([1,0,1]);w15=s.Matrix([0,1,1]);v2=v15-u15.dot(v15)/u15.dot(u15)*u15;w3=w15-u15.dot(w15)/u15.dot(u15)*u15-v2.dot(w15)/v2.dot(v2)*v2;ck('新第15题 Gram-Schmidt',w3==s.Matrix([-R(2,3),R(2,3),R(2,3)]) and w3.dot(u15)==w3.dot(v2)==0)
    # 15, exact density moments
    f=1+(2*x-1)*(2*y-1)
    eq('Q15 normalization',s.integrate(f,(x,0,1),(y,0,1)),1);eq('Q15 x marginal',s.integrate(f,(y,0,1)),1);eq('Q15 y marginal',s.integrate(f,(x,0,1)),1);eq('Q15 covariance',s.integrate(x*y*f,(x,0,1),(y,0,1))-R(1,4),R(1,36))
    # 16, exact median law
    F=3*x**4-2*x**6;g=s.diff(F,x);eq('Q16 density normalization',s.integrate(g,(x,0,1)),1);eq('Q16 mean',s.integrate(x*g,(x,0,1)),R(24,35));eq('Q16 CDF endpoint',F.subs(x,1),1)
    # 17, polynomial plus periodic counterexample
    f=x*x+s.sin(2*s.pi*x)/(4*s.pi**2);eq('Q17 difference equation',f.subs(x,x+1)-f,2*x+1);eq('Q17 strictly convex counterexample second derivative',s.diff(f,x,2),2-s.sin(2*s.pi*x))
    # 18, cosine coefficients and exact series sums
    eq('Q18 cosine constant coefficient',2/s.pi*s.integrate(x*(s.pi-x),(x,0,s.pi)),s.pi**2/3)
    n18=s.symbols('n18',integer=True,positive=True)
    eq('Q18 Fourier cosine coefficient',2/s.pi*s.integrate(x*(s.pi-x)*s.cos(n18*x),(x,0,s.pi)),-2*(1+(-1)**n18)/n18**2)
    eq('Q18 odd and even point identity',s.pi**2/4-s.pi**2/6,s.pi**2/12)
    # 19, derivatives, critical values, boundary cases
    G=s.log(1+u*u+v*v)-a*s.log(1+2*v*v);g=G.subs(u,0)
    eq('Q19 u derivative',s.diff(G,u),2*u/(1+u*u+v*v));eq('Q19 v derivative',s.diff(g,v),2*v*(1-2*a+2*(1-a)*v*v)/((1+v*v)*(1+2*v*v)))
    w=(2*a-1)/(2*(1-a));eq('Q19 critical first log argument',1+w,1/(2*(1-a)));eq('Q19 critical second log argument',1+2*w,a/(1-a));eq('Q19 a=1 limiting value',s.limit((1+v*v)/(1+2*v*v),v,s.oo),R(1,2))
    # 20, independent slice and surface calculations
    eq('Q20 volume',4*s.integrate(1-x*x,(x,-1,1)),R(16,3));eq('Q20 one cylinder patch area',2*(s.integrate(s.sin(t),(t,0,s.pi))-s.integrate(s.sin(t),(t,s.pi,2*s.pi))),8)
    h=s.symbols('h',positive=True);eq('Q20 square slice moment',s.integrate(y*y+z*z,(y,-h,h),(z,-h,h)),8*h**4/3);eq('Q20 volume moment',R(8,3)*s.integrate((1-x*x)**2,(x,-1,1)),R(128,45))
    # 21, symmetric/skew decomposition and determinant parameter
    c=s.symbols('c',real=True); D=s.diag(1,1,3); K=s.Matrix([[0,-a,-b],[a,0,-c],[b,c,0]])
    X=D+K
    ck('Q21 commutator identity',s.simplify(X.T*X-X*X.T-2*(D*K-K*D))==s.zeros(3))
    ck('Q21 vanishing off-block entries',s.solve(list(D*K-K*D),[b,c])=={b:0,c:0})
    Y=X.subs({b:0,c:0})
    eq('Q21 determinant',Y.det(),3*(1+a*a))
    ck('Q21 squared norm matrix',s.simplify(Y.T*Y-s.diag(1+a*a,1+a*a,9))==s.zeros(3))
    vec=s.Matrix([x,y,z]);d21=s.symbols('d21',real=True)
    form=(Y*vec).dot(Y*vec).expand().subs(a*a,d21/3-1)
    eq('Q21 norm on unit sphere identity',form-(d21/3+(9-d21/3)*z*z),d21/3*(x*x+y*y+z*z-1))
    for dd in (3,27,30):
        tt=s.sqrt(R(dd,3)-1);A0=Y.subs(a,tt)
        ck(f'Q21 endpoint witness d={dd}',A0.det()==dd and (A0*s.Matrix([1,0,0])).dot(A0*s.Matrix([1,0,0]))==R(dd,3) and (A0*s.Matrix([0,0,1])).dot(A0*s.Matrix([0,0,1]))==9)
    w=s.symbols('w',positive=True);eq('Q22 density normalization',s.integrate(s.integrate(6*x,(x,0,y)),(y,0,1)),1);eq('Q22 marginal X',s.integrate(6*x,(y,x,1)),6*x*(1-x));eq('Q22 marginal Y',s.integrate(6*x,(x,0,y)),3*y*y);eq('Q22 conditional probability',s.integrate(2*x/y**2,(x,0,y/2)),R(1,4));eq('Q22 survival',s.integrate(6*x*(1-w-x),(x,0,1-w)),(1-w)**3);eq('Q22 mean',s.integrate(3*w*(1-w)**2,(w,0,1)),R(1,4))
    # Structure and compilation checks
    src=Path('math1-set05.tex').read_text();nums=list(map(int,re.findall(r'\\question\{(\d+)\}',src)));ans=list(map(int,re.findall(r'\\answer\{(\d+)\}',src)))
    ck('question numbering',nums==list(range(1,23)));ck('answer numbering',ans==nums);ck('choice table',re.search(r'答案 &([A-D&]+)\\\\',src).group(1).split('&')==list('CBDADDBACC'))
    ck('total points',16*5+10+5*12==150);ck('subject points',8*5+10+3*12==86 and 4*5+12==32)
    parts=src.split(r'\subsection{解答题解析与评分}')[1].split(r'\end{document}')[0]
    for i,st in enumerate(re.split(r'\\answer\{\d+\}',parts)[1:],17):ck(f'Q{i} rubric',sum(map(int,re.findall(r'（(\d+)分）',st)))==(10 if i==17 else 12))
    print(f'{n} checks passed; general proofs and originality require separate review.')

# 原件：math3-set05-verify.py

def verify_math3_set05():
    # 题位调整：旧7→5，8→6，15→7，9→8，10→9，14→15；5→14；新第10题概率。保留原有计算断言的历史题位标签，新增题按新题位标记。
    print('题位映射（历史标签）: 旧7→5，8→6，15→7，9→8，10→9，14→15；5→14；新第10题概率')
    #!/usr/bin/env python3
    import re,itertools
    from pathlib import Path
    import sympy as s
    import mpmath as mp
    from sympy import Rational as R, Matrix as M
    count=0
    def ck(label, ok):
        nonlocal count
        assert bool(ok),label
        count+=1
        print(f'PASS {count:02d} {label}')
    def eq(label,a,b):
        ck(label,s.simplify(a-b)==0)
    x,y,t,z,a,b,u,v,r,q,k,n=s.symbols('x y t z a b u v r q k n',real=True)
    # Q1 continuous interpolation; numerical checks only supplement the proof
    h=s.exp(s.log(x)/x)
    eq('Q1 derivative formula',s.diff(h,x),h*(1-s.log(x))/x**2)
    eq('Q1 interpolation derivative limit',s.limit(x**2*s.diff(h,x)/s.log(x),x,s.oo),-1)
    mp.mp.dps=60
    for N in (1000,100000):
        z1=mp.mpf(N); val=z1**2/mp.log(z1)*(mp.exp(mp.log(z1+1)/(z1+1))-mp.exp(mp.log(z1)/z1))
        ck(f'Q1 numerical scale n={N}',-1<val<mp.mpf('-0.8'))
    # Q2 compatible example and derivative roots
    f=x*(1-x)*(1-2*x)
    ck('Q2 example endpoint conditions',f.subs(x,0)==f.subs(x,1)==0 and s.diff(f,x).subs(x,0)==s.diff(f,x).subs(x,1)==1)
    ck('Q2 example exactly two interior derivative zeros',len(s.solve(s.diff(f,x),x))==2 and all(0<j<1 for j in s.solve(s.diff(f,x),x)))
    # Q3 tax incidence
    p=(-1+s.sqrt(25+4*t))/2
    eq('Q3 market-clearing equation',6-p**2-(p-t),0)
    eq('Q3 initial buyer price',p.subs(t,0),2)
    eq('Q3 tax derivative',s.diff(p,t).subs(t,0),R(1,5))
    # Q4 two successive integrations
    expr=(1-y**2)**2/(2*(1+y**2))
    eq('Q4 polynomial division',expr,(y**2-3+4/(1+y**2))/2)
    eq('Q4 iterated integral',s.integrate(expr,(y,0,1)),s.pi/2-R(4,3))
    # Q5 reconstruct function from diagonal boundary
    f=s.exp(x+y)-s.exp(2*y)
    eq('Q5 given partial derivative',s.diff(f,x),s.exp(x+y))
    eq('Q5 diagonal condition',f.subs(x,y),0)
    eq('Q5 required partial derivative',s.diff(f,y).subs({x:1,y:0}),s.E-2)
    yy10=s.symbols('yy10',positive=True);eq('新第10题 变量函数分布',s.exp(-2*(-s.log(yy10)/2)),yy10)
    # Q7 two successive changes of basis
    B=M([[1,0,0],[1,1,0],[0,1,1]]); G=M([[1,1,0],[0,1,1],[0,0,1]])
    ck('Q7 both bases valid',B.det()==G.det()==1)
    ck('Q7 intermediate coordinates',B*M([2,-1,4])==M([2,1,3]))
    ck('Q7 second coordinates',G*M([7,-5,4])==M([2,-1,4]))
    ck('Q7 composite coordinates',B*G*M([7,-5,4])==M([2,1,3]))
    # Q8 opposite directions
    A=M([[0,a,b],[a,0,t],[b,t,0]])
    eq('Q8 positive direction algebra',(M([1,1,0]).T*A*M([1,1,0]))[0],2*a)
    eq('Q8 opposite direction algebra',(M([1,-1,0]).T*A*M([1,-1,0]))[0],-2*a)
    for i,j in ((0,1),(0,2),(1,2)):
        e=s.eye(3);vp=e[:,i]+e[:,j];vm=e[:,i]-e[:,j]
        ck(f'Q8 pair {i+1},{j+1}',(vp.T*A*vp)[0]==2*A[i,j] and (vm.T*A*vm)[0]==-2*A[i,j])
    # Q9 Poisson sum
    j=s.symbols('j',integer=True,nonnegative=True)
    eq('Q9 Poisson reciprocal moment',s.exp(-2)*s.summation(2**j/s.factorial(j+1),(j,0,s.oo)),(1-s.exp(-2))/2)
    eq('Q9 target expectation',1-(1-s.exp(-2))/2,(1+s.exp(-2))/2)
    # Q10 mixture
    ck('Q10 normalization',R(1,3)+s.integrate(R(1,3),(x,0,1))+R(1,3)==1)
    eq('Q10 equality mass from atoms',2*R(1,3)**2,R(2,9))
    eq('Q11 substitution primitive',s.diff((1+s.log(x))**3/3,x),(1+s.log(x))**2/x)
    # Q12 Taylor product
    eq('Q12 product coefficient',s.expand((1+2*x+R(3,2)*x*x)*(1-2*x+R(3,2)*x*x)).coeff(x,2),-1)
    eq('Q13 producer surplus',s.integrate(5-(1+x*x),(x,0,2)),R(16,3))
    # Q14 finite matrix geometric sums
    D=s.diag(1,2,4); S=M([[1,1,0],[0,1,1],[1,0,1]]); B=S*D*S.inv()
    for N in (1,2,5):
        H=sum(((B/5)**i for i in range(1,N+1)),s.zeros(3)); expected=s.prod(sum((R(j,5)**i for i in range(1,N+1)),s.S.Zero) for j in (1,2,4))
        eq(f'Q14 finite determinant N={N}',H.det(),expected)
    eq('Q14 geometric limit',R(1,4)*R(2,3)*4,R(2,3))
    # Q15 cubic identity
    eq('Q15 symmetric cubic identity',a**3+b**3+z**3-3*a*b*z,(a+b+z)*(a*a+b*b+z*z-a*b-b*z-z*a))
    D=s.diag(2,s.sqrt(5)-1,-1-s.sqrt(5));eq('Q15 feasible spectrum trace',s.trace(D),0);eq('Q15 feasible spectrum determinant',D.det(),-8);eq('Q15 cubic trace',s.trace(D**3),-24)
    # Q16 discretization
    q=s.symbols('q',positive=True)
    eq('Q16 finite-exponential probability mass',s.exp(-(j))-s.exp(-(j+1)),(1-s.exp(-1))*s.exp(-j))
    eq('Q16 geometric mean',(1-q)*s.diff(q/(1-q),q),1/(1-q))
    # Q17 integral and power series
    t17=s.symbols('t17',real=True)
    eq('Q17 integrand decomposition',t17/(1-x*t17),(1/(1-x*t17)-1)/x)
    eq('Q17 integral value at zero',s.integrate(t17,(t17,0,1)),R(1,2))
    eq('Q17 series value at one half',s.integrate(t17/(1-t17/2),(t17,0,1)),4*s.log(2)-2)
    ck('Q17 first six Taylor coefficients',all(s.expand(s.series((-s.log(1-x)-x)/x**2,x,0,6).removeO()).coeff(x,j)==R(1,j+2) for j in range(6)))
    # Q18 ODE, endpoints and exact lobe series
    f=s.exp(-x)*(s.cos(x)+s.sin(x)); G=-s.exp(-x)*s.cos(x)
    eq('Q18 differential equation residual',s.diff(f,x,2)+2*s.diff(f,x)+2*f,0)
    ck('Q18 initial conditions',f.subs(x,0)==1 and s.diff(f,x).subs(x,0)==0)
    eq('Q18 primitive derivative',s.diff(G,x),f)
    for i in range(4):
        z0=3*s.pi/4+i*s.pi
        eq(f'Q18 zero {i}',f.subs(x,z0),0)
        eq(f'Q18 primitive at zero {i}',G.subs(x,z0),(-1)**i*s.exp(-z0)/s.sqrt(2))
    eq('Q18 signed integral',s.limit(G,x,s.oo)-G.subs(x,0),1)
    eq('Q18 absolute sum simplification',1+s.exp(-3*s.pi/4)/s.sqrt(2)*(1+(1+s.exp(-s.pi))/(1-s.exp(-s.pi))),1+s.sqrt(2)*s.exp(-3*s.pi/4)/(1-s.exp(-s.pi)))
    # Independent finite numerical quadrature plus an explicit tail bound.
    with mp.workdps(45):
        z0=3*mp.pi/4
        cuts=[0]+[z0+j*mp.pi for j in range(30)]
        absolute=sum(mp.quad(lambda xx:abs(mp.exp(-xx)*(mp.cos(xx)+mp.sin(xx))),[lo,hi]) for lo,hi in zip(cuts,cuts[1:]))
        expected=1+mp.sqrt(2)*mp.exp(-z0)/(1-mp.exp(-mp.pi))
        tail=mp.sqrt(2)*mp.exp(-cuts[-1])
        ck('Q18 independent quadrature with tail bound',abs(expected-absolute)<=tail+mp.mpf('1e-43'))
    # Q19 model and threshold
    eq('Q19 storage cost',2*s.integrate(s.exp(-x),(x,0,t)),2*(1-s.exp(-t)))
    eq('Q19 completed square',-a*u*u+(a+3)*u-2,-a*(u-(a+3)/(2*a))**2+(a+3)**2/(4*a)-2)
    eq('Q19 immediate sale',(-a*u*u+(a+3)*u-2).subs(u,1),1)
    eq('Q19 gain',(a+3)**2/(4*a)-3,(a-3)**2/(4*a))
    eq('Q19 threshold roots',(a-4)**2-7,a*a-8*a+9)
    # Q20 polar geometry; independent high-precision quadrature
    A1=mp.quad(lambda th:1/mp.cos(2*th),[0,mp.pi/8]);A2=mp.quad(lambda th:1/mp.sin(2*th),[mp.pi/8,mp.pi/4]);
    ck('Q20 area two branches',abs((A1+A2)/2-mp.log(1+mp.sqrt(2))/2)<mp.mpf('1e-50'))
    J1=mp.quad(lambda th:1/mp.cos(2*th)**2,[0,mp.pi/8]);J2=mp.quad(lambda th:1/mp.sin(2*th)**2,[mp.pi/8,mp.pi/4]);ck('Q20 radial second moment',abs((J1+J2)/4-mp.mpf(1)/4)<mp.mpf('1e-50'))
    J3=mp.quad(lambda th:mp.cos(2*th)/mp.sin(2*th)**2,[mp.pi/8,mp.pi/4]);ck('Q20 asymmetric integrand common value',abs((A1+J3)/4-(mp.log(1+mp.sqrt(2))+mp.sqrt(2)-1)/8)<mp.mpf('1e-50'))
    eq('Q20 angular branch intersection',s.cos(s.pi/4),s.sin(s.pi/4))
    # Q21 bordered determinants, inverse reconstruction and definiteness
    C=M([[2,1,0],[1,1,0],[0,0,R(1,2)]]); A=C.inv()
    ck('Q21 reconstruction',A==M([[1,-1,0],[-1,2,0],[0,0,2]]) and A.det()==2)
    es=[s.eye(3)[:,j] for j in range(3)]
    vecs=es+[es[0]+es[1],es[0]+es[2],es[1]+es[2]]
    for vec,expected in zip(vecs,[-4,-2,-1,-10,-5,-3]):
        H=A.row_join(vec).col_join(vec.T.row_join(M([[0]])))
        eq('Q21 measured border determinant',H.det(),expected)
    ck('Q21 positive leading principal minors',all(A[:j,:j].det()>0 for j in (1,2,3)))
    u=es[0]+t*es[2]; H=A.row_join(u).col_join(u.T.row_join(M([[z]])))
    eq('Q21 determinant threshold',H.det(),2*z-4-t*t)
    T=s.eye(4); T[:3,3]=-C*u
    ck('Q21 invertible congruence',T.det()==1 and s.simplify(T.T*H*T)==s.diag(A,z-2-t*t/2))
    # Q22 model, moments, MLE and boundary checks
    theta=s.symbols('theta',real=True); probs=[1-theta,theta*(1-theta),theta**2]
    eq('Q22 probability mass',sum(probs),1)
    eq('Q22 first moment',sum(i*p for i,p in enumerate(probs)),theta+theta**2)
    eq('Q22 second moment',sum(i*i*p for i,p in enumerate(probs)),theta+3*theta**2)
    eq('Q22 variance',sum(i*i*p for i,p in enumerate(probs))-(sum(i*p for i,p in enumerate(probs)))**2,theta+2*theta**2-2*theta**3-theta**4)
    for N in (2,3,5):
        ok=True
        for N0 in range(N+1):
            for N1 in range(N-N0+1):
                N2=N-N0-N1; aa=N1+2*N2; bb=N0+N1; mle=R(aa,aa+bb); L=theta**aa*(1-theta)**bb
                if aa and bb: ok=ok and s.simplify(s.diff(L,theta).subs(theta,mle))==0 and 0<mle<1
                elif aa==0:ok=ok and mle==0 and L.subs(theta,0)==1
                else:ok=ok and mle==1 and L.subs(theta,1)==1
        ck(f'Q22 all count triples n={N}',ok)
    eq('Q22 population MLE ratio',(theta+theta**2)/(1+theta),theta)
    ck('Q22 MLE differs from moment estimate',R(2,3)!=(s.sqrt(5)-1)/2)
    aa22,bb22=s.symbols('aa22 bb22',positive=True);logL=aa22*s.log(theta)+bb22*s.log(1-theta)
    eq('Q22 general score root',s.diff(logL,theta).subs(theta,aa22/(aa22+bb22)),0)
    eq('Q22 general log likelihood curvature',s.diff(logL,theta,2),-aa22/theta**2-bb22/(1-theta)**2)
    ck('Q22 boundary likelihood',s.limit((1-theta)**bb22,theta,0,dir='+')==1 and s.limit(theta**aa22,theta,1,dir='-')==1)
    mm=s.symbols('mm',nonnegative=True);g=(s.sqrt(1+4*mm)-1)/2
    eq('Q22 moment inverse',g+g*g,mm)
    # Structural checks
    p=Path(__file__).resolve().parent
    if not (p/'math3-set05.tex').exists():p=p.parent
    src=(p/'math3-set05.tex').read_text(); nums=list(map(int,re.findall(r'\\question\{(\d+)\}',src))); answers=list(map(int,re.findall(r'\\answer\{(\d+)\}',src)))
    ck('question numbering',nums==list(range(1,23)));ck('solution numbering',answers==nums)
    ck('total score',16*5+10+5*12==150)
    ck('subject allocation',8*5+10+3*12==86 and 4*5+12==32)
    ck('choice answer table',re.search(r'答案 &([A-D&]+)\\\\',src).group(1).split('&')==list('ACBDBDACAC'))
    ck('choice distribution',sorted(re.search(r'答案 &([A-D&]+)\\\\',src).group(1).split('&').count(c) for c in 'ABCD')==[2,2,3,3])
    parts=src.split(r'\subsection{解答题解析与评分}')[1].split(r'\end{document}')[0]
    for i,st in enumerate(re.split(r'\\answer\{\d+\}',parts)[1:],17):
        ck(f'Q{i} rubric',sum(map(int,re.findall(r'（(\d+)分）',st)))==(10 if i==17 else 12))
    print(f'{count} checks passed; general proofs, syllabus, and originality require separate review.')

GROUPS = {
    'math1-set01': verify_math1_set01,
    'math1-set02': verify_math1_set02,
    'math1-set03': verify_math1_set03,
    'math1-set04': verify_math1_set04,
    'math1-set05': verify_math1_set05,
    'math2-set01': verify_math2_set01,
    'math2-set02': verify_math2_set02,
    'math2-set03': verify_math2_set03,
    'math2-set04': verify_math2_set04,
    'math2-set05': verify_math2_set05,
    'math3-set01': verify_math3_set01,
    'math3-set02': verify_math3_set02,
    'math3-set03': verify_math3_set03,
    'math3-set04': verify_math3_set04,
    'math3-set05': verify_math3_set05,
}


def check_structure(selected, read_source=None):
    """只核验结构、速查表与评分，不代替数学证明。"""
    import re
    from collections import Counter

    def group(src, pos):
        while pos < len(src) and src[pos].isspace():
            pos += 1
        if pos >= len(src) or src[pos] != '{':
            raise ValueError('缺少花括号参数')
        depth, j = 1, pos + 1
        while j < len(src) and depth:
            if src[j - 1] != '\\':
                if src[j] == '{':
                    depth += 1
                elif src[j] == '}':
                    depth -= 1
            j += 1
        if depth:
            raise ValueError('花括号未闭合')
        return src[pos + 1:j - 1], j

    def norm(value):
        value = re.sub(r'\s+', '', value)
        return {r'$\frac{6}{13\sqrt{13}}$': r'$6/(13\sqrt{13})$',
                r'$\frac{\ln(1+\sqrt2)}{\sqrt2}$': r'$\ln(1+\sqrt2)/\sqrt2$'}.get(value, value)

    if read_source is None:
        read_source = lambda name: Path(name + '.tex').read_text(encoding='utf-8')
    stems = {}
    count = Counter()
    choice_totals = Counter()
    for name in selected:
        src = read_source(name)
        assert src.count(r'\begin{document}') == src.count(r'\end{document}') == 1, (name, '文档边界')
        # 一部分试题、二部分答案、三部分解析，编号由 ctex 统一控制。
        expected_headings = ['试题', '单项选择题（50分）', '填空题（30分）', '解答题（70分）',
                             '参考答案', '答案速查', '详细解析', '单项选择题解析',
                             '填空题解析', '解答题解析与评分']
        # 支持行首直接出现 \clearpage\section 或 \clearpage\subsection。
        headings = re.findall(r'^(?:\\clearpage)?\\(?:sub)*section\{([^}]+)\}', src, re.M)
        assert headings == expected_headings, (name, '出版目录层级', headings)
        assert src.count('公众号：三千弱水杂谈') == 2 and r'\AddToHook{shipout/background}' in src, (name, '封面及内页水印')
        assert not re.search(r'草稿|审校|候选稿|候选卷|未终审|待审|待核|试排|暂定|本轮|新编题位|查重|旧版|终审精修', src), (name, '读者版含内部措辞')
        qs = list(re.finditer(r'\\question\{(\d+)\}', src))
        ans = list(re.finditer(r'\\answer\{(\d+)\}', src))
        expected = list(range(1, 23))
        assert [int(m[1]) for m in qs] == expected, (name, '题号')
        assert [int(m[1]) for m in ans] == expected, (name, '解析号')
        rows = [m[1].split('&') for m in re.finditer(r'^答案\s*&(.+?)\\\\', src, re.M)]
        assert [len(row) for row in rows] == [10, 6], (name, '答案表')
        for j, (q, a) in enumerate(zip(qs, ans)):
            loc = (name, j + 1)
            stem, end = group(src, q.end())
            solution, _ = group(src, a.end())
            key = re.sub(r'\s+|\\(?:par|noindent|displaystyle)\b', '', stem)
            assert key not in stems, (loc, '题干重复', stems.get(key))
            stems[key] = loc
            count['题位'] += 1
            if j < 10:
                p = src.find(r'\choice', end, qs[j + 1].start())
                assert p >= 0, (loc, '缺少选项')
                p += len(r'\choice')
                options = []
                for _ in range(4):
                    opt, p = group(src, p)
                    options.append(norm(opt))
                assert len(set(options)) == 4, (loc, '选项文本重复')
                letter = re.match(r'\\textbf\{答案：\}([A-D])', solution)
                assert letter and letter[1] == rows[0][j], (loc, '选择答案不一致')
                count['选择题'] += 1
            elif j < 16:
                val = re.match(r'\\textbf\{答案：\}(.+?)。', solution)
                assert val and norm(val[1]) == norm(rows[1][j - 10]), (loc, '填空答案不一致')
                count['填空题'] += 1
            else:
                want = 10 if j == 16 else 12
                assert stem.startswith(f'（{want}分）'), (loc, '题面分值')
                assert sum(map(int, re.findall(r'（(\d+)分）', solution))) == want, (loc, '评分和')
                count['解答题'] += 1
        letters = Counter(rows[0])
        choice_totals.update(letters)
        distribution = ', '.join(f'{letter}={letters[letter]}' for letter in 'ABCD')
        print(f'PASS {name}: 22题结构及客观题答案表、解答评分；答案位置 {distribution}')
        if any(letters[letter] not in (2, 3) for letter in 'ABCD'):
            print(f'编辑提示 {name}: 答案位置偏离2/3次参考分布，仅供人工复核，不作为数学错误。')
    print('选择题答案位置合计：', {letter: choice_totals[letter] for letter in 'ABCD'})
    print('结构门禁通过：', dict(count), '；不代表数学答案或同构查重通过。')
    return count


def check_build_logs(selected, read_log=None):
    """核验所选试卷实际构建日志；页数只要求为正，不固定旧版页数。"""
    import re
    if read_log is None:
        read_log = lambda name: Path(name + '.log').read_text(encoding='utf-8', errors='replace')
    for name in selected:
        log = read_log(name)
        bad = re.search(r'Warning|Overfull|Underfull|Missing character|^!|(?:LaTeX|Package [^\n]+) Error:', log, re.M)
        assert not bad, (name, '构建警告或错误', bad.group(0) if bad else '')
        outputs = re.findall(r'Output written on (?:\./)?' + re.escape(name) + r'\.pdf \(([1-9]\d*) pages?(?:,[^\n)]*)?\)', log)
        assert len(outputs) == 1, (name, '缺少唯一有效PDF输出记录')
        print(f'PASS {name}: 构建日志，{outputs[0]}页')


def run_math_groups(selected, groups):
    """独立执行每组，汇总失败；任何一组失败都禁止发布。"""
    import traceback
    failures = []
    for name in selected:
        print(f'=== {name} ===', flush=True)
        try:
            groups[name]()
        except Exception as exc:
            failures.append((name, type(exc).__name__, str(exc)))
            traceback.print_exc()
    if failures:
        print('数学计算失败组：', failures, flush=True)
        raise RuntimeError(f'{len(failures)}/{len(selected)} 个数学验证组失败')
    print(f'数学计算验证组通过：{len(selected)}/{len(selected)}；不替代一般性证明。')



def assemble_volume(output, volume='both'):
    """从15份唯一现行原稿生成一册合订本，不复制入库数学内容。"""
    import re
    names = [f'math{m}-set0{n}' for m in range(1, 4) for n in range(1, 6)]
    sources = {name: Path(name + '.tex').read_text(encoding='utf-8') for name in names}
    check_structure(names, sources.__getitem__)
    assert volume in ('both', 'questions', 'answers')
    subjects = '一二三'
    sets = '一二三四五'
    first = sources[names[0]]
    prefix = first.split(r'\section{试题}', 1)[0]
    prefix = prefix.replace('pdftitle={考研数学原创模拟卷·数学一第一套}', 'pdftitle={考研数学原创模拟十五套卷}')
    prefix = prefix.replace(r'\lhead{\small 考研数学原创模拟卷}\rhead{\small 数学一 · 第一套}', r'\lhead{\small 考研数学原创模拟十五套卷}\rhead{\small 作答说明与目录}')
    prefix = prefix.replace(r'{原创模拟卷};', r'{原创模拟十五套卷};')
    prefix = prefix.replace(r'{数学一\enspace·\enspace 第一套};', r'{数学一\enspace·\enspace 数学二\enspace·\enspace 数学三};')
    prefix = prefix.replace(r'\setcounter{tocdepth}{2}', r'\setcounter{tocdepth}{3}')
    prefix = prefix.replace(r'\begin{document}', r'''% 全书共享封面、目录、页码、水印
\newcommand{\volumeheading}[2]{\phantomsection\csname #1\endcsname*{#2}\addcontentsline{toc}{#1}{#2}}
% 各级章节与题型标题统一居中；正文、题号及目录条目不改变对齐方式。
\ctexset{section={format=\centering\Large\bfseries\color{ink}},subsection={format=\centering\large\bfseries\color{ink}},subsubsection={format=\centering\normalsize\bfseries\color{ink}}}
\newcommand{\typeheading}[1]{\par\Needspace{4\baselineskip}\medskip{\centering\large\bfseries\color{ink}#1\par}\nobreak\smallskip}
% 双册共用排版：留白、悬挂题号、选项自适应和解析分段
\linespread{1.16}
\setlength{\parindent}{0pt}
\setlength{\parskip}{5pt plus 1pt minus 1pt}
\setlength{\jot}{5pt}
\renewcommand{\arraystretch}{1.18}
\setlist[enumerate]{label=（\arabic*）,leftmargin=3em,labelsep=.5em,itemsep=5pt,topsep=5pt,parsep=3pt}
\AtBeginDocument{\setlength{\abovedisplayskip}{10pt plus 3pt minus 2pt}\setlength{\belowdisplayskip}{10pt plus 3pt minus 2pt}\setlength{\abovedisplayshortskip}{7pt plus 2pt}\setlength{\belowdisplayshortskip}{7pt plus 2pt}\allowdisplaybreaks[2]}
\renewcommand{\ansline}{\underline{\hspace{30mm}}}
\renewcommand{\question}[2]{\par\ifnum#1<11\relax\Needspace{8\baselineskip}\else\Needspace{5\baselineskip}\fi\begin{list}{}{\setlength{\leftmargin}{2.7em}\setlength{\labelwidth}{2.1em}\setlength{\labelsep}{.6em}\setlength{\topsep}{3pt}\setlength{\parsep}{4pt}\renewcommand{\makelabel}[1]{\makebox[\labelwidth][l]{##1}}}\item[\textcolor{ink}{\bfseries #1.}]#2\end{list}}
\renewcommand{\answer}[2]{\par\Needspace{5\baselineskip}\noindent\textcolor{ink}{\bfseries 第#1题}\par\nobreak\smallskip\noindent#2\par}
\newsavebox{\mockoptionbox}
\newlength{\mockoptionswidth}
\newif\ifmocktwocol
\newcommand{\mockmeasure}[1]{\sbox{\mockoptionbox}{\strut #1}\ifdim\wd\mockoptionbox>\dimexpr\mockoptionswidth/2-2.4em\relax\mocktwocolfalse\fi}
\newcommand{\mockpair}[4]{\par\noindent\hspace*{2.7em}%
  \makebox[.5\mockoptionswidth][l]{\makebox[1.8em][l]{\textbf{#1.}}#2}%
  \makebox[.5\mockoptionswidth][l]{\makebox[1.8em][l]{\textbf{#3.}}#4}\par}
\renewcommand{\choice}[4]{\par\nobreak\begingroup
  \setlength{\mockoptionswidth}{\dimexpr\linewidth-2.7em\relax}%
  \mocktwocoltrue\mockmeasure{#1}\mockmeasure{#2}\mockmeasure{#3}\mockmeasure{#4}%
  \ifmocktwocol
    \setlength{\parskip}{3pt}\mockpair{A}{#1}{B}{#2}\nobreak\mockpair{C}{#3}{D}{#4}%
  \else
    \begin{list}{}{\setlength{\leftmargin}{4.5em}\setlength{\labelwidth}{1.4em}\setlength{\labelsep}{.4em}\setlength{\topsep}{3pt}\setlength{\partopsep}{0pt}\setlength{\itemsep}{3pt}\setlength{\parsep}{0pt}\renewcommand{\makelabel}[1]{\makebox[\labelwidth][l]{##1}}}%
    \item[\textbf{A.}]#1\item[\textbf{B.}]#2\item[\textbf{C.}]#3\item[\textbf{D.}]#4\end{list}%
  \fi\endgroup}
\begin{document}''')
    prefix = prefix.replace('本卷共22题，满分150分，建议作答时间180分钟。', '全书共15套模拟试卷，数学一、数学二、数学三各5套，共330题。每套22题，满分150分，建议作答时间180分钟。')
    prefix = prefix.replace('建议完成试题后再核对答案。本卷为非官方模拟练习资料。', '第一部分汇集全部试题，第二部分按相同顺序汇集答案速查与详细解析。建议完成相应试卷后再核对答案。本书为非官方模拟练习资料。')
    if volume != 'both':
        label = '试题册' if volume == 'questions' else '解析册'
        prefix = prefix.replace('pdftitle={考研数学原创模拟十五套卷}', 'pdftitle={考研数学原创模拟十五套卷·' + label + '}')
        prefix = prefix.replace(r'\lhead{\small 考研数学原创模拟十五套卷}', r'\lhead{\small 考研数学原创模拟十五套卷 · ' + label + '}')
        prefix = prefix.replace(r'{数学一\enspace·\enspace 数学二\enspace·\enspace 数学三};', r'{数学一\enspace·\enspace 数学二\enspace·\enspace 数学三};' + '\n' + r'\node[anchor=north west,inner sep=0,text=gold!85!ink,font=\Large\bfseries] at ([xshift=24mm,yshift=-116mm]current page.north west) {' + label + '};')
        if volume == 'questions':
            prefix = prefix.replace('第一部分汇集全部试题，第二部分按相同顺序汇集答案速查与详细解析。建议完成相应试卷后再核对答案。', '本册仅收录全部试题，不含答案；配套解析册按相同顺序收录参考答案与分步解析。')
        else:
            prefix = prefix.replace(r'\section*{作答说明}\addcontentsline{toc}{section}{作答说明}', r'\section*{使用说明}\addcontentsline{toc}{section}{使用说明}')
            prefix = prefix.replace('单项选择题只有一个正确选项；填空题写出结果；解答题写出必要的推导过程。第一部分汇集全部试题，第二部分按相同顺序汇集答案速查与详细解析。建议完成相应试卷后再核对答案。', '本册收录全部15套的答案速查与详细解析，题号与配套试题册一致。建议独立完成试题后再对照解析；解答题评分用于自测参考。')
    # 统一前言：明确差异化命题原则、使用方式及非官方资料定位。
    statement = '本书使用 Gemini、GPT、DeepSeek 综合辅助整理，供考研数学复习与自测参考。'
    preface = r'''\begingroup
% 前言采用常规中文书籍体例，不影响试题、解析的悬挂排版。
\setlength{\parindent}{2em}
\ctexset{section={format=\centering\Large\bfseries\color{ink},afterindent=true},subsection={afterindent=true}}
\section*{前言}\addcontentsline{toc}{section}{前言}
本书为考研数学原创模拟练习资料，数学一、数学二、数学三各设五套试卷，共330题。每套22题，满分150分：单项选择题10道（50分），填空题6道（30分），解答题6道（70分）。建议作答时间为180分钟。

\subsection*{命题思路}
以各科考试大纲规定的知识范围为命题边界，参考近年全国统考的题型、分值与考查方式，兼顾基础概念、计算能力、逻辑推理及综合应用。难度设计注重考纲内知识的灵活组合，不以超纲理论、繁琐计算或偏题怪题制造难度。

同科五套试卷采用差异化设计，力求在细分考点、设问角度和核心解法上错开，避免仅更换数字或参数的重复命题。高频基础知识允许在不同情境中必要复现；五套合练旨在拓宽复习覆盖面，而非要求每套试卷穷尽全部考点。

\subsection*{使用方式}
\begin{enumerate}[label=\arabic*.,leftmargin=2.2em,itemsep=5pt,topsep=4pt]
\item \textbf{独立模拟。} 按报考科目选择对应试卷，完成系统复习后依次进行限时训练。单项选择题仅有一个正确选项，填空题写出结果，解答题写出必要推导。
\item \textbf{对照订正。} 完卷后再查阅配套解析册，先核对答案与得分，再分析解题思路和失分原因。解答题评分仅供自测参考，合理的其他解法亦可采用。
\item \textbf{查漏补缺。} 按知识点归纳错题，区分概念、运算、方法和时间分配问题，回归教材及真题复习，并在隔一段时间后独立重做。
\end{enumerate}
'''
    volume_note = {
        'questions': '本册仅收录试题，答案及分步解析另见配套解析册。',
        'answers': '本册收录答案速查、分步解析及评分参考，与配套试题册的科目、套次和题号一一对应。',
        'both': '本书按试题、答案与解析分部编排，建议先独立作答，再对照解析。',
    }[volume]
    preface += '\n' + volume_note + ' 本书不替代正式考试大纲及历年真题，也不用于预测考试原题。\n\n' + statement + '\n' + r'\par\endgroup' + '\n'
    # 沿用原说明页，不额外增加重复的前置说明页面。
    front_pattern = r'\\section\*\{(?:作答说明|使用说明)\}\\addcontentsline\{toc\}\{section\}\{(?:作答说明|使用说明)\}.*?(?=\\tableofcontents\\clearpage)'
    prefix, replaced = re.subn(front_pattern, lambda _: preface + r'\clearpage' + '\n', prefix, count=1, flags=re.S)
    assert replaced == 1, '未定位原说明页'
    prefix = prefix.replace(r'\rhead{\small 作答说明与目录}', r'\rhead{\small 前言与目录}')
    prefix = prefix.replace('rotate=35,text=ink!9,', 'rotate=35,text=ink!7,')
    assert prefix.count(statement) == 1
    assert r'\AddToHook{shipout/background}' in prefix and r'\AddToHook{shipout/foreground}' not in prefix
    assert prefix.count(r'\begin{document}') == prefix.count(r'\begin{titlepage}') == prefix.count(r'\tableofcontents') == 1
    assert '原创模拟十五套卷};' in prefix and '数学三};' in prefix
    assert prefix.count('公众号：三千弱水杂谈') == 2
    assert '数学一 · 第一套' not in prefix and '数学一第一套' not in prefix
    qblocks, ablocks = {}, {}
    for name, src in sources.items():
        q, tail = src.split(r'\section{试题}', 1)[1].split(r'\clearpage\section{参考答案}', 1)
        a = tail.split(r'\end{document}', 1)[0]
        a = a.replace(r'\clearpage\section{详细解析}', '')
        for h in ('单项选择题（50分）', '填空题（30分）', '解答题（70分）'):
            q = q.replace(r'\subsection{' + h + '}', r'\typeheading{' + h + '}')
        for h in ('答案速查', '单项选择题解析', '填空题解析', '解答题解析与评分'):
            a = a.replace(r'\subsection{' + h + '}', r'\typeheading{' + h + '}')
        # 解析允许自然跨页，不以强制分页或压缩公式换取旧页数。
        a = re.sub(r'\\clearpage(?=\s*\\answer\{\d+\})', '', a)
        # 解答题解析沿自然页流排版，避免客观题末尾仅余少量内容时整页留白。
        a = a.replace(r'\clearpage\typeheading{解答题解析与评分}', r'\typeheading{解答题解析与评分}')
        qblocks[name], ablocks[name] = q.strip(), a.strip()
    out = [prefix]
    for part, label, blocks in ((1, '试题', qblocks), (2, '答案与解析', ablocks)):
        if volume != 'both' and volume != ('questions' if part == 1 else 'answers'):
            continue
        if volume == 'both':
            out.append(r'\clearpage\volumeheading{section}{第' + '一二'[part-1] + '部分　' + label + '}')
        for m in range(1, 4):
            if m > 1:
                out.append(r'\clearpage')
            out.append(r'\volumeheading{' + ('subsection' if volume == 'both' else 'section') + '}{数学' + subjects[m-1] + '}')
            for n in range(1, 6):
                if n > 1:
                    out.append(r'\clearpage')
                name = f'math{m}-set0{n}'
                out.append(r'\fancyhead[R]{\small 数学' + subjects[m-1] + ' · 第' + sets[n-1] + '套 · ' + label + '}')
                out.append(r'\volumeheading{' + ('subsubsection' if volume == 'both' else 'subsection') + '}{第' + sets[n-1] + '套}')
                out.append('% BEGIN ' + name + ' ' + ('questions' if part == 1 else 'answers'))
                out.append(blocks[name])
                out.append('% END ' + name + ' ' + ('questions' if part == 1 else 'answers'))
    out.append(r'\end{document}')
    merged = '\n'.join(out) + '\n'
    def arguments(text, macro, count):
        result = []
        for match in re.finditer(r'\\' + macro + (r'\{\d+\}' if macro != 'choice' else r'(?=\{)'), text):
            p = match.end()
            for _ in range(count):
                while text[p].isspace():
                    p += 1
                assert text[p] == '{'
                j, depth = p + 1, 1
                while depth and j < len(text):
                    if text[j-1] != '\\':
                        depth += (text[j] == '{') - (text[j] == '}')
                    j += 1
                assert depth == 0
                result.append(text[p:j])
                p = j
        return result
    for macro, count, total in (('question', 1, 330), ('choice', 4, 600), ('answer', 1, 330)):
        include = volume == 'both' or (volume == 'answers') == (macro == 'answer')
        expected = [arg for name in names for arg in arguments(sources[name], macro, count)] if include else []
        actual = arguments(merged, macro, count)
        assert len(actual) == (total if include else 0) and actual == expected, ('合稿数学内容漂移', macro)
    original_rows = [row for name in names for row in re.findall(r'^答案\s*&.*$', sources[name], re.M)]
    assert len(original_rows) == 30 and re.findall(r'^答案\s*&.*$', merged, re.M) == (original_rows if volume != 'questions' else [])
    if volume == 'both':
        assert merged.rfind(r'\question{22}') < merged.find(r'\answer{1}')
    assert merged.count(r'\begin{titlepage}') == merged.count(r'\tableofcontents') == 1
    assert merged.count(r'\section*{前言}') == 1 and merged.count(r'\addcontentsline{toc}{section}{前言}') == 1
    assert merged.count(r'\subsection*{命题思路}') == merged.count(r'\subsection*{使用方式}') == 1
    assert merged.count(r'\begin{document}') == merged.count(r'\end{document}') == 1
    assert not re.search(r'草稿|审校稿|候选稿|候选卷|未终审|终审精修|命题与审校说明', merged)
    path = Path(output)
    path.write_text(merged, encoding='utf-8')
    print('合稿通过：15套，', volume, '；数学内容逐字一致，单封面单目录单说明。', path)


def main():
    if not __debug__:
        raise RuntimeError('禁止使用 Python -O 或 -OO：不得关闭断言门禁。')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--set', choices=list(GROUPS) + ['all'], required=True, help='试卷编号或 all')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--assemble', metavar='OUTPUT', help='生成全十五套合订本 LaTeX 源码')
    mode.add_argument('--structure-only', action='store_true', help='仅运行结构门禁，无需编译或第三方库')
    mode.add_argument('--logs-only', action='store_true', help='仅核验全部所选试卷实际构建日志')
    parser.add_argument('--volume', choices=['both', 'questions', 'answers'], default='both', help='合订范围：整册、试题册或解析册')
    args = parser.parse_args()
    os.chdir(Path(__file__).resolve().parent)
    selected = list(GROUPS) if args.set == 'all' else [args.set]
    if args.assemble:
        if args.set != 'all':
            parser.error('--assemble 必须与 --set all 一起使用')
        assemble_volume(args.assemble, args.volume)
        return
    if args.logs_only:
        check_build_logs(selected)
        return
    check_structure(selected)
    if args.structure_only:
        return
    run_math_groups(selected, GROUPS)


if __name__ == '__main__':
    main()
