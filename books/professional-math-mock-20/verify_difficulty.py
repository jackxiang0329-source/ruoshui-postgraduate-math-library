#!/usr/bin/env python3
"""新增难度题的独立符号/有限样本核验，不替代一般证明。"""
def check_difficulty():
    import sympy as s
    from itertools import product
    M=s.Matrix;R=s.Rational;x,t,u,v=s.symbols('x t u v', real=True);n=s.symbols('n',positive=True,integer=True)
    count=0
    def ck(name,test):
        nonlocal count
        assert bool(test), name
        count+=1;print('PASS',name)
    def eq(a,b):return s.simplify(a-b)==0
    ck('数分5-2 核的一阶矩',eq(s.integrate(x**n*(1-x),(x,0,1)),1/((n+1)*(n+2))))
    ck('数分5-12 隐函数二阶公式',eq(-(2*(2*x)**2-2*0*2*x*2*t+2*(2*t)**2)/(2*t)**3,-(x*x+t*t)/t**3))
    ck('数分6-6 能量核',eq(x*(1-x)**2+(1-x)*x*x,x*(1-x)) and s.integrate(x*(1-x),(x,0,1))==R(1,6))
    ck('数分7-6 反柯西最佳界',eq((u+v)/2*(1/u+1/v)/2,(u+v)**2/(4*u*v)))
    p=x-R(1,2);q=x*x-x+R(1,6);f=12*p-180*q
    ck('数分9-5 最优函数三矩', [s.integrate(x**k*f,(x,0,1)) for k in range(3)]==[0,1,0])
    ck('数分9-5 最优值', s.integrate(f*f,(x,0,1))==192)
    f=x**3/6-x**4/12-x/12
    ck('数分10-6 最佳常数取等',f.subs(x,0)==0 and f.subs(x,1)==0 and eq(s.diff(f,x,2),x*(1-x)) and eq(s.integrate(f,(x,0,1))**2,s.integrate(s.diff(f,x,2)**2,(x,0,1))/120))
    ck('高代5-9 多项式重数样本',s.rem((x*x-1)**2*(x**4-1)**2, (x-1)**2*(x+1)**2)==0)
    p=x**4+3*x**3+5*x*x+3*x+1
    ck('高代6-1 回文降阶',eq(p,x*x*((x+1/x)**2+3*(x+1/x)+3)))
    A=M([[0,0,0,0],[1,0,0,0],[0,0,0,0],[0,0,1,0]]);B=M([[0,0,0,0],[0,0,0,0],[1,0,0,0],[0,1,0,0]])
    ck('高代6-9 幂零锐界样本',A*B==B*A and A**2==B**2==s.zeros(4) and (A+B)**2!=s.zeros(4) and (A+B)**3==s.zeros(4))
    A=M([[1,0],[0,0]]);B=M([[0,0],[0,1]]);ck('高代8-3 秩可加样本',(A+B).rank()==A.rank()+B.rank())
    A=M([[1,0],[0,0]]);X=M([[2],[3]]);B=A*X;C=M([[4]]);H=A.row_join(B).col_join(B.T.row_join(C));ck('高代8-12 奇异主块配方',C-X.T*A*X==M([[0]]) and H.rank()==1)
    A=M([[1,0,0],[0,0,0]]);C=M([[1,0],[0,1],[0,0]]);X=M([[1,2,3],[4,5,6],[7,8,9]]);B=A*X;D=X*C
    ck('高代9-4 矩阵方程兼容',A*D==B*C and M.hstack(A,B).rank()==A.rank() and (3-A.rank())*(3-C.rank())==2)
    def J(k):return M(k,k,lambda i,j:1 if j==i+1 else 0)
    for r,c in [(2,3),(3,2),(3,4)]:
        Z=M(r,c,lambda i,j:s.Symbol(f'z{i}_{j}'));L,_=s.linear_eq_to_matrix(list(J(r)*Z-Z*J(c)),list(Z));ck(f'高代9-7 交织维数 {r}×{c}',r*c-L.rank()==min(r,c))
    A=M([[0,1],[1,0]]);B=M([[1,2],[0,1]]);C=M([[0,0],[2,1]])
    T=A.row_join(B).row_join(C).col_join(C.row_join(A).row_join(B)).col_join(B.row_join(C).row_join(A));
    # 三次单位根上的矩阵行列式，先按多项式化简再取根。
    z=s.symbols('z');p=(A+z*B+z*z*C).det();omega=-R(1,2)+s.sqrt(3)*s.I/2
    ck('高代10-2 分块循环非交换样本',eq(T.det(),p.subs(z,1)*p.subs(z,omega)*p.subs(z,omega**2)))
    A=M([[4,1],[0,4]]);G=2*s.eye(2)+(A-4*s.eye(2))/4;ck('高代10-3 多项式平方根样本',G**2==A)
    A=M([[0,0],[1,0]]);U=M([1,0]);V=M([[3,-2]]);ck('高代10-4 特征多项式配置样本',eq((t*s.eye(2)-A-U*V).det(),t*t-3*t+2))
    ck('高代10-12 反对称标准基样本',M([[0,1],[-1,0]]).det()==1)
    # 第二轮难度修订：以下为独立算式、构造和有限样本核对。
    ck('数分6-8 反例的峰值', (4*n*x*(1-n*x)).subs(x,1/(2*n))==1)
    k=s.symbols('k',positive=True,integer=True)
    ck('数分10-3 三角尖峰面积',s.integrate(1-x/u,(x,0,u))*2==u)
    ck('数分9-11 双约束等号',eq(6*(1/s.sqrt(6))**2,1) and eq(2*(1/s.sqrt(6))**3,1/(3*s.sqrt(6))))
    A=M([[1,0,1],[0,1,1],[0,0,0]]);P=s.diag(1,0,0);ck('高代5-11 秩最佳逼近样本',(A-P*A).rank()==1 and A.rank()==2)
    A=M([[1,2],[0,0]]);b=M([0,1]);c=M([1,0]);H=A.row_join(b).col_join(c.T.row_join(M([[3]])));ck('高代9-2 加边逆右下元素',H.det()!=0 and H.inv()[-1,-1]==0)
    A=s.diag(1,1,-1,-1,0);U=M([[1,0,0],[0,1,0],[1,0,0],[0,1,0],[0,0,1]]);ck('高代9-6 全零子空间锐界样本',U.rank()==3 and U.T*A*U==s.zeros(3))
    A=M([[0,0,-2],[1,0,3],[0,1,0]]);u0=M([1,0,0]);C=M.hstack(u0,A*u0,A**2*u0);v0=C.inv().T[:,2];D=M.hstack(v0,A.T*v0,(A.T)**2*v0);P=D*C.inv();ck('高代10-8 对偶循环基',D.det()!=0 and P*A*P.inv()==A.T)
    # 第三轮：独立验证代表性构造与数值特例。
    y=s.symbols('y',real=True); f=x+y*y/x; H=s.hessian(f,(x,y));ck('数分8-10 齐次函数样本',eq(x*s.diff(f,x)+y*s.diff(f,y),f) and eq(H.det(),0))
    for p in (1,2,3):
        vals=[R(1,k*k) for k in range(1,8)];ck(f'数分9-7 有限三角和 p={p}',sum(k**(p-1)*sum(vals[k-1:]) for k in range(1,8))==sum(vals[k-1]*sum(i**(p-1) for i in range(1,k+1)) for k in range(1,8)))
    f=x*x+3*x*y+2*y*y+x**4;phi=-3*x/4;g=s.expand(f.subs(y,phi));ck('数分10-9 驻点消元样本',eq(s.diff(f,y).subs(y,phi),0) and eq(s.diff(g,x,2).subs(x,0),s.diff(f,x,2).subs({x:0,y:0})-R(9,4)))
    A=M([[1,0],[0,0]]);B=M([[2],[3]]);C=M([[4,5]]);X=M([[8]]);H=A.row_join(B).col_join(C.row_join(X));ck('高代8-11 最小补全秩样本',H.rank()==A.row_join(B).rank()+A.col_join(C).rank()-A.rank())
    A=M([[1,2,3],[4,5,6],[7,8,9]]);B=s.diag(1,1,0);ck('高代9-3 行列式铅笔最高次系数',s.Poly((A+t*B).det(),t).coeff_monomial(t**2)==9)
    P=s.diag(1,1,0,0);Q=s.diag(1,0,1,0);ck('高代10-10 交换投影秩公式',(P+Q).rank()==P.rank()+Q.rank()-(P*Q).rank() and (P*Q)**2==P*Q)
    # 第四轮：新题的具体构造、谱例及参数恒等式独立核对。
    A=s.diag(2,1,-3);v=M([1,1,0]);P=M.hstack(v,A*v,M([0,0,1]));B=P.inv()*A*P;S=M([[1,3],[1,-3]]);R0=s.diag(1,S);F=R0.inv()*B*R0
    ck('高代8-7 零对角换基样本',F.diagonal()==M([[0,0,0]]) and F.charpoly().as_expr()==A.charpoly().as_expr())
    A=M([[0,1,0],[1,0,1],[0,1,0]]);B=A[:2,:2];ck('高代10-7 特征值严格交错样本',set(A.eigenvals())=={s.sqrt(2),0,-s.sqrt(2)} and set(B.eigenvals())=={1,-1})
    w=-t/(1+t);ck('数分9-10 参数反演导数',eq(s.log(1+t)/t-s.log(1+t)/(t*(1+t)),s.log(1+t)/(1+t)) and eq((-w/(1+w)),t))
    import mpmath as mp
    with mp.workdps(40):
        def F0(a):return mp.quad(lambda z:mp.log1p(a*z)/z,[0,1])
        ck('数分9-10 正负参数反演有限样本',all(abs(F0(a)+F0(-a/(1+a))-mp.log1p(a)**2/2)<mp.mpf('1e-32') for a in [mp.mpf('-0.8'),mp.mpf('-0.25'),mp.mpf('0.5'),mp.mpf('2')]))
    # 第五轮：独立核验新构造的具体样本；一般结论见逐题证明。
    for N in (2,5,8):
        ws=[s.binomial(N,j)*x**j*(1-x)**(N-j) for j in range(N+1)]
        ck(f'数分5-3 二项式权重矩 N={N}',eq(sum(ws),1) and eq(sum((R(j,N)-x)**2*ws[j] for j in range(N+1)),x*(1-x)/N))
    A=M([[1,2,3],[0,1,4],[1,3,7]]);P=M([[1,2,0],[0,1,0],[0,0,1]]);B=P*A
    ck('高代1-10 同解行等价样本',P.det()!=0 and A.rref()[0]==B.rref()[0] and A.nullspace()==B.nullspace())
    A=M([[4,1,2],[1,5,1],[2,1,6]]);S=A[1:,1:]-A[1:,:1]*A[:1,1:]/A[0,0]
    ck('高代6-6 正定矩阵行列式严格界样本',A.is_positive_definite and S.is_positive_definite and A.det()==A[0,0]*S.det() and A.det()<4*5*6)
    A=s.diag(0,1,2);B=M([[0,0,0],[1,0,0],[0,1,0]])
    ck('高代7-8 谱平移幂零指数锐界样本',A*B-B*A==B and B**2!=s.zeros(3) and B**3==s.zeros(3))
    f=3*x*x+2*x-4
    ck('数分4-10 梯形上界取等样本',eq((f.subs(x,0)+f.subs(x,1))/2-s.integrate(f,(x,0,1)),R(6,12)))
    # 第六轮：具体样本，不替代一般证明。
    A=M([[2,1],[1,2]]);B=A+M([[1,0],[0,0]])
    ck('高代6-3 逆序半正定且奇异样本',(A.inv()-B.inv()).is_positive_semidefinite and (A.inv()-B.inv()).rank()==1)
    B=A+M([[2,1],[1,2]])
    ck('高代6-3 逆序严格样本',(A.inv()-B.inv()).is_positive_definite)
    mats=[M([[1,3],[-2,4]]),M([[0,2],[2,1]]),s.zeros(2)]
    m0=max(sum(abs(a[i,j]) for j in range(a.cols)) for a in mats for i in range(a.rows));t0=m0+1
    ck('高代7-3 统一对角占优平移样本',all((a-t0*s.eye(2)).det()!=0 for a in mats))
    # 用非交换样本检查幂差恒等式及多项式秩界。
    A=M([[1,1],[0,2]]);B=M([[0,2],[1,0]]);D=A-B
    ck('高代6-8 非交换幂差展开',A*B!=B*A and all(A**j-B**j==sum((A**k*D*B**(j-1-k) for k in range(j)),s.zeros(2)) for j in (1,2,3,4)))
    # 误差桥接示例：f(x)=1/x^2。
    ck('数分7-7 采样误差样本',all(0<=R(1,j*j)-1/R(j*(j+1))<=R(1,j*j)-R(1,(j+1)**2) for j in range(1,20)))
    # 第七轮：新题具体算例与有限样本（一般结论见正式证明）。
    h=s.symbols('h',positive=True)
    ck('数分3-11 对称差分余项核',s.integrate(h-x,(x,0,h))==h*h/2)
    mm,nn=s.symbols('M N',positive=True)
    ck('数分3-11 优化步长与常数',eq((mm/h+nn*h/2).subs(h,s.sqrt(2*mm/nn)),s.sqrt(2*mm*nn)))
    A=M([[1,1,0,2],[0,1,1,2]])
    ck('高代2-11 删列秩样本',all(A[:,[k for k in range(4) if k!=j]].rank()==A.rank() for j in range(4)) and A*M([-3,1,-3,1])==s.zeros(2,1))
    B=M([[1,0,0],[0,1,1]])
    ck('高代2-11 反例坐标恒零',B[:,1:].rank()<B.rank() and all(v[0]==0 for v in B.nullspace()))
    # 对称矩阵空间按 (j,i) 顺序排列；独立构建诱导矩阵。
    def induced(A):
        d=A.rows; pairs=[(i,j) for j in range(d) for i in range(j+1)]
        cols=[]
        for i,j in pairs:
            X=s.zeros(d);X[i,j]=1;X[j,i]=1
            Y=A*X*A.T;cols.append(M([Y[k,l] for k,l in pairs]))
        return M.hstack(*cols)
    for label,A in [('非对角化',M([[2,1,0],[0,2,1],[0,0,3]])),('奇异',M([[1,2],[2,4]])),('一般实阵',M([[1,2],[-1,0]]))]:
        L=induced(A);ev=[z for z,m in A.eigenvals().items() for _ in range(m)]
        target=s.prod(t-ev[i]*ev[j] for j in range(len(ev)) for i in range(j+1))
        ck('高代10-11 '+label+' 诱导变换',eq(L.charpoly().as_expr().subs(L.charpoly().gen,t),target) and eq(L.det(),A.det()**(A.rows+1)) and eq(s.trace(L),(s.trace(A)**2+s.trace(A*A))/2))
    # 第八轮：核验重心公式、反常二重积分与两种矩阵构造；有限算例不替代证明。
    f=2+x; g=1+x
    ar=s.integrate(f-g,(x,0,1)); moment=s.integrate((f*f-g*g)/2,(x,0,1))
    ck('数分5-8 旋转圆环体积样本',eq(s.pi*s.integrate(f*f-g*g,(x,0,1)),2*s.pi*moment) and ar==1 and moment==2)
    th=s.symbols('theta',real=True);rv=M([x,f*s.cos(th),f*s.sin(th)])
    cr=rv.diff(x).cross(rv.diff(th));ck('数分5-8 旋转曲面积元',eq(cr.dot(cr),f*f*(1+s.diff(f,x)**2)))
    y=s.symbols('y',positive=True);ff=(x*x-y*y)/(x*x+y*y)**2
    ck('数分9-8 两个积分原函数',eq(s.diff(y/(x*x+y*y),y),ff) and eq(s.diff(x/(x*x+y*y),x),-ff))
    ck('数分9-8 两种累次积分值',eq(s.integrate(1/(1+x*x),(x,0,1)),s.pi/4) and eq(ff.subs({x:y,y:x},simultaneous=True),-ff))
    A=M([[1,1],[1,0],[0,1]]);Q=M([[1/s.sqrt(2),1/s.sqrt(6)],[1/s.sqrt(2),-1/s.sqrt(6)],[0,2/s.sqrt(6)]]);RR=M([[s.sqrt(2),1/s.sqrt(2)],[0,s.sqrt(R(3,2))]])
    ck('高代6-7 薄正交三角分解',s.simplify(Q.T*Q)==s.eye(2) and s.simplify(Q*RR)==A and eq((A.T*A).det(),RR.det()**2))
    U=M([[1,s.I],[s.I,1]])/s.sqrt(2);D=s.diag(2+s.I,3-2*s.I);A=s.simplify(U*D*U.H)
    ck('高代8-8 正规非自伴酉对角化样本',s.simplify(U.H*U)==s.eye(2) and s.simplify(A.H*A-A*A.H)==s.zeros(2) and s.simplify(U.H*A*U)==D and A!=A.H)
    D=s.diag(2,-3);A=s.simplify(U*D*U.H)
    ck('高代8-8 正规实谱自伴样本',A==A.H and s.simplify(U.H*A*U)==D)
    # 第九轮：新题算例、换元雅可比和代表性参数核对。
    pp,qq,rr,tt=s.symbols('p q r t',positive=True)
    J=M([rr*tt,rr*(1-tt)]).jacobian([rr,tt]);ck('数分5-5 贝塔换元雅可比',eq(J.det(),-rr))
    ck('数分5-5 贝塔伽马整数与半整数样本',eq(s.integrate(tt*(1-tt)**2,(tt,0,1)),s.gamma(2)*s.gamma(3)/s.gamma(5)) and eq(s.integrate(2,(tt,0,s.pi/2)),s.gamma(R(1,2))**2) and eq(s.integrate(2*s.sin(tt)**2*s.cos(tt)**4,(tt,0,s.pi/2)),s.gamma(R(3,2))*s.gamma(R(5,2))/s.gamma(4)))
    xt=s.sqrt((1-tt*tt)/(1+tt*tt));rvec=M([xt,tt,tt*xt]);v0=rvec.diff(tt).subs(tt,0);a0=rvec.diff(tt,2).subs(tt,0)
    ck('数分7-5 空间交线方程',eq(rvec.dot(rvec),1) and eq(rvec[2],rvec[0]*rvec[1]))
    ck('数分7-5 曲率与切向量',v0==M([0,1,1]) and a0==M([-2,0,0]) and eq(v0.cross(a0).norm()/v0.norm()**3,1))
    aa,bb,cc,theta,phi=s.symbols('a b c theta phi',positive=True)
    xyz=M([aa*rr*s.sin(theta)*s.cos(phi),bb*rr*s.sin(theta)*s.sin(phi),cc*rr*s.cos(theta)])
    ck('数分8-11 广义球坐标雅可比',eq(xyz.jacobian([rr,theta,phi]).det(),aa*bb*cc*rr**2*s.sin(theta)))
    ck('数分8-11 二阶矩密度样本',eq(s.integrate(rr**4*(1-rr**2),(rr,0,1))/s.integrate(rr**2*(1-rr**2),(rr,0,1))/3,R(1,7)))
    B=M([[1,2],[0,1],[1,3]]);C=M([[1,0,1],[0,1,1]]);A=M([[1,2,3],[0,1,1],[1,3,4]])
    ck('高代7-4 满秩分解',B*C==A and B.rank()==C.rank()==A.rank()==2)
    S=M([[2,1],[1,1]]);ck('高代7-4 满秩分解基变换',(B*S)*(S.inv()*C)==A and (B*S).rank()==(S.inv()*C).rank()==2)
    # 第十轮：具体符号与有限样本，不替代一般证明。
    xx,yy,zz=s.symbols('x y z',real=True)
    F=xx**2/4+yy**2/9+zz**2/16-1;pt={xx:2,yy:0,zz:0}
    ck('数分5-11 椭球切平面法向量样本',F.subs(pt)==0 and M([s.diff(F,k).subs(pt) for k in (xx,yy,zz)])==M([1,0,0]))
    rad=s.symbols('rho',nonnegative=True);ang=s.symbols('theta',real=True)
    cyl=M([rad*s.cos(ang),rad*s.sin(ang),zz]);ck('数分6-11 柱坐标雅可比',eq(cyl.jacobian([rad,ang,zz]).det(),rad))
    # R=2,h=7,a=1,b=2 的斜截圆柱，独立积分体积及三阶一阶矩。
    H=7+rad*(s.cos(ang)+2*s.sin(ang))
    def integ(v):return s.integrate(s.integrate(s.expand_trig(v*rad),(ang,0,2*s.pi)),(rad,0,2))
    vol=integ(H);ck('数分6-11 柱体体积',eq(vol,28*s.pi))
    ck('数分6-11 柱体重心',all(eq(integ(v)/vol,target) for v,target in [(cyl[0]*H,R(1,7)),(cyl[1]*H,R(2,7)),(H**2/2,R(27,7))]))
    # alpha=3,N=4: R_4=x^5(1-x)^2, maximum at 5/7.
    tail=xx**5*(1-xx)**2;at=R(5,7)
    ck('数分8-8 余项最优界样本',s.diff(tail,xx).subs(xx,at)==0 and tail.subs(xx,at)==R(5**5*2**2,7**7))
    graph=M([xx,yy,1-xx**2-yy**2]);normal=graph.diff(xx).cross(graph.diff(yy))
    ck('数分10-10 图形曲面有向面积元',normal==M([2*xx,2*yy,1]) and eq(graph.dot(normal),1+xx**2+yy**2))
    ck('数分10-10 圆柱分片投影积分',eq(s.integrate(s.sqrt(1-xx**2),(xx,-1,1)),s.pi/2))
    U=M([[3,-4],[4,3]])/5;V=M([[0,-1],[1,0]]);D=s.diag(3,2);A=U*D*V.T;Q=U*V.T
    def norm2(B):return s.trace(B.T*B)
    ck('高代8-10 可逆阵最优正交阵样本',Q.T*Q==s.eye(2) and norm2(A-Q)==5 and (A.T*A).eigenvals()=={9:1,4:1})
    D=s.diag(3,0);A=U*D*V.T;Q1=U*V.T;Q2=U*s.diag(1,-1)*V.T
    ck('高代8-10 奇异阵非唯一性样本',Q1!=Q2 and Q1.T*Q1==Q2.T*Q2==s.eye(2) and norm2(A-Q1)==norm2(A-Q2)==5)
    # 第十一轮：递推、三向投影及有理标准形具体核验。
    ck('数分5-5 伽马递推整数及半整数',all(eq(s.gamma(p+1),p*s.gamma(p)) for p in (R(1,2),R(3,2),3)))
    ck('数分5-5 贝塔双递推样本',all(eq(s.beta(p+1,q).expand(func=True),p/(p+q)*s.beta(p,q).expand(func=True)) and eq(s.beta(p,q+1).expand(func=True),q/(p+q)*s.beta(p,q).expand(func=True)) for p,q in [(R(2),R(3)),(R(3),R(4))]))
    g=yy**2+zz**3;h=zz**2+xx**3
    r1=M([g,yy,zz]);r2=M([xx,h,zz])
    ck('数分10-10 yz与zx正向投影叉积',r1.diff(yy).cross(r1.diff(zz))==M([1,-2*yy,-3*zz**2]) and r2.diff(zz).cross(r2.diff(xx))==M([-3*xx**2,1,-2*zz]))
    L=s.symbols('L',positive=True)
    ck('数分10-10 圆柱参数化独立通量核验',eq(s.integrate(s.cos(ang)**2,(ang,0,2*s.pi))*L,s.pi*L))
    A=M([[1,1,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,2]]);w=M([0,1,0,1]);P=M.hstack(M([0,0,1,0]),w,A*w,A**2*w);C=M([[1,0,0,0],[0,0,0,2],[0,1,0,-5],[0,0,1,4]])
    ck('高代4-7 有理标准形显式基',P.det()!=0 and A*P==P*C)
    ck('高代4-7 有理标准形特征多项式',C.charpoly().all_coeffs()==A.charpoly().all_coeffs() and C[1:,1:].charpoly().all_coeffs()==[1,-4,5,-2])
    # 第十九轮：闭形式分解、迹幂和恢复、零锥刚性。
    r=s.symbols('r',positive=True);a=s.symbols('a',real=True);theta=s.symbols('theta',real=True);u=s.symbols('u',positive=True);v=s.symbols('v',real=True)
    G=r**2*s.cos(2*theta)+s.log(r);A=G.diff(r);B=G.diff(theta)+a
    ck('数分10-11 极坐标交叉偏导与环流',eq(B.diff(r),A.diff(theta)) and eq(s.integrate(B,(theta,0,2*s.pi)),2*s.pi*a))
    ck('数分10-11 周期原函数构造',eq(s.integrate(A.subs({theta:0,r:u}),(u,1,r))+s.integrate((B-a).subs(theta,v),(v,0,theta)),G-1))
    T=s.diag(M([[s.I,1],[0,s.I]]),M([[2,1],[0,2]]),M([[0]]));mom=[s.trace(T**k) for k in range(10)]
    H=lambda m:M(m,m,lambda i,j:mom[i+j]);d=3
    ck('高代9-8 复谱重复根与幂和矩阵秩',H(5).rank()==d and H(d).det()!=0)
    co=H(d).inv()*(-M(mom[d:2*d]));z=s.symbols('z');p=z**d+sum(co[k]*z**k for k in range(d))
    ck('高代9-8 迹矩恢复不同特征值多项式',eq(p,z*(z-2)*(z-s.I)))
    for pos,neg in [(1,1),(2,3),(3,1)]:
        dim=pos+neg;I=s.eye(dim);e=[I[:,i] for i in range(dim)];pairs=[(i,j) for i in range(dim) for j in range(i,dim)]
        vectors=[e[i]+sign*e[j] for i in range(pos) for j in range(pos,dim) for sign in (-1,1)]
        vectors += [(e[i]+e[k])/s.sqrt(2)+e[pos] for i in range(pos) for k in range(i+1,pos)]
        vectors += [e[0]+(e[j]+e[l])/s.sqrt(2) for j in range(pos,dim) for l in range(j+1,dim)]
        J=s.diag(*([1]*pos+[-1]*neg));C=M([[v[i]*v[j]*(1 if i==j else 2) for i,j in pairs] for v in vectors]);diag=M([J[i,j] for i,j in pairs]);
        ck(f'高代10-6 零锥测试向量及系数核 ({pos},{neg})',all((w.T*J*w)[0]==0 for w in vectors) and C*diag==s.zeros(C.rows,1) and C.rank()==len(pairs)-1)
    # 第二十一轮：当前题目对应的独立有限样本检查，非一般性证明。
    for k in (2,5,10):
        f=x**2+x/k
        ck(f'数分10-7 凸函数列差商样本 n={k}',s.diff(f,x,2)==2 and s.simplify(s.diff(f,x)-2*x)==R(1,k))
    ck('数分10-7 端点反例固定误差',s.simplify((R(1,2)**(1/R(5)))**5)==R(1,2))
    for dim,order in ((4,2),(7,3),(6,4)):
        N=M(dim,dim,lambda i,j:1 if j==i+1 else 0);A=2*s.eye(dim)+N;B=N**order*(s.eye(dim)+N)
        ck(f'高代8-9 多项式幂秩 n={dim},s={order}',all((B**k).rank()==max(dim-order*k,0) for k in range(1,dim+1)))
    P=M([[1,2,1],[0,1,1],[1,0,1]]);T=M([[1,1,0],[0,1,0],[0,0,2]]);U=T**2+3*s.eye(3)
    X=P*T*P.inv();Y=P*U*P.inv()
    ck('高代9-9 非对角化交换族共同旗样本',X*Y==Y*X and T[0,1]!=0 and all((P.inv()*Z*P)[i,j]==0 for Z in (X,Y) for i in range(3) for j in range(i)))
    print('DIFFICULTY_TOTAL',count)
if __name__=='__main__':check_difficulty()
