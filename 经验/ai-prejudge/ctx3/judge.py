import json,sys,os,base64,anthropic,concurrent.futures as cf
client=anthropic.Anthropic(api_key=os.environ["GUJI_ANTHROPIC_API_KEY"])
SCHEMA={"type":"object","properties":{"cells":{"type":"array","items":{"type":"object","properties":{
 "i":{"type":"integer"},"verdict":{"type":"string","enum":["sure","unsure","bad"]},"char":{"type":"string"},"why":{"type":"string"}},
 "required":["i","verdict","char","why"],"additionalProperties":False}}},"required":["cells"],"additionalProperties":False}
PROMPT="""这是清代刻本字书《字貫》（乾隆刻本，大字字头＋双行小注，竖排右起）的原图局部。图里有 {n} 条竖条，顶上蓝色编号 1–{n}；每条里有一个红框，框住一个待认的格子，上下是同一列的前后文。
请结合上下文（字书注文常见「某某切」「音某」「說文」「與某同」「从某」之类）认出每个红框里的字：
- sure：你有把握，char 写这个字（按图上字形写对应的繁体／刻本通行码位，不要改成简体；只用常用 CJK 码位能表示的就用常用码位）；
- unsure：看得出是字但拿不准是哪个，char 写你最可能的字；
- bad：红框里不是一个完整的单字——只有半个字或一两笔、两个字挤在一框、框线／界栏／书名线、空白、圈点符号，或整个字被圆圈方框圈住；char 写空串。
{hint}
每个编号给一条，why 用一句话说依据（不超过 30 字）。宁可 unsure 也不要猜。"""
def one(m,hints):
    out=m['sheet'].replace('.png','.json')
    if os.path.exists(out): return out,'cached'
    data=base64.standard_b64encode(open(m['sheet'],'rb').read()).decode()
    n=len(m['ids'])
    h='、'.join(f"{k+1}号{hints[i]}" for k,i in enumerate(m['ids']) if hints.get(i))
    hint=f"参考（机器或前几轮的读法，可能不对，只作提示）：{h}。" if h else ""
    r=client.beta.messages.create(model="claude-opus-5-5",max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"],fallbacks="default",thinking={"type":"adaptive"},
        output_config={"effort":"high","format":{"type":"json_schema","schema":SCHEMA}},
        messages=[{"role":"user","content":[{"type":"image","source":{"type":"base64","media_type":"image/png","data":data}},
                  {"type":"text","text":PROMPT.format(n=n,hint=hint)}]}])
    if r.stop_reason!="end_turn": raise RuntimeError(r.stop_reason)
    res=json.loads(next(b.text for b in r.content if b.type=="text"))
    json.dump({**m,'res':res['cells']},open(out,'w'),ensure_ascii=False); return out,'ok'
man=json.load(open(sys.argv[1])); hints={}
for l in open(sys.argv[2]):
    d=json.loads(l); hints[d['id']]=d.get('hint') or ''
with cf.ThreadPoolExecutor(6) as ex:
    for f in cf.as_completed([ex.submit(one,m,hints) for m in man]):
        try: print(*f.result(),flush=True)
        except Exception as e: print('ERR',e,flush=True)
