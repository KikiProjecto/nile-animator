#!/usr/bin/env python3
"""Verify the pinned local installation; never downloads or updates."""
import hashlib, json, os, re, subprocess, sys
from pathlib import Path
BASE=Path(__file__).resolve().parent
ROOT=BASE.parent.parent
LIB=BASE/'upstream'
COMMIT='439b98af08b04400f8fd8a8dd19cd773c0c96532'
def run(argv):
 return subprocess.check_output([str(x) for x in argv],text=True,stderr=subprocess.STDOUT).strip()
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
 assert run(['git','-C',LIB,'rev-parse','HEAD'])==COMMIT
 assert not run(['git','-C',LIB,'diff','HEAD','--name-only'])
 rows=json.loads((BASE/'styles.json').read_text())['styles']
 assert len(rows)==99 and len({x['slug'] for x in rows})==99
 for row in rows:
  p=ROOT/row['source']; assert p.is_file() and sha(p)==row['sha256'], str(p)
 assert (ROOT/'.agents/skills/lemo-opuscar/SKILL.md').is_file()
 original=BASE/'skill-package/lemo-opuscar/SKILL.md'
 assert sha(original)==sha(LIB/'plugin/skills/lemo-opuscar/SKILL.md')
 browser=Path('/home/kiki/.cache/ms-playwright/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell')
 assert browser.is_file() and os.access(browser,os.X_OK)
 assert (BASE/'bin/od').resolve()==Path('/usr/bin/od')
 assert run([BASE/'bin/od','--version']).startswith('od (GNU coreutils)')
 env=json.loads(run([LIB/'.venv/bin/python','-c',"import sys,numpy,scipy,soundfile,soxr,PIL,fontTools,json;print(json.dumps({'python':sys.version.split()[0],**{m.__name__:m.__version__ for m in [numpy,scipy,soundfile,soxr,PIL,fontTools]}}))"]))
 node={x:json.loads((LIB/'node_modules'/x/'package.json').read_text())['version'] for x in ['playwright-core','three']}
 report={'status':'passed','commit':COMMIT,'style_count':99,'source_hashes_verified':True,'upstream_tracked_files_unchanged':True,'original_skill_matches':True,'core_python':env,'core_node':node,'node_version':run(['node','-v']),'ffmpeg':run(['ffmpeg','-version']).splitlines()[0],'existing_browser':str(browser),'optional_tiers':'Not installed or certified by this setup','smoke':{}}
 f=BASE/'smoke/core-check.mp4'
 if f.exists():
  probe=json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',f]))
  vs=[s for s in probe['streams'] if s['codec_type']=='video']; au=[s for s in probe['streams'] if s['codec_type']=='audio']
  assert len(vs)==len(au)==1
  assert (vs[0]['width'],vs[0]['height'])==(640,360) and int(vs[0]['nb_frames'])==48
  assert abs(float(vs[0]['duration'])-float(au[0]['duration']))<1/24
  decode=run(['ffmpeg','-xerror','-err_detect','explode','-v','error','-i',f,'-f','null','-'])
  assert not decode, decode
  report['smoke']={'status':'full_decode_passed','purpose':'2-second mesh, deterministic motion, original music/SFX technical test; no narration','frames':48,'duration':float(probe['format']['duration']),'sha256':sha(f),'path':str(f)}
  levels=run(['ffmpeg','-hide_banner','-nostats','-i',f,'-af','ebur128=peak=true','-f','null','-'])
  loud=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',levels)[-1]); peak=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',levels)[-1])
  assert -15<=loud<=-13 and peak<=-1, (loud,peak)
  report['smoke'].update({'integrated_lufs':loud,'true_peak_dbtp':peak,'independent_listening':'not performed'})
 else:
  report['smoke']={'status':'not_run'}
  report['status']='installation_passed_smoke_missing'
 (BASE/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps(report,indent=2))
if __name__=='__main__': main()
