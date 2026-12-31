"""把项目的版本清单装入固定导演台。默认就地引用媒体，短样片可用 --inline。
python3 scripts/build_director.py 项目/project.json 项目/导演台.html [--inline]
"""
import argparse
import array
import base64
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.parse import quote

TEMPLATE = Path(__file__).resolve().parents[1] / 'assets/director/index.html'
STAGES = ['audio', 'sketch', 'rough', 'final']


def run(*args):
    return subprocess.check_output([str(x) for x in args])


def check(ok, message):
    if not ok:
        raise ValueError(message)


def inline(mime, data):
    return 'data:' + mime + ';base64,' + base64.b64encode(data).decode()


def waveform(file, length):
    pcm = array.array('h', run('ffmpeg', '-v', 'error', '-nostdin', '-i', file,
                               '-map', '0:a:0', '-ac', 1, '-ar', 8000, '-f', 's16le', '-'))
    if sys.byteorder == 'big':
        pcm.byteswap()
    bins = min(16000, math.ceil(length * 100))
    count = min(len(pcm), round(length*8000))
    peak = [max(map(abs, pcm[i*count//bins:(i+1)*count//bins]), default=0)
            for i in range(bins)]
    norm = max(peak) or 1
    return [round(100*x/norm) for x in peak]


def strip(file, length):
    n = min(120, max(12, round(length*2)))
    jpg = run('ffmpeg', '-nostdin', '-v', 'error', '-i', file, '-an', '-vf',
              f'fps=fps={n}/{length}:start_time=0,scale=144:80:force_original_aspect_ratio=decrease,'
              f'pad=144:80:(ow-iw)/2:(oh-ih)/2,tile=12x{math.ceil(n/12)}',
              '-frames:v', 1, '-q:v', 4, '-f', 'image2pipe', '-c:v', 'mjpeg', '-')
    check(jpg, '画面缩略图为空')
    return {'count': n, 'jpg': inline('image/jpeg', jpg)}


def build(src, out, embed, update=False):
    doc = json.loads(src.read_text(encoding='utf-8'))
    root = src.resolve().parent
    signature='<meta name="director-project" content="'+hashlib.sha256(doc['project'].encode()).hexdigest()+'">'
    if update:
        check(out.is_file() and not out.is_symlink(), '请先生成这个项目的导演台')
        with out.open(encoding='utf-8') as prior:
            check(signature in prior.read(1000), '原文件不属于当前导演台项目')

    check(out.suffix.lower() == '.html' and out.resolve()!=TEMPLATE, '另选一个项目 HTML 文件')
    check(doc['project'] and doc['title'] and doc['versions'], '请填写项目名和版本')
    fps = doc['fps']
    check(0 < fps <= 120, '帧率不正确')
    assets, files, ids = {}, {}, set()

    def add(path, kind, length):
        f = (root / path).resolve()
        check(f.is_relative_to(root) and f.is_file(), f'素材应在本项目文件夹内且可读，检查 {path}')
        if f in files:
            key, k, t = files[f]
            check(k == kind and t == length, f'素材类型或时长不一致，检查 {path}')
            return key
        mime = {'.mp4':'video/mp4', '.m4a':'audio/mp4', '.mp3':'audio/mpeg', '.wav':'audio/wav'}.get(f.suffix.lower())
        check(mime and mime.startswith(kind+'/'), f'请用 MP4 视频或 M4A、MP3、WAV 音频，检查 {path}')
        meta=json.loads(run('ffprobe','-v','error','-show_streams','-of','json',f))
        track=next((s for s in meta['streams'] if s['codec_type']==kind),None)
        check(track and abs(float(track['duration'])-length) <= max(.05,1/fps), f'素材时长与时间轴不符，检查 {path}')
        with f.open('rb') as stream:
            key=hashlib.file_digest(stream,'sha256').hexdigest()
        files[f]=(key,kind,length)
        info = strip(f,length) if kind=='video' else {'wave':waveform(f,length)}
        info['src'] = inline(mime,f.read_bytes()) if embed else quote(os.path.relpath(f,out.resolve().parent).replace(os.sep,'/'))
        assets[key]=info
        return key

    for v in doc['versions']:
        check(v['id'] and v['id'] not in ids and v['stage'] in STAGES, '请检查版本编号和阶段')
        ids.add(v['id'])
        d=v['duration']
        check(d>0 and v['label'], '请提供版本名与时长')
        for key in ['sections','shots','lines']:
            rows=v[key]
            stamps=[r['at'] if key=='lines' else r[0] for r in rows]
            check(stamps==sorted(set(stamps)) and all(0<=x<d for x in stamps),f'{key} 的时间点须递增且位于片内')
        check(len({r['id'] for r in v['lines']})==len(v['lines']), '台词编号重复')
        check(bool(v.get('video'))==(v['stage']!='audio'), '试听版仅需音频，其余阶段要提供预览视频')
        if v.get('video'):
            v['video']=add(v['video'],'video',d)
        check('mix' in v['tracks'] and set(v['tracks'])<={'mix','voice','music','amb'}, '请检查混音和分轨名称')
        v['tracks']={k:add(path,'audio',d) for k,path in v['tracks'].items()}
        v['revision']=hashlib.sha256(json.dumps([doc['fps'],v],sort_keys=True).encode()).hexdigest()
    if 'start' in doc:
        check(any(v['id']==doc['start']['id'] and 0<=doc['start']['time']<v['duration'] for v in doc['versions']), '初始定位不在版本内')
    doc['media']=assets
    source=TEMPLATE.read_text(encoding='utf-8')
    token='<script type="application/json" id="project">null</script>'
    check(source.count(token)==1,'检查导演台模板')
    content=json.dumps(doc,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')
    html=source.replace('<head>','<head>'+signature,1).replace(token,token.replace('null',content))
    out.parent.mkdir(parents=True,exist_ok=True)
    if not update:
        with out.open('x', encoding='utf-8') as f:
            f.write(html)
        return
    with tempfile.NamedTemporaryFile('w', dir=out.parent, delete=False, encoding='utf-8') as f:
        f.write(html)
    os.replace(f.name, out)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--inline',action='store_true')
    parser.add_argument('--update',action='store_true',help='刷新同一项目的已有导演台，保留同一网址')
    args=parser.parse_args()
    build(args.manifest,args.output,args.inline,args.update)
