#!/usr/bin/env python3
"""Owner-only CPU Piper rendering. No network calls, no DB writes.
Run --plan to validate input; real rendering requires local, licensed models.
"""
import argparse
import hashlib
import importlib
import importlib.metadata
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import wave
import os
from piper_offline_guard import deny_network

ROOT = Path(__file__).resolve().parents[1]
ROLES = {'woman':'female','maya':'female','ella':'female','nina':'female',
         'man':'male','tom':'male','leo':'male','ben':'male','customer':'female','waiter':'male','clerk':'male'}
RATE = 22050
def need(ok, msg):
    if not ok: raise ValueError(msg)
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1<<20),b''):h.update(chunk)
    return h.hexdigest()
def outside(path):
    p=Path(path).resolve();need(not p.is_relative_to(ROOT),'Private input/output must be outside repo');return p
def split_turns(script):
    # Match known role labels at a line start or after whitespace within a line.
    # Preserve the original script for DB hashes; only the synthesis view is split.
    labels='|'.join(re.escape(x) for x in sorted(ROLES,key=len,reverse=True))
    inline=re.compile(r'(?<!\S)('+labels+r'):\s*',re.I)
    rows=[];role='female'
    for line in script.splitlines():
        line=line.strip()
        if not line:continue
        lead=re.match(r'^([A-Za-z ]{1,20}):\s*',line)
        if lead:need(lead.group(1).casefold() in ROLES,'Unknown speaker; add explicit mapping only after review')
        matches=list(inline.finditer(line))
        cursor=0
        for m in matches:
            fragment=line[cursor:m.start()].strip()
            if fragment:rows.append((role,fragment))
            role=ROLES[m.group(1).casefold()]
            cursor=m.end()
        fragment=line[cursor:].strip()
        if fragment:rows.append((role,fragment))
    need(bool(rows),'No speech')
    return rows
def word_count(turns):
    return sum(len(re.findall(r"\b[\w]+(?:['’-][\w]+)*\b",s)) for _,s in turns)
def load_units(paths):
    result=[];seen=set()
    for path in paths:
        for u in json.loads(outside(path).read_text())['units']:
            if u['skill']!='listening':continue
            uid=u['id'];v=u['version'];part=u['part']
            need(re.fullmatch(r'L[123]-(?:L(?:10|11|12|13|14|19)-)?\d{2}',uid) is not None,'Unexpected unit ID')
            need(type(v) is int and v>=1 and type(part) is int and part in (1,2,3),'Bad metadata')
            need(uid.startswith(f'L{part}-'),'ID/part mismatch')
            need((uid,v) not in seen,'Duplicate ID/version')
            seen.add((uid,v))
            need(u.get('split')=='practice' and u.get('audio_status')=='missing','Only missing practice audio may be rendered')
            turns=split_turns(u['script'])
            result.append(dict(id=uid,source_version=v,part=part,turns=turns,words=word_count(turns),
                               script_sha256=hashlib.sha256(u['script'].encode()).hexdigest()))
    need(result,'No listening units')
    return result
