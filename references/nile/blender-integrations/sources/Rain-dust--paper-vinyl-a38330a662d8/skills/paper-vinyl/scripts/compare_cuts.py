"""Archive a first cut once, or compare the archived inputs with the master."""
import argparse,hashlib,json
from pathlib import Path

def fingerprint(path):
    with path.open("rb") as fp:
        return hashlib.file_digest(fp,"sha256").hexdigest() if hasattr(hashlib,"file_digest") else hash_stream(fp)

def hash_stream(fp):
    h=hashlib.sha256()
    for chunk in iter(lambda:fp.read(1<<20),b""):
        h.update(chunk)
    return h.hexdigest()

def source_hashes(root,files):
    root=root.resolve()
    result={}
    for name in files:
        path=(root/name).resolve()
        result[path.relative_to(root).as_posix()]=fingerprint(path)
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("capture","compare"))
    parser.add_argument("movie",type=Path)
    parser.add_argument("--root",type=Path,required=True)
    parser.add_argument("--list",type=Path,required=True,help="JSON list of input paths relative to root.")
    parser.add_argument("--first",type=Path,required=True,help="Write-once first-cut receipt")
    parser.add_argument("--out",type=Path,help="New comparison report")
    args=parser.parse_args()
    files=json.loads(args.list.read_text(encoding="utf8"))
    if not isinstance(files,list) or not files:
        parser.error("Supply the recording, timeline, scene and render dependencies.")
    sources=source_hashes(args.root,files)
    receipt=dict(movie_sha256=fingerprint(args.movie),inputs=sources)
    if args.mode=="capture":
        with args.first.open("x",encoding="utf8") as fp:json.dump(receipt,fp,indent=2)
        return
    if not args.out:parser.error("Compare requires --out")
    original=json.loads(args.first.read_text(encoding="utf8"))
    changes=[k for k in sorted(original["inputs"].keys()|sources.keys()) if original["inputs"].get(k)!=sources.get(k)]
    report=dict(first_video_sha256=original["movie_sha256"],master_video_sha256=receipt["movie_sha256"],
                same_inputs=not changes,changed=changes)
    with args.out.open("x",encoding="utf8") as fp:json.dump(report,fp,indent=2)
    print("Same artistic inputs" if not changes else "Changed inputs: "+", ".join(changes))

if __name__=="__main__":main()
