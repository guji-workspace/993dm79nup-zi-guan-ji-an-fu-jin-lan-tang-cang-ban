import sys,json,os; sys.path.insert(0,'/home/user/zgseg')
book=sys.argv[1]; pages=list(map(int,sys.argv[2:]))
if book=='kx': import kxbook
import run, bs_eval
run.OCR=False
res=[]
for p in pages:
    for name,g in (('旧(粗细)',False),('新(文法)',True)):
        run.GRAMMAR=g; d,out=run.run_page(p)
        r=bs_eval.evaluate(d['im'],out); r.update(book=book,p=p,variant=name); r.pop('ocr',None)
        run.draw(d,out,f'/home/user/zgwork/cmp_{book}_{p}_{"new" if g else "old"}.jpg')
        json.dump(out,open(f'/home/user/zgwork/cmp_{book}_{p}_{"new" if g else "old"}.json','w'),ensure_ascii=False)
        print(json.dumps(r,ensure_ascii=False),flush=True); res.append(r)
json.dump(res,open(f'/home/user/zgwork/cmp_{book}.json','w'),ensure_ascii=False,indent=1)
