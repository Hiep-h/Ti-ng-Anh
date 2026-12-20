"""Private audio integrity review; does not judge pronunciation or publish files."""
import argparse
import csv
import json
import math
from array import array
from pathlib import Path
import subprocess
import sys
from render_vstep_piper import load_units, outside, sha, need

def inspect_mp3(path):
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))
    streams=meta['streams']
    need(len(streams)==1 and streams[0]['codec_name']=='mp3','Expected one MP3 stream')
    s=streams[0]
    need(s['channels']==1 and int(s['sample_rate'])==22050,'Expected 22.05 kHz mono')
    pcm=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),'-f','s16le','-acodec','pcm_s16le','-'])
    samples=array('h');samples.frombytes(pcm)
    if sys.byteorder!='little':samples.byteswap()
    need(bool(samples),'Empty PCM')
    peak=max(abs(x) for x in samples)
    need(peak>0,'Silent audio')
    clipped=sum(abs(x)>=32760 for x in samples)
    rms=math.sqrt(sum(x*x for x in samples)/len(samples))
    return dict(duration=float(meta['format']['duration']),peak_dbfs=round(20*math.log10(peak/32768),2),
                rms_dbfs=round(20*math.log10(rms/32768),2),clipped_samples=clipped)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--units',type=Path,nargs='+',required=True)
    p.add_argument('--batches',type=Path,nargs='+',required=True)
    p.add_argument('--report',type=Path,required=True)
    p.add_argument('--allow-partial',action='store_true',help='Explicitly accept incomplete audio coverage; missing IDs are reported')
    a=p.parse_args();units={(u['id'],u['source_version']):u for u in load_units(a.units)}
    report=outside(a.report);need(not report.exists(),'New report path required')
    rows=[];seen=set()
    for batch in a.batches:
        batch=outside(batch)
        m=json.loads((batch/'manifest.json').read_text())
        need(m['engine']=='Piper CPU' and m['network_guard']=='linux_seccomp' and m['telemetry_disabled'] is True,'Not guarded Piper output')
        need(m['status']=='generated_preview_not_reviewed','Unexpected manifest status')
        voices=m['voices'];need(voices['male']['model_sha256']!=voices['female']['model_sha256'],'Voice IDs match')
        expected={e['path'] for e in m['entries']}
        need(expected=={p.name for p in batch.glob('*.mp3')},'Manifest/audio file mismatch')
        for e in m['entries']:
            k=(e['id'],e['source_version']);need(k in units and k not in seen,'Unexpected/duplicate audio ID')
            seen.add(k);u=units[k]
            need(e['status']=='generated_preview_not_reviewed' and e['script_sha256']==u['script_sha256'] and e['words']==u['words'] and e['part']==u['part'],'Version/script mismatch')
            filename=f"{e['id']}-v{e['source_version']}.mp3";need(e['path']==filename,'Unsafe filename')
            path=batch/filename
            need(path.is_file() and not path.is_symlink() and path.stat().st_size==e['bytes'] and sha(path)==e['sha256'],'Audio SHA/size mismatch')
            metrics=inspect_mp3(path);wpm=u['words']*60/metrics['duration']
            lo,hi=(135,155) if u['part'] in (1,2) else (145,165)
            need(lo<=wpm<=hi and abs(wpm-e['wpm'])<=.02,'WPM mismatch')
            need(abs(metrics['duration']-e['duration_seconds'])<=.002,'Duration mismatch')
            # A clipped file must stay in review; don't assign ready status.
            need(metrics['clipped_samples']==0,'Near-full-scale clipped samples; inspect and regenerate')
            rows.append(dict(id=e['id'],source_version=e['source_version'],part=e['part'],batch=batch.name,file=filename,
                             script_sha256=e['script_sha256'],audio_sha256=e['sha256'],words=e['words'],
                             duration_seconds=e['duration_seconds'],wpm=e['wpm'],peak_dbfs=metrics['peak_dbfs'],
                             rms_dbfs=metrics['rms_dbfs'],clipped_samples=metrics['clipped_samples'],
                             human_review='pending',notes=''))
    need(rows, "No audio entries verified")
    missing=sorted(set(units)-seen)
    need(a.allow_partial or not missing,'Missing audio units; use --allow-partial only for preview')
    report.parent.mkdir(parents=True,exist_ok=True)
    with report.open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(json.dumps(dict(verified=len(rows),expected=len(units),missing=[x[0] for x in missing],minutes=round(sum(x['duration_seconds'] for x in rows)/60,2),status='technical_pass_human_review_pending')))
if __name__=='__main__':main()
