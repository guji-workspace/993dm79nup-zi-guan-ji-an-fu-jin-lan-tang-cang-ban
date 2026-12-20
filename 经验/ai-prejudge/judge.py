import json,sys,os,base64,anthropic,concurrent.futures as cf
client=anthropic.Anthropic(api_key=os.environ["GUJI_ANTHROPIC_API_KEY"])
SCHEMA={"type":"object","properties":{"cells":{"type":"array","items":{"type":"object","properties":{
 "i":{"type":"integer"},"verdict":{"type":"string","enum":["ok","other","unsure","bad"]},"char":{"type":"string"}},
 "required":["i","verdict","char"],"additionalProperties":False}}},"required":["cells"],"additionalProperties":False}
PROMPT="""这是清代刻本字书《字貫》里切出的 {n} 个单字格（每格左下红色编号 1–{n}），字形库猜它们都是「{pre}」。
请逐格判断格子正中那个字：
- ok：就是「{pre}」（同一个字的刻本写法也算 ok；只差异体字码位，如 爲/為、强/強 这类不同码位，算 other 并写出图上字形对应的字）；
- other：清楚地是另一个字，char 写出那个字；
- unsure：看不清或拿不准；
- bad：格子切坏（只有半个字、两个字挤在一格、空白、只有框线／笔画碎片、标点圈点），或者整个字被一个圆圈／方框圈住（圈字不算普通字形）。
如果「{pre}」是生僻字，要逐个部件核对，不要因为大体轮廓像就判 ok；常见字下面多一道横线（书名线、下划线）时按常见字判 other。
宁可 unsure 也不要猜。char 在 ok 时写「{pre}」，unsure/bad 时写空串。每个编号都要给一条。"""
def one(m):
    out=m['sheet'].replace('.png','.json')
    if os.path.exists(out): return out,'cached'
    data=base64.standard_b64encode(open(m['sheet'],'rb').read()).decode()
    n=len(m['ids'])
    r=client.beta.messages.create(model="claude-opus-5-5",max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"],fallbacks="default",thinking={"type":"adaptive"},
        output_config={"effort":"high","format":{"type":"json_schema","schema":SCHEMA}},
        messages=[{"role":"user","content":[{"type":"image","source":{"type":"base64","media_type":"image/png","data":data}},
                  {"type":"text","text":PROMPT.format(n=n,pre=m['pre'])}]}])
    if r.stop_reason!="end_turn": raise RuntimeError(r.stop_reason)
    res=json.loads(next(b.text for b in r.content if b.type=="text"))
    json.dump({**m,'res':res['cells']},open(out,'w'),ensure_ascii=False); return out,'ok'
man=json.load(open(sys.argv[1]))
with cf.ThreadPoolExecutor(6) as ex:
    for f in cf.as_completed([ex.submit(one,m) for m in man]):
        try: print(*f.result(),flush=True)
        except Exception as e: print('ERR',e,flush=True)
