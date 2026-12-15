from pathlib import Path
import csv,collections,json,re,itertools,sys,hashlib
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root));import verify
rows=list(csv.DictReader((root/'全书280题考点与解法总索引.csv').open(encoding='utf-8-sig')))
# Independent editorial assignment from topic, core reasoning and reviewed candidate question solutions.
# 1 direct standard application; 2 multi-step standard synthesis; 3 constructive/inverse/critical/sharp non-routine task.
ratings=[
 '11111 22212121111',
 '11111 22122121111',
 '11121 12222221221',
 '11111 11122211221',
 '22222 23233222232',
 '21222 22132223222',
 '22222 32233222212',
 '22222 33233333233',
 '22232 32332233333',
 '22223 32333333333',
 '212221211111',
 '112222211121',
 '122122111211',
 '221221311111',
 '222211222232',
 '212232232312',
 '232223331113',
 '333233333333',
 '233333333333',
 '333333333333',
]
assert [len(x.replace(' ','')) for x in ratings]==[16]*10+[12]*10,[len(x.replace(' ','')) for x in ratings]
labels={1:'B·基础',2:'M·综合',3:'H·较难'}
# ratings grounded in review of complete index; targeted proofs independently examined, not independent psychometric calibration.
result=[];summ=[]
for k,((subject,exam),g) in enumerate(itertools.groupby(rows,key=lambda r:(r['科目'],r['套次']))):
 g=list(g);nums=list(map(int,ratings[k].replace(' ','')));assert len(g)==len(nums)
 bins=collections.Counter();pts=collections.Counter();est=0
 for x,n in zip(g,nums):
  bins[n]+=1;pts[n]+=int(x['分值']);est+=({1:4,2:6,3:8}[n] if x['题型']=='计算小题' else {1:8,2:12,3:16}[n]+(3 if int(x['分值'])==15 else 0))
  result.append({**x,'编辑终评':labels[n]})
 weighted=sum(i*pts[i] for i in (1,2,3))/150
 summ.append({'科目':subject,'套次':int(exam),'层级':g[0]['难度层级'],'基础分':pts[1],'综合分':pts[2],'较难分':pts[3],'加权难度':round(weighted,3),'估计作答分钟':est,'含15分钟审检':est+15})
