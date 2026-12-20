# 第二轮盲读：不给首选字，让 AI 直接读出每格的字（防「库首选生僻字 AI 顺着说 ok」）
import json,sys,os,base64,anthropic,concurrent.futures as cf
client=anthropic.Anthropic(api_key=os.environ["GUJI_ANTHROPIC_API_KEY"])
SCHEMA={"type":"object","properties":{"cells":{"type":"array","items":{"type":"object","properties":{
 "i":{"type":"integer"},"verdict":{"type":"string","enum":["char","unsure","bad"]},"char":{"type":"string"}},
 "required":["i","verdict","char"],"additionalProperties":False}}},"required":["cells"],"additionalProperties":False}
PROMPT="""这是清代刻本字书《字貫》（乾隆刻本）里切出的 {n} 个单字格（每格左下红色编号 1–{n}）。请逐格读出格子正中那个字：
- char：你认得清，char 写这个字（按图上字形写对应的繁体／刻本通行码位，不要改成简体；生僻字要逐个部件核对）；
- unsure：看不清或拿不准，char 写空串；
- bad：格子切坏（只有半个字或一两笔、两个字挤在一格、空白、框线／书名线、圈点符号），或整个字被圆圈／方框圈住；char 写空串。
这些格子不一定是同一个字，每格单独看。宁可 unsure 也不要猜。每个编号都要给一条。"""
def one(m):
    out=m['sheet'].replace('.png','.json')
    if os.path.exists(out): return out,'cached'
    data=base64.standard_b64encode(open(m['sheet'],'rb').read()).decode()
    n=len(m['ids'])
    r=client.beta.messages.create(model="claude-opus-5-5",max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"],fallbacks="default",thinking={"type":"adaptive"},
        output_config={"effort":"high","format":{"type":"json_schema","schema":SCHEMA}},
        messages=[{"role":"user","content":[{"type":"image","source":{"type":"base64","media_type":"image/png","data":data}},
                  {"type":"text","text":PROMPT.format(n=n)}]}])
    if r.stop_reason!="end_turn": raise RuntimeError(r.stop_reason)
    res=json.loads(next(b.text for b in r.content if b.type=="text"))
    json.dump({**m,'res':res['cells']},open(out,'w'),ensure_ascii=False); return out,'ok'
man=json.load(open(sys.argv[1]))
with cf.ThreadPoolExecutor(8) as ex:
    for f in cf.as_completed([ex.submit(one,m) for m in man]):
        try: print(*f.result(),flush=True)
        except Exception as e: print('ERR',e,flush=True)
