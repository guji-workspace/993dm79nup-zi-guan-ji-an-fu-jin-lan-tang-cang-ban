# 自序：两路对整理本、对原图的复核结论（人眼＝本会话看原图）
import json,difflib
d=json.load(open('zixu_two.json')); order=d['order']; O=d['O']; S=d['S']
# 两路不一致 35 格的看图判定：final=原图上的字；kind=字形(同字异写)/字别(不同字)
J={
'4:3:12':('王','字别'),'4:7:9':('黄','字形'),'4:8:6':('探','字别'),'4:8:9':('隠','字形'),
'5:2:7':('已','字别'),'5:6:5':('隷','字形'),'5:6:7':('隷','字形'),'5:8:1':('𥁞','字形'),'5:8:9':('隷','字形'),
'6:1:7':('𠩄','字形'),'6:4:6':('㕥','字形'),'6:5:8':('沿','字别'),'6:8:7':('𠩄','字形'),
'6:8:9':('寥','字别'),'6:8:10':('?','待审'),'7:1:1':('黙','字形'),'7:4:3':('爲','字形'),
'7:4:12':('已','字别'),'7:5:8':('扵','字形'),'8:1:1':('彚','字形'),'8:1:2':('㕥','字形'),
'8:2:9':('撿','字形'),'8:7:12':('熈','字形'),'9:1:3':('𡸁','字形'),'10:3:4':('兹','字形'),
'11:3:3':('彚','字形'),'11:3:4':('凾','字形'),'11:4:3':('彚','字形'),'12:2:7':('塲','字形'),
'12:3:3':('乎','字别'),'12:3:9':('園','字别'),'12:3:11':('挟','字别'),'12:5:9':('兹','字形'),
'12:7:8':('莾','字形'),'13:1:6':('朢','字形'),
}
dis=[k for k in order if O[k]!=S[k]]; assert len(dis)==35 and all(k.split(':',1)[1] in J for k in dis)
ag=[k for k in order if O[k]==S[k]]
# 一致格对整理本：差异逐条列出（看图结论写在 README）
ref=open('zixu_ref.txt').read(); a=[O[k] or '□' for k in order]
sm=difflib.SequenceMatcher(None,a,list(ref),autojunk=False)
agdiff=[]
for op,i1,i2,j1,j2 in sm.get_opcodes():
    if op=='equal': continue
    for i in range(i1,i2):
        k=order[i]
        if O[k]==S[k]: agdiff.append((k.split(':',1)[1],O[k],ref[j1:j2]))
    if i1==i2: agdiff.append(('(缺格)','',ref[j1:j2]))
rows=[]
for k in order:
    kk=k.split(':',1)[1]
    if O[k]==S[k]: rows.append((k,O[k],S[k],'一致','',''))
    else: f,kind=J[kk]; rows.append((k,O[k],S[k],'不一致',f,kind))
with open('zixu_两路结果.tsv','w') as fo:
    fo.write('格号\tOpus\tSonnet\t两路\t看图定\t差别类型\n')
    for r in rows: fo.write('\t'.join(r)+'\n')
import collections
c=collections.Counter(J[k.split(':',1)[1]][1] for k in dis)
oe=[k for k in dis if J[k.split(':',1)[1]][1]=='字别' and O[k]!=J[k.split(':',1)[1]][0]]
se=[k for k in dis if J[k.split(':',1)[1]][1]=='字别' and S[k]!=J[k.split(':',1)[1]][0]]
print('总',len(order),'一致',len(ag),'不一致',len(dis),dict(c))
print('Opus 字别错',[k.split(':',1)[1] for k in oe]); print('Sonnet 字别错',[k.split(':',1)[1] for k in se])
print('一致格与整理本不同',len(agdiff)); print(agdiff)
