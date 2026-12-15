#!/usr/bin/env python3
"""核验数学分析十套第1题50小题。解析证明由题解承担；数值核验并非证明。"""
import sympy as s
import mpmath as m

def check_calculations():
    x,t=s.symbols('x t',real=True); n=s.symbols('n',positive=True,integer=True); R=s.Rational
    m.mp.dps=40; checks=[]
    def ck(name,cond):
        assert bool(cond),name
        checks.append(name);print('PASS',name)
    def eq(a,b):return s.simplify(a-b)==0
    def close(a,b):return abs(a-b)<m.mpf('1e-28')
    def der(a,b):return eq(s.diff(a,x),b)
    def lim(a,v,to,b):return eq(s.limit(a,v,to),b)
    ck('数分1-1(1)',lim(n*((1+1/n)**3-1),n,s.oo,3))
    ck('数分1-1(2)',lim((1-s.cos(3*x))/x**2,x,0,R(9,2)))
    ck('数分1-1(3)',der(s.atan(x+2),1/(x*x+4*x+5)))
    ck('数分1-1(4)',close(m.quad(lambda t:m.sin(t)**3/(m.sin(t)**3+m.cos(t)**3),[0,m.pi/2]),m.pi/4))
    ck('数分1-1(5)',eq(s.summation(1/(n*(n+1)*(n+2)),(n,1,s.oo)),R(1,4)))
    # Factorial limit checked by direct upper-bound proof; finite samples corroborate.
    ck('数分2-1(1)',lim(R(1,2)**n,n,s.oo,0) and all(s.factorial(k)/k**k<=R(1,2)**(k//2) for k in range(2,51)))
    ck('数分2-1(2)',lim(s.log(1+2*x)/x,x,0,2))
    ck('数分2-1(3)',der(s.asin(x/3),1/s.sqrt(9-x*x)))
    ck('数分2-1(4)',close(m.quad(lambda t:1/(2+3*m.sin(t)**2),[0,m.pi/2]),m.pi/(2*m.sqrt(10))))
    ck('数分2-1(5)',eq(s.summation(n/3**n,(n,1,s.oo)),R(3,4)))
    ck('数分3-1(1)',lim((2**(n+1)-1)/2**n,n,s.oo,2))
    ck('数分3-1(2)',lim((s.sin(x)-x)/x**3,x,0,-R(1,6)))
    ck('数分3-1(3)',der(s.log(x)-s.log(x+1)+1/(x+1),1/(x*(x+1)**2)))
    ck('数分3-1(4)',eq(s.integrate(x*s.atan(x),(x,0,1)),s.pi/4-R(1,2)))
    ck('数分3-1(5)',close(m.nsum(lambda k:1/m.factorial(k+1),[1,m.inf]),m.e-2))
    ck('数分4-1(1) 积分夹逼',lim(2*s.sqrt(1+1/n)-2/s.sqrt(n),n,s.oo,2) and lim(2-1/s.sqrt(n),n,s.oo,2) and all(2*(m.sqrt(j+1)-1)<=m.fsum(1/m.sqrt(k) for k in range(1,j+1))<=2*m.sqrt(j)-1 for j in (1,2,5,20,100)))
    ck('数分4-1(2)',lim((s.sqrt(1+5*x)-s.sqrt(1+x))/x,x,0,2))
    ck('数分4-1(3)',der(s.atan(s.exp(x)),s.exp(x)/(1+s.exp(2*x))))
    ck('数分4-1(4)',close(m.quad(lambda t:t*t*m.sqrt(1-t*t),[0,1]),m.pi/16))
    ck('数分4-1(5)',close(m.nsum(lambda k:(-1)**(k-1)/(k*2**k),[1,m.inf]),m.log(m.mpf('1.5'))))
    # 沃利斯递推的有限样本核对；夹逼极限由正文证明。
    ck('数分5-1(1) 沃利斯积分递推',all(s.prod(R(2*k-1,2*k) for k in range(1,j+1))==s.binomial(2*j,j)/4**j and m.mpf(2*j)/(m.pi*(2*j+1)) <= j*(m.binomial(2*j,j)/4**j)**2 <= 1/m.pi for j in range(1,40)))
    ck('数分5-1(2) 难度修订',lim((s.log(1+x)-s.atan(x)+x*x/2)/x**3,x,0,R(2,3)))
    ck('数分5-1(3)',der(x*s.atan(2*x)-s.log(1+4*x*x)/4,s.atan(2*x)))
    # Endpoint substitution sin avoids cos(pi/2) rounding.
    ck('数分5-1(4)',close(m.quad(lambda t:m.log(m.sin(t)),[0,m.pi/2]),-m.pi*m.log(2)/2))
    ck('数分5-1(5) 反正切差角有限和',all(close(m.fsum(m.atan(1/m.mpf(k*k+k+1)) for k in range(1,j+1)),m.atan(j+1)-m.pi/4) for j in (1,5,30,100)))
    ck('数分6-1(1) 难度修订',lim((n+1)*s.log(n+1)/(n*(2*s.log(n)+1)),n,s.oo,R(1,2)) and lim((n+1)*s.log(n+1)/((n+1)*(2*s.log(n+1)+1)),n,s.oo,R(1,2)))
    # 独立验证尾项积分原函数及分部积分恒等式的导数，通用极限见解析。
    a,u=s.symbols('a u',positive=True);ck('数分6-1(2) 高频尾积分',eq(3*s.integrate(u**(-4),(u,a,s.oo)),a**(-3)) and eq(s.diff(s.cos(x)/x**3,x),-s.sin(x)/x**3-3*s.cos(x)/x**4))
    ck('数分6-1(3)',der(2*s.sqrt(1+x)-2*s.log(1+s.sqrt(1+x)),1/(1+s.sqrt(1+x))))
    q=x*x-2*x+R(3,4)
    ck('数分6-1(4) 难度修订',close(m.quad(lambda t:m.atan(t)/(1+t)**2,[0,1]),m.log(2)/4))
    ck('数分6-1(5)',close(m.fsum(m.sin(k*m.pi/3)/2**k for k in range(1,201)),m.sqrt(3)/3))
    ck('数分7-1(1) 难度修订',eq(s.integrate(s.log(1+x),(x,0,1)),2*s.log(2)-1) and eq(s.exp(2*s.log(2)-1),4/s.E))
    ck('数分7-1(2) 难度修订',lim((s.sqrt(1+s.tan(x))-s.sqrt(1+s.sin(x)))/x**3,x,0,R(1,4)))
    ck('数分7-1(3)',der(-(x*x+2*x+2)*s.exp(-x),x*x*s.exp(-x)))
    ck('数分7-1(4) 难度修订',close(m.quad(lambda t:t/(1+m.sin(t)),[0,m.pi/2]),m.log(2)))
    ck('数分7-1(5) 二项式系数端点和',eq(s.summation(s.binomial(2*n,n)/((n+1)*4**n),(n,0,s.oo)),2))
    ck('数分8-1(1) 难度修订',eq(s.limit(n*n*(s.exp(n*s.log(1-1/n**2))-1+1/n),n,s.oo),R(1,2)))
    ck('数分8-1(2) 难度修订',lim((s.log(s.cos(x))+x*x/2)/x**4,x,0,-R(1,12)))
    ck('数分8-1(3) 难度修订',der(s.atan(x)/8-x*(1-x*x)/(8*(1+x*x)**2),x*x/(1+x*x)**3))
    ck('数分8-1(4) 难度修订',close(m.quad(lambda t:t*m.log(t)/(1+t*t)**2,[0,1]),-m.log(2)/4))
    ck('数分8-1(5) 难度修订',close(m.fsum(m.harmonic(k)/2**k for k in range(1,200)),2*m.log(2)))
    ck('数分9-1(1) 难度修订',eq(-s.integrate(1/x**2,(x,1,2))/2,-R(1,4)) and abs(100000*(m.harmonic(200000)-m.harmonic(100000)-m.log(2))+m.mpf('0.25'))<m.mpf('1e-5'))
    ck('数分9-1(2) 难度修订',lim((s.exp(s.log(1+x)/x)-s.E)/x,x,0,-s.E/2))
    ck('数分9-1(3) 难度修订',eq(s.diff(s.acos(1/t)/2-s.sqrt(t*t-1)/(2*t*t),t).subs(t,x+2).subs(x,1),s.sqrt(8)/27) and close(m.diff(lambda t:m.acos(1/t)/2-m.sqrt(t*t-1)/(2*t*t),m.mpf(2)),m.sqrt(3)/8))
    ck('数分9-1(4) 指数参数积分',close(m.quad(lambda z:(z-z**4)/(-m.log(z)),[0,1]),m.log(m.mpf(5)/2)) and eq(s.integrate(1/(t+1),(t,1,4)),s.log(R(5,2))))
    ck('数分9-1(5) 难度修订',close(m.nsum(lambda k:1/(k*(k+1)*2**k),[1,m.inf]),1-m.log(2)))
    ck('数分10-1(1) 难度修订',all(s.prod(1-R(1,k*k) for k in range(j+1,2*j+1))==1-R(1,2*(j+1)) for j in range(1,30)) and lim(n/(2*(n+1)),n,s.oo,R(1,2)))
    ck('数分10-1(2) 难度修订',lim((x*s.log(1+x*x)-2*x+2*s.atan(x)-x**3/3)/x**5,x,0,-R(1,10)))
    ck('数分10-1(3) 难度修订',close(m.diff(lambda t:m.sqrt(2)*m.atan((1+m.tan(t/2))/m.sqrt(2)),m.mpf('0.7')),1/(2+m.sin(m.mpf('0.7'))+m.cos(m.mpf('0.7')))))
    ck('数分10-1(4) 难度修订',close(m.quad(lambda t:(m.sin(t)+m.cos(t))/(1+m.sin(2*t)),[0,m.pi/2]),m.sqrt(2)*m.log(1+m.sqrt(2))))
    ck('数分10-1(5) 四次倒数和',eq(s.summation(1/n**4,(n,1,s.oo)),s.pi**4/90))
    assert len(checks)==50
    print('CALCULATION_TOTAL',len(checks))
if __name__=='__main__':check_calculations()