def apply_overrides(units, mapping):
    # Keep script hash and word count tied to original transcript; change synthesis only.
    need(isinstance(mapping,dict) and set(mapping)<={u['id'] for u in units},'Unknown override unit')
    for u in units:
        replacements=mapping.get(u['id'],{})
        if not replacements:continue
        need(isinstance(replacements,dict),'Invalid override map')
        turns=u['turns']
        for word,phonemes in replacements.items():
            need(re.fullmatch(r'[A-Za-z]+',word) is not None and isinstance(phonemes,str)
                 and re.fullmatch(r"[A-Za-zɪʃɑːˈˌæəɛɒʊʌɔɜɡŋθðʒɹ]+",phonemes) is not None,
                 'Invalid raw phoneme override')
            pattern=r'\b'+re.escape(word)+r'\b'
            need(sum(len(re.findall(pattern,t)) for _,t in turns)==1,'Override must match exactly one token')
            turns=[(role,re.sub(pattern,lambda _: '[['+phonemes+']]',t)) for role,t in turns]
        u['turns']=turns
        u['phonetic_overrides']=replacements
        u['synthesis_turns_sha256']=hashlib.sha256(json.dumps(turns,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
    return units

def run(args):
    # Never place transcript in external command args or tool logs.
    subprocess.run(args,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
def render_wav(unit, dest, synth, scale, temp):
    # Normalize to mono PCM; pause between turns, not between final audio and silence.
    frames=[]
    for i,(role,txt) in enumerate(unit['turns']):
        w=temp/f'turn{i}.wav';pcm=temp/f'turn{i}.pcm.wav'
        synth(role,txt,w,scale)
        run(['ffmpeg','-v','error','-y','-i',str(w),'-ar',str(RATE),'-ac','1','-c:a','pcm_s16le',str(pcm)])
        with wave.open(str(pcm),'rb') as f:
            frames.append(f.readframes(f.getnframes()))
    with wave.open(str(dest),'wb') as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(RATE)
        f.writeframes((b'\0\0'*int(RATE*.25)).join(frames))
    with wave.open(str(dest),'rb') as f:return f.getnframes()/f.getframerate()
def render_one(unit,dest,synth,temp):
    lo,hi=(135,155) if unit['part'] in (1,2) else (145,165)
    target=(lo+hi)/2;scale=1.0;w=temp/'whole.wav'
    for _ in range(6):
        duration=render_wav(unit,w,synth,scale,temp)
        need(duration>0,'Empty synthesis')
        wpm=unit['words']*60/duration
        if lo+1<=wpm<=hi-1:break
        scale=max(.5,min(2.0,scale*wpm/target))
    else:raise ValueError(f"{unit['id']}: unable to reach speed range; tune voice manually")
    run(['ffmpeg','-v','error','-y','-i',str(w),'-af','loudnorm=I=-19:TP=-2:LRA=9','-ar',str(RATE),'-ac','1','-b:a','64k',str(dest)])
    run(['ffmpeg','-v','error','-i',str(dest),'-f','null','-'])
    dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(dest)]))
    wpm=unit['words']*60/dur
    need(lo<=wpm<=hi,'Encoded audio outside target WPM; tune again')
    return dict(id=unit['id'],source_version=unit['source_version'],part=unit['part'],script_sha256=unit['script_sha256'],
                words=unit['words'],duration_seconds=round(dur,3),wpm=round(wpm,2),length_scale=round(scale,4),
                path=dest.name,bytes=dest.stat().st_size,sha256=sha(dest),status='generated_preview_not_reviewed')
