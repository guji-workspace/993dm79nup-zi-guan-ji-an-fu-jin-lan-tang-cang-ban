"""自序 699 格补「整理本同字」依据：每格追加一条 AI 级 confirm 事件（同字，payload 加 ref／ref_src／basis_note）。
只出事件与 dry-run 报告；--apply 才写（等 cv#2929 合并、格式定了再用）。"""
import sys,json,re,os,argparse,collections
sys.meta_path=[f for f in sys.meta_path if 'editable' not in repr(f).lower()]
sys.path[:0]=['/home/user/wt-cv','/home/user/wt-mgr']
ap=argparse.ArgumentParser(); ap.add_argument('--apply',action='store_true'); a=ap.parse_args()
from open_guji_cv.steps.seed_admit_pick import variant_partners
from guji_manager.ai_evidence import ai_evidence
from guji_manager._cv import EventLog, EventTarget, make_event
from guji_manager.feedback.levels import provenance
from guji_manager.review_pages.char_review import _review_boxes, RULING_STEP
OLD='A-993dm79nup-zixu798-ai-20261224'; BATCH='A-993dm79nup-zixu699-ref-20261224'
REF_SRC='维基文庫「字貫自序」全文，经 newton.com.tw「字貫」条转载（云端读不到维基文庫）；书仓 经验/bench/vol01-两路预判-1223/自序-对照整理本.txt'
NOTE='整理本同字（逐字对齐，只核到字，核不了字形；整理本把于扵爲等统一成於為，异写字形不能凭它定）；两路看图一致、都不存疑'
nvp=frozenset(frozenset(it["pair"]) for it in json.load(open('nvp.json')).get('pairs',[]) if len(it.get('pair',''))==2)
same=json.load(open('ref_same.json'))
old={}
for l in open('/root/.guji-data/main/993dm79nup/feedback/decisions/vol01.jsonl'):
    d=json.loads(l)
    if d.get('batch')==OLD: old[d['cell_key']]=d['value']
var={k:[c for c in variant_partners(ch) if frozenset((c,ch)) not in nvp] for k,ch in old.items()}
todo=[(k,ch) for k,ch in old.items() if not var[k]]
assert all(same.get(k)==ch for k,ch in todo), '有格整理本不同字'
log=EventLog(); base=log.latest_seq(BATCH)+1
rev=log._rev_gate().rev('vol01'); anchor={"v":1,**({"source_rev":rev} if rev is not None else {})}
boxes,nobox=_review_boxes('vol01',[k for k,_ in todo]); assert not nobox, nobox[:5]
evs=[]
for n,(cid,ch) in enumerate(todo):
    _b,page,col,slot=cid.split(':'); m=re.fullmatch(r"(-?\d+)([ab]{0,2})(?:\.[1-9])?",slot)
    p={"v":"confirm","shape":ch,"source":"char_review",**provenance("ai","claude-ZG","vision"),
       "basis":"vision","ref":same[cid],"ref_src":REF_SRC,"basis_note":NOTE,"supersedes_batch":OLD}
    evs.append(make_event(BATCH,base+n,"confirm",EventTarget(step=RULING_STEP,unit="cell",key=cid,book='vol01',page=int(page),col=int(col),slot=int(m.group(1)),anchor={**anchor,**boxes.get(cid,{})}),p,reviewer="claude-ZG",actor="model"))
# 依据自检：cv#2929 ai_pin_hold 的条件、manager ai_evidence
cvok=sum(1 for e in evs if e.payload.get('ref')==e.payload['shape'])
mg=collections.Counter(ai_evidence(e.payload,e.payload['shape'],BATCH) for e in evs)
print(f"旧批 {len(old)} 格；同义异体 {len(old)-len(todo)} 格不补；补 {len(evs)} 格，批 {BATCH}，seq {base}…{base+len(evs)-1}")
print(f"cv#2929 依据条件（payload.ref==字）满足 {cvok}/{len(evs)}；manager ai_evidence：{dict(mg)}")
with open('events-699.jsonl','w') as o:
    for e in evs: o.write(json.dumps(e.to_dict() if hasattr(e,'to_dict') else e.__dict__,ensure_ascii=False,default=str)+'\n')
json.dump(sorted(k for k in old if var[k]),open('variant99.json','w'),ensure_ascii=False)
if not a.apply: print('dry-run：不写事件、不落库'); sys.exit()
log.append(evs)
