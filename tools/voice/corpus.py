import subprocess,time,json,re
from playwright.sync_api import sync_playwright
src=open('/home/claude/oil-palm-game/index.html',encoding='utf8').read()
def pairs(pat): return [[a.replace("\\'","'"),b.replace("\\'","'")] for a,b in re.findall(pat,src)]
Q=r"(?:'((?:[^'\\]|\\.)*)'|`([^`]*)`)"
i=src.index('function uncleTips()'); j=src.index('function storyTick()'); tips=src[i:j]
L=[]
for m in re.finditer(r"\b(?:add|m)\("+Q+r",\s*"+Q+r"\)",tips): L.append([m[1] or m[2],m[3] or m[4]])
m=re.search(r"add\(state\.isRain \? "+Q+" : "+Q+r", state\.isRain \? "+Q+" : "+Q,tips)
if m: L+= [[m[1],m[5]],[m[3],m[7]]]
L.append(['伯伯的秘诀：先把钱用在会赚钱的地方，车子和享受慢慢来。','My secret: first put money where it earns more. Cars and fun can wait.'])
# 弹窗里的 👴
for m in re.finditer(r"L2\(\["+Q+r",\s*"+Q+r"\]\)",src):
    z=m[1] or m[2] or ''; e=m[3] or m[4] or ''
    if '👴' in z:
        z=re.split(r'👴\s*伯伯：',z,1); e=re.split(r'👴\s*Uncle: ',e,1)
        if len(z)==2 and len(e)==2: L.append([z[1].split('<br>')[0] if False else z[1],e[1]])
m=re.findall(r"👴 \$\{L2\(\['伯伯：([^']*)', 'Uncle: ((?:[^'\\]|\\.)*)'\]\)",src); L+=[[a,b.replace("\\'","'")] for a,b in m]
def clean(t):
    t=t.replace("\\'","'"); t=re.sub(r"<br\s*/?>"," ",t); t=re.sub(r"<[^>]+>","",t)
    t=re.sub(r"\$\{rmF\([^}]*\)\}","RM 100",t); t=re.sub(r"\$\{plotName\([^}]*\}",("A芭" if re.search("[\u4e00-\u9fff]",t) else "Plot A"),t); t=re.sub(r"\$\{(timesTxt|LOAN|treeAge|state\.loan\.left|DRV)[^}]*\}","5",t); return t
L=[[clean(a),clean(b)] for a,b in L]
HOOK=r"""window.C=()=>{const o=[],g=(a)=>o.push([a[0],a[1]]);
 for(let c=1;c<=6;c++){const h=CHAPTERS[c];h.lines.forEach(g);g(h.done);const d=IDIOMS[c];g([`现在伯伯讲一个成语故事给你听：「${d.word}」。`,`Now let me tell you an idiom story: "${d.word}".`]);g(d.story);g(d.why);if(d.kind)d.kind.lines.forEach(g);
  g([`{n}，伯伯回来啦！以后每一章，伯伯都会来跟你讲故事。我们现在在第 ${c} 章「${h.name[0]}」。`,`{n}, Uncle is back! From now on I will tell you a story in every chapter. We are now in Chapter ${c}: "${h.name[1]}".`]);
  g([`第 ${c} 章「${h.name[0]}」的目标：${h.goals.map(x=>x.t[0]).join('。')}`,`Chapter ${c} "${h.name[1]}" goals: ${h.goals.map(x=>x.t[1]).join('. ')}`]);}
 KID_STORIES.forEach(k=>{g(k.s);g(k.lesson)});g(['：没关系，下次记得哦。',': It\'s OK — remember next time.']);g(['：做得好！',': Well done!']);
 CARDS.filter(c=>c.who==='uncle').forEach(c=>g(c.say));Object.values(ENDINGS).forEach(e=>g(e.say));
 g(['我的心愿……你替我完成了。','My wish… you made it come true.']);g(['没关系，记录每天写好，下次一定行。','It\'s OK. Keep your records every day — next time you\'ll pass.']);g(['这本账本最后一页，我留空了。现在，轮到你写了。','I left the last page of this notebook blank. Now it\'s your turn to write.']);
 const keep=playStory;return o};
 window.K=(l)=>{const q=LANG;const r=l.map(p=>{LANG='zh';const a=vKey(p[0]);LANG='en';return [a,vKey(p[1])]});LANG=q;return r};
 window.FN={playOpening,drvIntro,drvBackStory:drvBackStory.toString(),fin:1,src:[playOpening.toString(),drvIntro.toString(),drvBackStory.toString()]};"""
k=src.rindex('})();'); open('/home/claude/serve/index.html','w',encoding='utf8').write(src[:k]+HOOK+src[k:])
# 开场、破产、东山再起、百万结局：直接从源码拿
def arr(fn,n=2):
    i=src.index(fn); b=src[i:src.index('\n  }\n',i)]
    return [[clean(x[0] or x[1]),clean(x[2] or x[3])] for x in re.findall(r"\["+Q+r",\s*"+Q,b)]
L+=arr('function playOpening()')+arr('function drvIntro()')+arr('function drvBackStory()')
i=src.index("t: tr('百万园主！👑'"); b=src[i:i+2500]; L+=[[clean(x[0] or x[1]),clean(x[2] or x[3])] for x in re.findall(r"\["+Q+r",\s*"+Q,b)]
L+=[['孩子周末没事做，你想怎样带他？','Your child is free this weekend. How will you guide them?'],['你的侄子很爱来园子玩，你想怎样带他？','Your nephew loves visiting the farm. How will you guide him?']]
L=[[a.replace('${d.total}','5'),b.replace('${d.total}','5')] for a,b in L if '${' not in a.replace('${d.total}','') and a not in('road','uncle','seen','farWide')]
srv=subprocess.Popen(['python3','-m','http.server','8125'],cwd='/home/claude/serve',stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL); time.sleep(1)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--no-proxy-server']); g=b.new_page()
    V='/home/claude/vendor/'
    M={'three.min.js':V+'x_three-0.147.0.tgz/package/build/three.min.js','OrbitControls.js':V+'x_three-0.147.0.tgz/package/examples/js/controls/OrbitControls.js'}
    def route(r):
        u=r.request.url
        for n,q in M.items():
            if u.endswith(n): return r.fulfill(path=q,content_type='text/javascript')
        return r.continue_() if '127.0.0.1' in u else r.abort()
    g.route('**/*',route); g.on('pageerror',lambda e:print('ERR',e))
    g.goto('http://127.0.0.1:8125/',wait_until='domcontentloaded'); g.wait_for_timeout(1500)
    L+=g.evaluate('()=>C()'); print('bad',[x for x in L if not (x[0] and x[1])]); L=[x for x in L if x[0] and x[1]]; K=g.evaluate('l=>K(l)',L); b.close()
finally: srv.kill()
seen={};
for t,k in zip(L,K):
    for i in (0,1):
        if k[i] not in seen and re.search(r'[\u4e00-\u9fffA-Za-z]',t[i]): seen[k[i]]=t[i]
json.dump(seen,open('/home/claude/build/corpus.json','w'),ensure_ascii=False,indent=0)
z={k:v for k,v in seen.items() if k[:2]=='zh'}
print(len(z),sum(map(len,z.values())),len(seen)-len(z))
for v in z.values():
    if re.search(r'\d|还|\$|@|[A-Za-z]|（',v): print('*',v)