assert len(result)==280
with (root/'validation/逐题难度终评.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(result[0]));w.writeheader();w.writerows(result)
report=['# 强化卷、冲刺卷综合难度终评','','**性质：编辑级终评。** 依据现行280项索引的题型、分值、具体设问及核心方法逐项归类，重点核读本轮候选题的题干与证明。B：单一教材基本定理或标准计算；M：两种以上常规方法、分类或完整双向论证；H：非例行构造、一般性分类、临界锐性、反例、逆向证明或多层综合。不是实测得分率，也没有统一院校难度标准。','', '难度指数 = （B分值 + 2×M分值 + 3×H分值）/150，范围1至3。时间粗估：计算小题B/M/H为4/6/8分钟，大题为8/12/16分钟，15分大题另加3分钟；加15分钟审题检查。此为压力预警而非实测用时，考生可择题，不能宣称各套均可在180分钟完成。','', '|科目|套次|定位|B分|M分|H分|指数|估计作答分钟|含审检分钟|','|---|---:|---|---:|---:|---:|---:|---:|---:|']
for s in summ:report.append('|'+ '|'.join(str(x) for x in s.values())+'|')
report+=['','## 层级汇总','','|科目|层级|平均指数|平均较难分占比|','|---|---|---:|---:|']
for subject in ['数学分析','高等代数']:
 tiers=[]
 for tier in ['基础','强化','冲刺']:
  t=[s for s in summ if s['科目']==subject and s['层级']==tier];assert t
  mean=sum(s['加权难度'] for s in t)/len(t);tiers.append(mean)
  report.append(f'|{subject}|{tier}|{mean:.3f}|{sum(s["较难分"] for s in t)/len(t)/150:.1%}|')
 assert tiers[0]<tiers[1]<tiers[2],(subject,tiers)
report+=['','## 结论与保留风险','','1. 两科层级平均指数严格递增；同层级套次之间并非逐套严格单调，不为追求单调数值人为改标签。','2. 冲刺卷存在明显的时间压力预警，尤其一般性矩阵证明和连续函数/积分构造；不应把高难卷满分作为180分钟实测要求。建议按目标院校范围选择题目，独立试做并记录完成率；不削减既定12题150分结构。','3. 强化卷保留单定理得分题；冲刺卷保留少量常规计算以考查速度与正确率。欧拉积分、傅里叶平均核、酉空间、奇异值等需结合院校考纲选用。','4. 评级不能代替难度实测或逐题独立专家审校。可复现逐题结果见 validation/逐题难度终评.csv。','']
(root/'reviews/第二十一轮强化冲刺难度终评.md').write_text('\n'.join(report))
# Full source inventory of math environments; source line-level scan, no claim of visual mathematical equivalence proof.
inv=[];math=re.compile(r'(?<!\\)\$(?:[^$]|\\\$)*?(?<!\\)\$|\\\[[\s\S]*?\\\]')
qa=json.loads((root/'qa.json').read_text())
for c in qa['chapters']:
 s=(root/c['file']).read_text();offsets=list(re.finditer(r'\\Q(?=\{)',s))
 for j,m in enumerate(offsets):
  pos=m.end();a=[];starts=[]
  for _ in range(4):
   while s[pos].isspace():pos+=1
   starts.append(pos+1);v,pos=verify.group(s,pos);a.append(v)
  for k,label in [(2,'题干'),(3,'解析及评分')]:
   for z in math.finditer(a[k]):
    f=z[0];line=s.count('\n',0,starts[k]+z.start())+1
    inv.append({'科目':c['subject'],'套次':j//12+1,'题号':j%12+1,'位置':label,'源文件':c['file'],'行号':line,'环境':'行间' if f.startswith(r'\[') else '行内','字符数':len(f),'源码':f})
with (root/'validation/全书数学公式逐项清单.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(inv[0]));w.writeheader();w.writerows(inv)
# Cross-paper candidate identification using topic/method actual index. Deterministic ranking + human reviewed pairs.
def grams(s):
 s=re.sub(r'\s+','',s);return {s[i:i+2] for i in range(len(s)-1)}
candidates=[]
for a,b in itertools.combinations(rows,2):
 if a['科目']!=b['科目'] or a['套次']==b['套次']:continue
 g1,g2=grams(a['主要方法']),grams(b['主要方法']);sim=len(g1&g2)/max(1,len(g1|g2))
 if sim>=.12:candidates.append((sim,a,b))
candidates.sort(key=lambda x:-x[0]);lines=['# 跨套核心解法复核','','以280项现行索引为基础，按同科跨套方法文字的二字片段 Jaccard 相似度自动筛查。阈值0.12；仅是候选线索，不是数学同构判定。另针对题干与证明实际比较以下组。','','|比较题位|结论及处理|','|---|---|','|数分6-2 / 原10-7|尾和修正同一关键构造；10-7已改为凸函数割线界与导函数逼近。|','|数分3-1(2) / 原6-1(2) / 7-1(2)|原6-1(2)本质依赖 sin x−x 的同阶差，已替换为高频振荡尾积分。3-1(2)单纯泰勒与7-1(2)根式有理化结合三角差保留为不同设问。|','|数分3-1(4) / 6-1(4) / 原9-1(4)|原9-1(4)与前两套反正切分部积分接近，已换成指数参数积分换序。保留3-1(4)及6-1(4)为常规分部积分的不同有理积分结构；仍共享分部积分技能。|','|高代2-7 / 7-10 / 原8-9 / 原9-9|8-9升级为任意阶和任意重数的链长公式；9-9改为交换算子族共同不变旗。2-7是由秩反推块，7-10是给定非标准基构造相似矩阵，保留基础与强化任务。|','|高代2-4 / 新9-9|2-4要求可对角化的算子共同特征分解；9-9不要求可对角化，核心是公共特征向量及商空间归纳，非同一证明。|','|数分6-6 / 8-6 / 10-6|均考能量估计，但分别是端点分段核、奇异权临界锐性及二阶边值最优常数；正常柯西不等式复用，保留。|','|高代7-11 / 10-10|共享自伴幂等基础判据；冲刺题额外研究乘积交换、四空间同时分解及秩关系，基础判据不等于综合任务。|','|数分5-3 / 9-9|均为一致逼近，但二项分布权的多项式构造与非负傅里叶平均核的三角逼近不同；保留。|','|数分8-9 / 10-12|均含驻点尺度，但分别振荡分部积分的衰减界、正指数核的高斯夹逼精确极限；保留。|','',f'## 自动筛查候选（共{len(candidates)}组）','','|科目|题位A|题位B|相似度|核心方法A|核心方法B|','|---|---|---|---:|---|---|']
for sim,a,b in candidates:lines.append(f'|{a["科目"]}|{a["题位"]}|{b["题位"]}|{sim:.3f}|{a["主要方法"]}|{b["主要方法"]}|')
lines+=['','限制：不同数学表达可能低相似度但同构；相似度高也可能仅共享定理名。以上是可审计的定向整改与全索引候选筛查，未证明所有数学同构题均已排除。','']
(root/'reviews/第二十一轮跨套核心解法复核.md').write_text('\n'.join(lines))
qa['twentyfirst_review'].update(difficulty_ratings=280,difficulty_summary=summ,formula_inventory={'total':len(inv),'inline':sum(r['环境']=='行内' for r in inv),'display':sum(r['环境']=='行间' for r in inv),'csv':'validation/全书数学公式逐项清单.csv'},similarity_candidates=len(candidates),numeric_checks=220,scoring_tasks=sum(len(g) for c in qa['chapters'] for e in c['exams'] for q in e['questions'] for g in q.get('proof_scoring_detail',q.get('algebra_scoring_detail',[])))+150)
(root/'qa.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2)+'\n');print('FORMULAS',len(inv),'CANDIDATES',len(candidates));print('\n'.join(report[8:]))
