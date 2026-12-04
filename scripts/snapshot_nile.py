#!/usr/bin/env python3
"""Snapshot a Nile workspace into a portable reference library, without git or installers."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import re
from datetime import datetime, timezone

SKIP_DIRS = {'.git', 'node_modules', '.venv', 'venv', 'envs', '__pycache__', '.pytest_cache', '.mypy_cache', '.ruff_cache', 'uv-cache', 'models', 'huggingface', 'temp_audio', 'tmp', 'cache', 'work', 'delivery-attachments', 'delivery-20261125-final-review', 'renders', 'smoke', '.openbot', '.next', 'target'}
SKIP_SUFFIXES = {'.pyc', '.pyo', '.pt', '.pth', '.onnx', '.safetensors', '.gguf', '.ckpt', '.log', '.pid', '.lockfile', '.ecproj'}
SKIP_NAMES = {'.DS_Store', 'Thumbs.db', '.env', '.env.local', '.env.production', 'state.json', 'service-state.json', 'service.json', 'session.json', 'cookies.json', '.npmrc', '.pypirc', 'id_rsa', 'id_ed25519', '.service.lock'}
TOP_DOCS = ['ANIMATOR_WORKFLOW.md', 'ANIMATOR_SKILLS.md', 'ANIMATOR_SKILLS_STATUS.md', 'ANIMATION_STYLES.md', 'DUMBLE_2_5D_MOTION_STUDIO.md', 'EFFECTCRAFT_HELPER.md', 'KOKORO_VOICE_WORKFLOW.md', 'LEMO_OPUSCAR.md', 'STICKMAN_VIDEO_DIRECTOR.md', 'VIDEO_REFERENCE_LIBRARY.md', 'animation-skill-imports.json', 'animation-styles.json', 'animator-skills.json', 'skills-lock.json', 'CREATIVE_EFFECTS.md', 'BLENDER_WORKFLOW.md']

def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024), b''):h.update(chunk)
 return h.hexdigest()

def build(source, output, include_study_media=False):
 output_root=output.resolve()
 if output.is_symlink() or any(p.is_symlink() for p in output.rglob('*')):
  raise ValueError('Snapshot destination contains a symlink; preserving it')
 records=[]; omitted=[]; origins={}; queue=[]; cycles=[]; path_renames=[]
 pinned_base=(source/'blender-integrations/sources').resolve()
 pinned_files={}; pinned_dirs={pinned_base}
 blender_registry=source/'blender-integrations/registry.json'
 if blender_registry.is_file():
  for item in json.loads(blender_registry.read_text())['sources']:
   if not item.get('bundled'):continue
   root=(source/'blender-integrations'/item['path']).resolve()
   if not root.is_relative_to(pinned_base):raise ValueError('Pinned Blender source escapes its library')
   manifest=root/'SNAPSHOT.json'
   if digest(manifest)!=item['snapshot_sha256']:raise ValueError('Pinned Blender source manifest changed')
   rows=json.loads(manifest.read_text())['files']
   pinned_files[manifest]={'sha256':item['snapshot_sha256']}
   for row in rows:
    member=(root/row['path']).resolve()
    if not member.is_relative_to(root):raise ValueError('Pinned Blender member escapes its source')
    pinned_files[member]=row
   for member in [manifest]+[(root/row['path']).resolve() for row in rows]:
    for parent in member.parents:
     if not parent.is_relative_to(pinned_base):break
     pinned_dirs.add(parent)
 asset_exclusions=[]
 effects_registry=source/'creative-effects/registry.json'
 if effects_registry.is_file():
  for item in json.loads(effects_registry.read_text())['portable_asset_exclusions']:
   relative=Path(item['source'])
   if relative.is_absolute() or '..' in relative.parts:raise ValueError('Unsafe creative-effects exclusion path')
   asset_exclusions.append(((source/'creative-effects'/relative).resolve(),item['reason']))
 def add(src,dst,group):
  src=Path(src)
  if src.exists():queue.append((src,output/dst,group,()))
  else:omitted.append({'source':str(src),'destination':Path(dst).as_posix(),'reason':'source absent'})
 for name in TOP_DOCS:add(source/name,Path('references/nile')/name,'nile-workflow')
 for name,dest in [('AGENTS.md','NILE_AGENT_INSTRUCTIONS.md'),('CLAUDE.md','NILE_CLAUDE_INSTRUCTIONS.md')]:
  add(source/name,Path('references/nile')/dest,'captured-instructions-as-reference-data')
 for name in ['creative-direction','scripts','skill-bundles','voice-bank/kokoro-characters-v1','cartoon-shorts-lab','tools/kokoro-runtime','tools/kokoro-fastapi','tools/lemo-opuscar','creative-effects','blender-integrations']:
  add(source/name,Path('references/nile')/name,'nile-helper')
 # Only the reviewed upstream snapshots are copied from the private archive.
 add(source/'.openbot-memory/creative-direction-20261202/upstream','references/nile/.openbot-memory/creative-direction-20261202/upstream','pinned-documentation')
 add(source/'historical-what-if-s01-20261203/VIDEOS-06-10-WORKFLOW.md','references/nile/case-studies/VIDEOS-06-10-WORKFLOW.md','scoped-case-study')
 add(source/'historical-what-if-s01-20261203/full60-r2/WORKFLOW.md','references/nile/case-studies/FULL60-R2-WORKFLOW.md','scoped-case-study')
 add(source/'references','references/nile/references','user-supplied-study-reference')
 for p in sorted((source/'.agents/skills').iterdir()):
  if p.is_dir():add(p,Path('references/nile/.agents/skills')/p.name,'skill')
 shared=source.parent.parent/'Shared'
 for name in ['animation-skill-management','media-library']:
  add(shared/name,Path('references/shared')/name,'shared-reference')
 # Preserve upstream licence files outside a selected nested skill folder.
 for p in sorted((source/'.agents/skills').iterdir()):
  if not p.is_dir():continue
  resolved=p.resolve(); parent=resolved
  for _ in range(7):
   for license_file in parent.glob('*'):
    if license_file.is_file() and (license_file.name.upper().startswith(('LICENSE','LICENCE','COPYING','NOTICE')) or license_file.name=='REUSE.toml'):
     add(license_file,Path('references/licenses')/p.name/str(_)/license_file.name,'upstream-license')
   if parent==Path.home() or parent==parent.parent:break
   parent=parent.parent
 while queue:
  src,dst,group,ancestors=queue.pop()
  if src.absolute().is_relative_to(pinned_base) and src.is_symlink():
   raise ValueError('Pinned Blender source symlinks are not allowed')
  if dst.is_symlink() or not dst.resolve().is_relative_to(output_root):
   raise ValueError('Snapshot destination escapes its output root')
  try:resolved=src.resolve(strict=True)
  except (OSError,RuntimeError):
   omitted.append({'source':str(src),'reason':'unresolvable symlink'});continue
  if resolved.is_dir():
   if resolved in ancestors:cycles.append(str(src));continue
   pinned_directory=resolved.is_relative_to(pinned_base) and resolved in pinned_dirs
   if resolved.is_relative_to(pinned_base) and not pinned_directory:
    omitted.append({'source':str(src),'destination':dst.relative_to(output).as_posix(),'reason':'not in reviewed Blender source manifest'});continue
   if (src.name in SKIP_DIRS and not (pinned_directory and src.name in {'models','work','smoke'})) or src.name.startswith('.env'):
    if dst.exists() or dst.is_symlink():raise ValueError(f'Excluded destination already exists; review it before refreshing: {dst}')
    omitted.append({'source':str(src),'destination':dst.relative_to(output).as_posix(),'reason':'runtime, dependency, cache, build, or private configuration directory'});continue
   dst.mkdir(parents=True,exist_ok=True)
   mapped_names=set()
   for p in sorted(src.iterdir(),reverse=True):
    name=p.name.replace('|','%7C')
    if name in {'.gitattributes','.gitignore'}:name += '.reference'
    if p.name=='.env.example' and p.resolve() in pinned_files:name += '.reference'
    if name in mapped_names:raise ValueError(f'Portable filename collision: {src/name}')
    mapped_names.add(name)
    if name!=p.name:
     mapped=dst/name
     reason='Captured repository rules/template kept inert for portable byte-preserving publication' if p.name in {'.gitattributes','.gitignore','.env.example'} else 'Windows-incompatible pipe encoded as %7C'
     path_renames.append({'source':str(p.resolve()),'path':mapped.relative_to(output).as_posix(),'reason':reason})
     origins.setdefault(str(p.resolve()),mapped.relative_to(output).as_posix())
    queue.append((p,dst/name,group,ancestors+(resolved,)))
   continue
  if not resolved.is_file():continue
  if resolved.is_relative_to(pinned_base) and resolved not in pinned_files:
   omitted.append({'source':str(resolved),'destination':dst.relative_to(output).as_posix(),'reason':'not in reviewed Blender source manifest'});continue
  pinned_template=src.name=='.env.example' and resolved in pinned_files
  if resolved in pinned_files and digest(resolved)!=pinned_files[resolved]['sha256']:raise ValueError('Pinned Blender source bytes changed: '+str(src))
  reason=None
  for excluded,explanation in asset_exclusions:
   if resolved==excluded or excluded in resolved.parents:reason='asset rights exclusion: '+explanation
  if src.name=='browser-check.bundle.js' and src.parent==source/'creative-effects/runtime':reason='generated dependency bundle; rebuild from the supplied original test source'
  if src.name in SKIP_NAMES or (src.name.startswith('.env.') and not pinned_template) or src.suffix.lower() in SKIP_SUFFIXES:reason='secret/configuration, process state, compiled cache, or model weight'
  if re.fullmatch(r'[0-9a-f]{64}\.lock', src.name):reason='local narration process lock'
  # No native binaries or generated archives belong in a cross-platform agent skill.
  if src.suffix.lower() in {'.zip','.tar','.gz','.xz','.7z','.so','.dylib','.dll','.exe','.appimage','.bin'}:reason='binary runtime, archive, or downloaded dependency; reproduce from installation guides'
  with resolved.open('rb') as header_file:
   magic=header_file.read(4)
  if magic.startswith((b'\x7fELF', b'MZ')) or magic in {b'\xcf\xfa\xed\xfe', b'\xfe\xed\xfa\xcf', b'\xca\xfe\xba\xbe', b'\xca\xfe\xba\xbf'}:
   reason='native executable runtime; reproduce from installation guides'
  media=src.suffix.lower() in {'.mp4','.mov','.webm','.mkv','.mp3','.wav','.flac','.ogg','.m4a','.aac','.gif'}
  if media and not include_study_media:reason='study/demo/stock media is not redistributed in the source package; see source location and hash'
  if reason:
   if dst.exists() or dst.is_symlink():raise ValueError(f'Excluded destination already exists; review it before refreshing: {dst}')
   item={'source':str(resolved),'destination':dst.relative_to(output).as_posix(),'reason':reason,'bytes':resolved.stat().st_size}
   if media or reason.startswith('asset rights exclusion:'):item['sha256']=digest(resolved)
   omitted.append(item);continue
  dst.parent.mkdir(parents=True,exist_ok=True)
  shutil.copyfile(resolved,dst)
  dst.chmod(0o755 if os.access(resolved,os.X_OK) else 0o644)
  records.append({'path':dst.relative_to(output).as_posix(),'source':str(resolved),'sha256':digest(dst),'bytes':dst.stat().st_size,'group':group})
  origins.setdefault(str(resolved),dst.relative_to(output).as_posix())
 skills=[]
 old=json.loads((source/'animator-skills.json').read_text())
 indexed={x['slug']:x for x in old['skills']}
 for p in sorted((source/'.agents/skills').iterdir()):
  if not p.is_dir():continue
  target=output/'references/nile/.agents/skills'/p.name/'SKILL.md'
  item=indexed.get(p.name,{})
  skills.append({'slug':p.name,'path':target.relative_to(output).as_posix(),'source':str((p/'SKILL.md').resolve()),'sha256':digest(target),'category':item.get('category','Additional current Nile skill'),'description':item.get('description','Read the bundled entrypoint.'),'access':item.get('access','Guidance available; runtime requires project preflight')})
 stamp=datetime.now(timezone.utc).isoformat()
 for name,data in [('source-files.json',{'schema_version':1,'captured_at':stamp,'source_workspace':str(source),'files':sorted(records,key=lambda x:x['path']),'cycles':cycles,'path_renames':path_renames}),('external-files.json',{'schema_version':1,'captured_at':stamp,'excluded':omitted,'policy':'No secrets, private chat/history, virtual environments, installed dependencies, weights, or process state. Media optional and not licensed by Nile.'}),('skills.json',{'schema_version':1,'captured_at':stamp,'named_entries':len(skills),'distinct_sources':len({x['source'] for x in skills}),'skills':skills}),('origin-map.json',origins)]:
  (output/'manifests'/name).write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
 print(json.dumps({'files':len(records),'bytes':sum(x['bytes'] for x in records),'skills':len(skills),'excluded_entries':len(omitted),'cycles':cycles}))

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
 p.add_argument('--include-study-media',action='store_true',help='Private study only: include media already present; no rights granted')
 a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True);(a.output/'manifests').mkdir(exist_ok=True)
 build(a.source.resolve(),a.output.resolve(),a.include_study_media)
