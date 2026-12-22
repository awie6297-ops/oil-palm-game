import sherpa_onnx as so, soundfile as sf, subprocess, os, sys, numpy as np, glob
D='/home/claude/vendor/kokoro-multi-lang-v1_0/'
def mk(lang): return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=so.OfflineTtsKokoroModelConfig(model=D+'model.onnx',voices=D+'voices.bin',tokens=D+'tokens.txt',data_dir=D+'espeak-ng-data',dict_dir=D+'dict',lexicon=D+'lexicon-us-en.txt,'+D+'lexicon-zh.txt'),num_threads=2)))
S=glob.glob('/home/claude/vendor/sherpa-onnx-sense*/')[0]
asr=so.OfflineRecognizer.from_sense_voice(model=(glob.glob(S+'model.int8.onnx')+glob.glob(S+'model.onnx'))[0],tokens=S+'tokens.txt',use_itn=True,num_threads=2)
def hear(f):
    a,sr=sf.read(f,dtype='float32'); s=asr.create_stream(); s.accept_waveform(sr,a); asr.decode_stream(s); return s.result.text
def f0(a,sr):
    o=[]; n=int(sr*.04)
    for i in range(0,len(a)-2*n,n):
        x=a[i:i+2*n]; 
        if np.abs(x).max()<.05: continue
        c=np.correlate(x,x,'full')[len(x)-1:]; lo,hi=int(sr/320),int(sr/60); k=lo+c[lo:hi].argmax()
        if c[k]>.5*c[0]: o.append(sr/k)
    return round(float(np.median(o)),0) if o else 0
VO={'zh':{
'bank':'孩子，借钱以前要先算一算：每个月赚的，够不够环？没有果的那几个月，拿什么来环？这次记住了，下次就不会再跌倒。',
'b0':'来，坐在伯伯身边。人生就是这样，没有人一路都是一帆风顺的。有晴天，就会有下雨天。',
'b1':'你看那棵油棕，大风把它吹弯了，可是根还在，明年一样长出新叶。人也是这样，心不倒，就没有输。',
'b2':'跌倒不丢脸。跌倒了肯站起来的人，才是最勇敢的人。',
'b3':'不过，伯伯要你记住一句话：游戏输了，可以重来。人生只有一次，每一步都要想清楚，一步一步，慢慢走稳。',
'b4':'来，擦干眼泪。从今天起，用自己的双手，一分一毛赚回来。伯伯陪你。',
'c0':'你打了这么久的工，一分一毛，存回来一块园。伯伯看了，很感动！',
'c1':'这笔钱，给你当开工钱。先推芭，种树，施肥，你都会了。',
'c2':'吃过苦的人，更懂得珍惜。借钱不是坏事，可是要算清楚才借。去吧，小园主，你回来了！'},
'en':{
'bank':'Child, before you borrow, do the sums. Does your monthly income cover it? How will you pay in the months with no fruit? Remember this, and you won\'t fall the same way again.',
'b0':'Come and sit with me. Life is like this: nobody sails smoothly all the way. There are sunny days, and there are rainy days.',
'b1':'Look at that palm. The storm bent it, but its roots are still there, and next year it will grow new leaves. People are the same: while your heart stands, you have not lost.',
'b2':'Falling is nothing to be ashamed of. The bravest people are the ones who get back up.',
'b3':'But remember this: a game can be started again. Life comes only once, so think carefully, and take each step steadily.',
'b4':'Come, dry your tears. From today, earn it back with your own two hands, little by little. I am with you.',
'c0':'You worked for so long, and saved up for this land, bit by bit. I am so moved!',
'c1':'This money is for you to start work. Clear, plant, fertilise. You know it all already.',
'c2':'Those who have known hardship treasure what they have. Borrowing isn\'t bad, but do the sums first. Go on, little planter. You\'re back!'}}
if __name__=='__main__':
    t=mk('zh'); os.makedirs('/tmp/vo',exist_ok=True); print('speakers',t.num_speakers)
    for lang,sids in (('zh',[49,50,51,52]),('en',[16,14,26,24])):
        for sid in sids:
            a=t.generate(VO[lang]['b0'],sid=sid,speed=0.88); x=np.array(a.samples); f=f'/tmp/vo/{lang}{sid}.wav'; sf.write(f,x,a.sample_rate)
            print(lang,sid,'f0',f0(x,a.sample_rate),'sec',round(len(x)/a.sample_rate,1),hear(f))
