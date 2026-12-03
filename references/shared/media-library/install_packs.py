#!/usr/bin/env python3
"""Fetch reviewed official CC0 audio packs; never execute archive contents."""
import hashlib
import http.cookiejar
import io
import json
import os
from pathlib import Path
import re
import sys
import urllib.request
import uuid
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from media_assets import ROOT, digest, probe, write

PACKS = ['music-jingles', 'interface-sounds', 'impact-sounds', 'digital-audio']
MUSIC = [
    ('happy-adventure', 'TinyWorlds', 'https://opengameart.org/content/happy-adventure-loop',
     'https://opengameart.org/sites/default/files/happy_adveture.mp3'),
    ('8bit-battle', 'Wolfgang_', 'https://opengameart.org/content/8-bit-battle-loop',
     'https://opengameart.org/sites/default/files/8BitBattleLoop_0.ogg'),
]


def get(opener, url, referer=None, limit=20_000_000):
    headers = {'User-Agent': 'Mozilla/5.0'}
    if referer:
        headers.update({'Referer': referer, 'Accept': 'application/json'})
    with opener.open(urllib.request.Request(url, headers=headers), timeout=45) as response:
        data = response.read(limit+1)
        if len(data) > limit:
            raise ValueError('Reviewed download size limit exceeded')
        return data


def publish_download(target, data, zipped=False):
    if zipped:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            if archive.testzip() is not None:
                raise ValueError('Corrupt download archive')
    temp = target.with_name(target.name+'.'+uuid.uuid4().hex+'.partial')
    try:
        temp.write_bytes(data)
        os.link(temp, target)
    finally:
        temp.unlink(missing_ok=True)


def main():
    opener = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    (ROOT/'downloads').mkdir(exist_ok=True)
    (ROOT/'licenses').mkdir(exist_ok=True)
    assets = json.loads((ROOT/'originals.json').read_text())
    sources = []
    for slug in PACKS:
        page = 'https://kenney.nl/assets/'+slug
        archive = ROOT/'downloads'/f'kenney_{slug}.zip'
        snapshot = ROOT/'licenses'/f'kenney-{slug}-page.html'
        if archive.exists() and snapshot.exists():
            html = snapshot.read_bytes()
        else:
            html = get(opener, page)
            if b'CC0' not in html:
                raise ValueError('CC0 page evidence missing')
            snapshot.write_bytes(html)
        download_id = re.search(rb'data-download-id=[\"\']([^\"\']+)', html).group(1).decode()
        resolver = 'https://kenney.nl/download-link/'+download_id
        if not archive.exists():
            # Session and Referer are the site's ordinary public download flow.
            get(opener, page)
            url = json.loads(get(opener, resolver, page))['url']
            data = get(opener, url, page)
            publish_download(archive, data, zipped=True)
        with zipfile.ZipFile(archive) as pack:
            licenses = [n for n in pack.namelist() if n.lower().endswith('license.txt')]
            license_text = pack.read(licenses[0]).decode('utf-8-sig')
            if 'CC0' not in license_text or 'commercial' not in license_text:
                raise ValueError('Archive license not verified as commercial CC0')
            license_path = ROOT/'licenses'/f'kenney-{slug}-LICENSE.txt'
            license_path.write_text(license_text)
            for info in pack.infolist():
                if not info.filename.startswith('Audio/') or Path(info.filename).suffix.lower() not in ('.ogg','.wav','.mp3'):
                    continue
                if info.file_size > 10_000_000:
                    raise ValueError('Unexpected audio member size')
                name = re.sub('[^a-z0-9]+','-',str(Path(info.filename).with_suffix('')).lower()).strip('-')
                asset_id = 'kenney-'+slug+'-'+name
                kind = 'music' if slug == 'music-jingles' else 'sfx'
                target = ROOT/'assets'/kind/(asset_id+Path(info.filename).suffix.lower())
                target.parent.mkdir(parents=True,exist_ok=True)
                data = pack.read(info)
                if target.exists():
                    if digest(target) != hashlib.sha256(data).hexdigest():
                        raise ValueError('Preserve changed asset; install a new library version')
                else:
                    publish_download(target, data)
                media = probe(target)
                if not media['audio'] or media['video']:
                    raise ValueError('Unexpected non-audio resource')
                assets.append({'id':asset_id,'kind':kind,'path':str(target.relative_to(ROOT)),
                               'duration':media['duration'],'sha256':digest(target),
                               'author':'Kenney Vleugels (Kenney.nl)','license':'CC0-1.0',
                               'license_file':str(license_path.relative_to(ROOT)),
                               'source':page,'tags':[slug,Path(info.filename).stem,'jingle' if kind=='music' else 'sound-effect']})
        sources.append({'page':page,'resolver':resolver,'archive':str(archive.relative_to(ROOT)),
                        'sha256':digest(archive),'license':'CC0-1.0'})
    for name,author,page,url in MUSIC:
        snapshot=ROOT/'licenses'/f'oga-{name}-page.html'
        if not snapshot.exists(): snapshot.write_bytes(get(opener,page))
        if b'CC0' not in snapshot.read_bytes():raise ValueError('Music CC0 evidence missing')
        target=ROOT/'assets/music'/('oga-'+name+Path(url).suffix)
        if not target.exists():
            data = get(opener,url)
            publish_download(target, data)
        media=probe(target)
        assets.append({'id':'oga-'+name,'kind':'music','path':str(target.relative_to(ROOT)),
                       'duration':media['duration'],'sha256':digest(target),'author':author,
                       'license':'CC0-1.0','license_file':str(snapshot.relative_to(ROOT)),
                       'source':page,'download':url,'tags':[name,'music','loop','game'],
                       'note':'Check loop seam; MP3/OGG encoder padding can be audible.'})
        sources.append({'page':page,'download':url,'sha256':digest(target),'license':'CC0-1.0'})
    write(ROOT/'sources.json',{'checked':'2026-11-25','sources':sources})
    write(ROOT/'manifest.json',{'schema':1,'assets':assets})
    print(json.dumps({'assets':len(assets),'by_kind':{k:sum(a['kind']==k for a in assets)
                                                   for k in ['music','sfx','meme','transition']}}))


if __name__=='__main__':main()
