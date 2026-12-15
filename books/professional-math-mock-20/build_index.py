from pathlib import Path
import json,re,sys,csv,collections,hashlib
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root));import verify
qa=json.loads((root/'qa.json').read_text());methods=[l.strip().split('|') for l in (root/'index_methods.txt').read_text().splitlines() if l.strip() and not l.startswith('#')];assert len(methods)==20
chapters=[['实数集与函数','数列极限','函数极限','函数连续性','导数和微分','微分中值定理及应用','实数完备性','不定积分','定积分','定积分应用','反常积分','数项级数','函数列与函数项级数','幂级数','傅里叶级数','多元函数极限与连续','多元函数微分学','隐函数定理及应用','含参量积分','曲线积分','重积分','曲面积分'],['多项式','行列式','线性方程组','矩阵理论','二次型理论','线性空间','线性变换','特征矩阵与标准形','欧氏空间及相关内积空间']]
rows=[]
for ci,c in enumerate(qa['chapters']):
 s=(root/c['file']).read_text();ems=list(re.finditer(r'\\exam\{',s));assert len(ems)==10
 for i,em in enumerate(ems,1):
  offset=em.start();e=s[offset:ems[i].start() if i<10 else len(s)];spec=methods[ci*10+i-1];assert len(spec)==(16 if ci==0 else 12),(ci,i,len(spec));k=0
  for j,m in enumerate(re.finditer(r'\\Q(?=\{)',e),1):
   pos=m.end();a=[];arg_starts=[]
   for _ in range(4):
    while e[pos].isspace():pos+=1
    arg_starts.append(pos+1);v,pos=verify.group(e,pos);a.append(v)
   q=c['exams'][i-1]['questions'][j-1];assert q['topic']==a[1];subitems=q.get('subitems') if ci==0 and j==1 else None
   for sub in subitems or [None]:
    chapter_num,method=spec[k].split(':',1);k+=1;ch=chapters[ci][int(chapter_num)-1]
    if sub:
     mm=re.search(r'\\subcalc\{'+str(sub['number'])+r'\}',a[2]);assert mm
     stem_offset=offset+arg_starts[2]+mm.start();answer_m=list(re.finditer(r'\\step\{5\}',a[3]))[sub['number']-1];answer_offset=offset+arg_starts[3]+answer_m.start()
     id=f'{i}-{j}({sub["number"]})';topic=sub['topic'];points=sub['points'];type_='计算小题';rubric='2+2+1';
    else:
     stem_offset=offset+m.start();answer_offset=offset+arg_starts[3];id=f'{i}-{j}';topic=q['topic'];points=q['points'];type_='证明题' if ci==0 else '综合题';rubric='+'.join(map(str,q['rubric'])); rubric=' + '.join('('+ '+'.join(str(x['points']) for x in g)+')' for g in q['proof_scoring_detail']) if q.get('proof_scoring_detail') else (' + '.join('('+ '+'.join(str(x['points']) for x in g)+')' for g in q['algebra_scoring_detail']) if q.get('algebra_scoring_detail') else rubric)
    rows.append({'科目':c['subject'],'套次':i,'难度层级':c['exams'][i-1]['tier'],'题位':id,'题型':type_,'分值':points,'主章节':ch,'细分考点':topic,'主要方法':method,'分步评分':rubric,'源码':c['file'],'题干行':s.count('\n',0,stem_offset)+1,'解析行':s.count('\n',0,answer_offset)+1})
  assert k==len(spec)
assert len(rows)==280 and len({(r['科目'],r['题位']) for r in rows})==280 and len({r['细分考点'] for r in rows})==280
assert all(sum(r['分值'] for r in rows if r['科目']==c['subject'] and r['套次']==i)==150 for c in qa['chapters'] for i in range(1,11))
name='全书280题考点与解法总索引';out=root/(name+'.csv');
with out.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
md=['# 全书280题考点与解法总索引','', '以第二十一轮现行 LaTeX 源码与 qa.json 为准。数学分析50道计算小题及110道证明题、高等代数120道大题，共280项；首题不重复统计。主章节与主要方法为编辑归类，一个题可能涉及多章；标签互异不等于数学同构已穷尽排除。计算小题采用2+2+1分的具体任务评分；数学分析证明题和高等代数的括号内均为原步骤下细分分值。CSV另附源码定位。','']
for ci,c in enumerate(qa['chapters']):
 md+=['## '+c['subject'],'','|题位|层级|分值|主章节|细分考点|主要方法|评分|','|---|---|---:|---|---|---|---|']
 for r in rows:
  if r['科目']==c['subject']:
   md.append('|'+ '|'.join(str(r[k]).replace('|','\\|') for k in ['题位','难度层级','分值','主章节','细分考点','主要方法','分步评分'])+'|')
 md+=['','### 主章节分布（按主考点，不重复计数）','','|主章节|题目数|','|---|---:|']
 cc=collections.Counter(r['主章节'] for r in rows if r['科目']==c['subject']);md += [f'|{ch}|{cc[ch]}|' for ch in chapters[ci]];md+=['']
(root/(name+'.md')).write_text('\n'.join(md)+'\n')
qa['twentyfirst_review']['index']={'entries':len(rows),'unique_topics':len({r['细分考点'] for r in rows}),'primary_chapter_counts':{c['subject']:dict(collections.Counter(r['主章节'] for r in rows if r['科目']==c['subject'])) for c in qa['chapters']},'csv':out.name,'markdown':name+'.md','source_sha256':{c['file']:hashlib.sha256((root/c['file']).read_bytes()).hexdigest() for c in qa['chapters']}}
(root/'qa.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2)+'\n');print('index',len(rows),qa['twentyfirst_review']['index']['primary_chapter_counts'])