def load_voice(model, card):
    model=outside(model);card=outside(card)
    cfg=Path(str(model)+'.json')
    need(model.suffix=='.onnx' and model.is_file() and cfg.is_file() and card.is_file(),'Local ONNX, .onnx.json and model card required')
    config=json.loads(cfg.read_text())
    need(config.get('language',{}).get('code','').startswith('en_'),'English model required')
    need(config.get('num_speakers')==1,'Single-speaker model required')
    need(card.read_text().strip(),'Empty model card')
    return model,dict(model=model.name,model_sha256=sha(model),config_sha256=sha(cfg),model_card_sha256=sha(card))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('units',nargs='+',type=Path)
    p.add_argument('--plan',action='store_true')
    p.add_argument('--threads',type=int,default=0,help='Limit ONNX intra-op CPU threads; 0 uses Piper defaults')
    p.add_argument('--output',type=Path)
    p.add_argument('--phonetic-overrides',type=Path,help='Owner-only JSON map unit ID -> exact word -> raw IPA phonemes')
    p.add_argument('--select',nargs='+',help='Optional exact unit IDs for a smaller private batch')
    for role in ('female','male'):
        p.add_argument('--'+role+'-model',type=Path);p.add_argument('--'+role+'-card',type=Path)
    p.add_argument('--licenses-reviewed',action='store_true',help='Owner confirms permission for intended use')
    a=p.parse_args();units=load_units(a.units)
    if a.select:
        chosen=set(a.select)
        need(len(chosen)==len(a.select) and chosen<={u['id'] for u in units},'Unknown/duplicate selected IDs')
        units=[u for u in units if u['id'] in chosen]
    if a.phonetic_overrides:apply_overrides(units,json.loads(outside(a.phonetic_overrides).read_text()))
    if a.plan:
        print(json.dumps({'count':len(units),'ids':[u['id'] for u in units],'status':'plan_only_no_audio'}));return
    need(a.output and a.licenses_reviewed and all(getattr(a,r+'_'+f) for r in ('female','male') for f in ('model','card')),'Output, two local models/cards and license review required')
    out=outside(a.output);need(not out.exists(),'Use a new output directory')
    need(shutil.which('ffmpeg') and shutil.which('ffprobe'),'FFmpeg/ffprobe required')
    models={};metadata={}
    for role in ('female','male'):
        models[role],metadata[role]=load_voice(getattr(a,role+'_model'),getattr(a,role+'_card'))
    need(metadata['male']['model_sha256']!=metadata['female']['model_sha256'],'Two distinct voices required')
    deny_network()
    ort=importlib.import_module('onnxruntime')
    ort.disable_telemetry_events()
    try:api=importlib.import_module('piper_tts')
    except ImportError:
        try:api=importlib.import_module('piper')
        except ImportError:raise SystemExit('Piper not installed; use approved offline environment')
    need(0<=a.threads<=16,'Invalid CPU thread limit')
    if a.threads:
        # Explicit session options avoid oversubscribing CPU on constrained hosts.
        options=ort.SessionOptions()
        options.intra_op_num_threads=a.threads
        options.inter_op_num_threads=1
        voices={r:api.PiperVoice(config=api.PiperConfig.from_dict(json.loads(Path(str(m)+'.json').read_text())),
                               session=ort.InferenceSession(str(m),sess_options=options,providers=['CPUExecutionProvider'])) for r,m in models.items()}
    else:
        voices={r:api.PiperVoice.load(str(m),use_cuda=False) for r,m in models.items()}
    def synth(role,txt,dest,scale):
        if '[[' in txt:
            raw=voices[role].phonemize(txt)
            need(all(ch in voices[role].config.phoneme_id_map for block in re.findall(r'\[\[([^]]+)\]\]',txt) for ch in block), 'Override phoneme unavailable in voice')
            need(bool(raw),'No phonemes after override')
        with wave.open(str(dest),'wb') as f:
            voices[role].synthesize_wav(txt,f,syn_config=api.SynthesisConfig(length_scale=scale))
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.piper-',dir=out.parent) as d:
        stage=Path(d)/'preview';stage.mkdir()
        entries=[]
        for u in units:
            with tempfile.TemporaryDirectory(dir=d) as tmp:
                entry=render_one(u,stage/f"{u['id']}-v{u['source_version']}.mp3",synth,Path(tmp))
                if 'phonetic_overrides' in u:
                    entry.update(phonetic_overrides=u['phonetic_overrides'],synthesis_turns_sha256=u['synthesis_turns_sha256'])
                entries.append(entry)
                print(f"{u['id']}: {entries[-1]['wpm']} wpm (preview, not reviewed)",flush=True)
        (stage/'manifest.json').write_text(json.dumps(dict(engine='Piper CPU',network_guard='linux_seccomp',telemetry_disabled=True,piper_version=importlib.metadata.version('piper-tts'),cpu_threads=a.threads,status='generated_preview_not_reviewed',voices=metadata,entries=entries),indent=2)+'\n')
        os.rename(stage,out)
    print(f'Rendered {len(entries)} private previews; listen before publishing. No DB change.')
if __name__=='__main__':main()
