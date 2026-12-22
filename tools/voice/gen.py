import json,re,sys,os,subprocess
sys.path.insert(0,'/home/claude/build')
from vo import *
from pypinyin import lazy_pinyin
import difflib
C=json.load(open('/home/claude/build/corpus.json'))
OV=[('这些树 5 个月了','这些树老了，果越来越少。先存够钱，按「翻种」。翻种以后，第六个月又有果。'),('还有 5 个月贷款','贷款还没还完，每个月要先留钱给银行，剩下的才可以花。'),('也有熟果，不要','另外一块园也有熟果，不要忘记去割！'),
('园没有打理，人家','园没有打理，人家就看不起，砍你的价。如果每个月施肥、按时采果，可以卖到更好的价钱。'),('RM 100 是这块园买价','这个价钱，是你当初买价的好多倍，用这笔钱可以买好几块更大的园！你要留着也可以，可是好机会不是天天有的。'),('每英亩 RM 100，比','这块园，比参考价贵很多。买之前先算一算，再多问几家。'),
('你打了 5 个月的工','你打了这么久的工，一分一毛，存回来一块园。伯伯看了，很感动！'),('这 RM 100 给你当','这笔钱，给你当开工钱。先推芭，种树，施肥，你都会了。'),('你手上有 RM 1,000','你手上有一千块。可以先推芭，也可以先买跑车、先结婚摆酒，想清楚再按哦！'),
('These palms are 5','These palms are getting old and fruit is dropping. Save up and tap Replant. Fruit comes back in month six.'),('You have 5 months of loan','Your loan is not paid off yet. Keep some money for the bank each month before spending.'),('has ripe fruit too','Another plot has ripe fruit too. Don\'t forget it!'),
('when land is not looked','When land is not looked after, buyers look down on it and cut the price. With monthly fertiliser and harvests, it could fetch much more.'),('times what this land cost','That is many times what this land cost, enough to buy several bigger farms! You may keep it, but chances like this don\'t come every day.'),('per acre is far above','That is far above the guide price. Do the sums and compare before you buy.'),
('you worked 5 months','You worked for so long, and saved up for this land, bit by bit. I am so moved!'),('Here is RM 100 to start','This money is for you to start work. Clear, plant, fertilise. You know it all already.')]
def speak(t,lang):
    for k,v in OV:
        if k in t and (lang=='zh')==bool(re.search('[\u4e00-\u9fff]',v)): t=v; break
    t=re.sub(r'^\{n\}[，,]\s*','',t.strip()).replace('叭叭！{n}，','叭叭！').replace('Honk honk! {n}, ','Honk honk! ')
    t=t.replace('{n}','小园主' if lang=='zh' else 'the little planter'); t=re.sub(r'^[：:]\s*','',t)
    t=re.sub(r'[（(][^）)]*[āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ][^）)]*[）)]','',t)
    t=re.sub(r'(?<=\d),(?=\d)','',t)
    if lang=='zh':
        t=t.replace('30 天 × RM 1 = RM 30','三十天，每天一块，就是三十块')
        t=re.sub(r'RM\s*(\d+)',r'\1块',t); t=re.sub(r'(\d+)%',r'百分之\1',t); t=re.sub(r'\s*\+(\d+)',r'加\1',t)
        t=re.sub(r'还(?=银行|钱|不起|清|贷款|？|完)','环',t).replace('来还','来环').replace('没还','没环').replace('没环发生','没还发生').replace('还没环','还没环')
        t=t.replace('A芭','A 芭').replace('B芭','B 芭').replace('C芭','C 芭').replace('AI','A I').replace('Pak Adi','阿迪').replace('……','，').replace('——','，').replace('×','乘')
        t=re.sub(r'[「」“”《》（）()"🏡]','',t); t=re.sub(r'[^\u4e00-\u9fffA-Za-z0-9，。！？、：；\s]','',t)
    else:
        t=re.sub(r'RM\s*(\d+)',r'\1 ringgit',t); t=re.sub(r'(\d+)%',r'\1 percent',t); t=re.sub(r'\+(\d+)',r'plus \1',t).replace('30 days × 1 ringgit = 30 ringgit','30 days, one ringgit a day, makes 30 ringgit').replace('—',',').replace('…',',')
        t=re.sub(r'[🏡"“”「」]','',t)
        from num2words import num2words; t=re.sub(r'\d+',lambda m:num2words(int(m[0])).replace(' and ',' ').replace(',',''),t)
    return re.sub(r'\s+',' ',t).strip()
if __name__=='__main__':
    lang,part=sys.argv[1],int(sys.argv[2]); out='/home/claude/oil-palm-game/snd/vo/'
    t=so.OfflineTts(so.OfflineTtsConfig(rule_fsts=','.join(D+x for x in ('date-zh.fst','number-zh.fst')) if lang=='zh' else '',model=so.OfflineTtsModelConfig(kokoro=so.OfflineTtsKokoroModelConfig(model=D+'model.onnx',voices=D+'voices.bin',tokens=D+'tokens.txt',data_dir=D+'espeak-ng-data',dict_dir=D+'dict',lexicon=D+'lexicon-us-en.txt,'+D+'lexicon-zh.txt'),num_threads=1)))
    ks=[k for k in C if k.startswith(lang)]
    only=sys.argv[3:] 
    for i,k in enumerate(ks):
        if i%2!=part or (only and k not in only): continue
        o=out+k+'.mp3'
        if os.path.exists(o) and not only: continue
        txt=speak(C[k],lang); a=t.generate(txt,sid=49 if lang=='zh' else 26,speed=0.90 if lang=='zh' else 0.94)
        w=f'/tmp/vo/{lang}{part}.wav'; sf.write(w,np.array(a.samples),a.sample_rate); tmp=w+'.mp3'
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',w,'-af',f'rubberband=pitch={0.93 if lang=="zh" else 0.90}:formant=shifted,highpass=f=70,equalizer=f=180:t=q:w=1:g=2.5,equalizer=f=6500:t=q:w=1:g=-2,loudnorm=I=-17:TP=-2:LRA=9,apad=pad_dur=0.15','-ar','24000','-ac','1','-b:a','40k',tmp],check=True)
        x,sr=sf.read(tmp,dtype='float32'); h=hear(tmp)
        n=lambda z:lazy_pinyin(re.sub(r'[^\u4e00-\u9fffA-Za-z0-9]','',z)) if lang=='zh' else re.findall(r"[a-z']+",z.lower())
        q=difflib.SequenceMatcher(None,n(txt),n(h)).ratio(); os.replace(tmp,o)
        print('R',k,round(len(x)/sr,1),round(q,2),txt if q<.9 else '','|',h if q<.9 else '',flush=True)
    print('DONE',flush=True)
