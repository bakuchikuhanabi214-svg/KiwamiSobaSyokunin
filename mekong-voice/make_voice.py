# セリフ18本を VOICEVOX で音声にし、長さと口の動きを voice.json にまとめる
# 使い方: VV=道具を置いたフォルダ python3 make_voice.py
import os,json,wave,io,subprocess,numpy as np
from voicevox_core.blocking import Onnxruntime,OpenJtalk,Synthesizer,VoiceModelFile
VV=os.environ.get('VV','/tmp/vv')
S=Synthesizer(Onnxruntime.load_once(filename=f'{VV}/ort/voicevox_onnxruntime-linux-x64-1.17.3/lib/libvoicevox_onnxruntime.so.1.17.3'),OpenJtalk(f'{VV}/dic/pyopenjtalk/dictionary'),acceleration_mode='CPU')
for n in(4,10,15):
    with VoiceModelFile.open(f'{VV}/{n}.vvm') as m:S.load_voice_model(m)
# 青山龍星 13ノーマル 84しっとり 85かなしみ ／ 玄野武宏 11ノーマル 40ツンギレ 41悲しみ
# セリフ, 読み(' =アクセント  / =区切り  _ =無声化), 声, 速さ, 高さ, 抑揚
L=[('急いでるんだ。プノンペンまで、30秒で行けるか？',"イソ'イデルンダ、プノンペ'ンマデ、サンジュウビョ'オデ/イケル'カ？",40,1.12,0,1.1),
('任せな。今日の川は速いぞ。',"マカ'セナ、キョ'オノ/カワ'ワ/ハヤ'イゾ",13,.96,-.05,.9),
('……え？',"エ'？",11,1,.02,1.3),
('出すぞ。しっかりつかまれ。',"ダ'スゾ、_シッカ'リ/ツカマレ'",13,1.02,-.04,1),
('今日の川は、機嫌が悪いな。',"キョ'オノ/カワ'ワ、キゲンガ'/ワル'イナ",13,.93,-.05,.85),
('よし、拾った！',"ヨ'シ、ヒロッタ'",13,1.06,-.03,1.2),
('いいぞ、その調子だ！',"イ'イゾ、ソノチョオシダ'",13,1.05,-.03,1.2),
('すまん、ひとり落ちた！',"スマ'ン、ヒト'リ/オ'チタ",13,1.06,-.03,1.2),
('いかだが、バラバラじゃないか……',"イカダガ'、バラバラジャナ'イカ",41,1.03,0,1.15),
('竹なら、また切ってくる。',"タケナ'ラ、マタ'/キ'ッテクル",13,.95,-.05,.85),
('もう、バスで帰る。',"モ'オ、バ'スデ/カ'エル",41,1,0,1),
('……代金は、いらん。',"ダイキンワ'、イラ'ン",13,.9,-.06,.8),
('まだまだ先は長いぞ。',"マ'ダマダ/サキワ'/ナガ'イゾ",11,1.03,0,1.1),
('次は、もっと先まで行く。',"ツギ'ワ、モ'ット/サキマデ'/イク'",13,.95,-.05,.9),
('速すぎて、何も見えなかった……',"ハヤスギ'テ、ナニモ'/ミエ'ナカッタ",41,1.02,0,1.15),
('目は開けとけ。',"メ'ワ/アケトケ'",13,.95,-.05,.85),
('着いた……。生きててよかった……',"ツ'イタ、イ'_キテテ/ヨ'カッタ",41,1,0,1.25),
('プノンペンだ',"プノンペ'ンダ",13,.92,-.05,.9)]
VM={'a':'aa','i':'ee','u':'uu','e':'ee','o':'oo','A':'aa','I':'ee','U':'uu','E':'ee','O':'oo','N':'pp','cl':'','pau':''}
G=lambda o,k:o[k] if isinstance(o,dict) else getattr(o,k)
def P(o,k,v):
    if isinstance(o,dict):o[k]=v
    else:setattr(o,k,v)
os.makedirs('voice',exist_ok=True);os.makedirs('wav',exist_ok=True);meta={}
for i,(t,y,st,sp,pi,it) in enumerate(L,1):
    k=f'{i:02d}';q=S.create_audio_query_from_kana(y,st)
    q.speed_scale=sp;q.pitch_scale=pi;q.intonation_scale=it;q.pre_phoneme_length=.04;q.post_phoneme_length=.12
    ph=q.accent_phrases
    for p in ph:  # 長すぎる間を詰める
        pm=G(p,'pause_mora')
        if pm:P(pm,'vowel_length',min(G(pm,'vowel_length'),.45 if '……。' in t else .28))
    if t=='……え？':P(G(ph[0],'moras')[0],'vowel_length',max(.2,G(G(ph[0],'moras')[0],'vowel_length')))
    q.accent_phrases=ph
    x=wave.open(io.BytesIO(S.synthesis(q,st)));fr=x.getframerate();a=np.frombuffer(x.readframes(x.getnframes()),np.int16).astype(np.float32)/32768
    T=.04;v=[];yomi=''
    for p in q.accent_phrases:
        for m in list(G(p,'moras'))+([G(p,'pause_mora')] if G(p,'pause_mora') else []):
            yomi+=G(m,'text')
            if G(m,'consonant') in('m','p','b','my','py','by'):v.append([round(T/sp,3),'pp'])
            T+=G(m,'consonant_length') or 0;v.append([round(T/sp,3),VM.get(G(m,'vowel'),'')]);T+=G(m,'vowel_length')
    v.append([round(T/sp,3),''])
    e=np.sqrt(np.convolve(a*a,np.ones(2400)/2400,'same'));a*=.17/np.percentile(e,85);a=np.tanh(a*1.1)/1.1  # 音量をそろえる
    if t[-1]=='？':r=np.where(np.sqrt(np.convolve(a*a,np.ones(240)/240,'same'))>.02)[0];v[-1][0]=round(max(v[-1][0],r[-1]/fr),3)  # 語尾の上がり分だけ口を開けておく
    w=wave.open(f'wav/{k}.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(fr);w.writeframes((a.clip(-1,1)*32000).astype(np.int16).tobytes());w.close()
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'wav/{k}.wav','-ac','1','-ar','24000','-b:a','56k',f'voice/{k}.mp3'],check=True)
    meta[t]={'k':k,'d':round(len(a)/fr,3),'v':v};print(k,round(len(a)/fr,2),yomi)
json.dump(meta,open('voice/voice.json','w'),ensure_ascii=False)
