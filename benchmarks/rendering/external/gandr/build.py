#!/usr/bin/env python3
"""Build a normal GSX model plus native Goose adapter; no cached HTML."""
from pathlib import Path
import hashlib,json,os,shutil,subprocess
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
GANDR=Path(os.environ['GANDR_ROOT']).resolve()
OUT=HERE/'build';OUT.mkdir(exist_ok=True)
shutil.copyfile(GANDR/'packages/server/transport.c',OUT/'transport.c')
subprocess.run([str(GANDR/'scripts/gsxc'),str(HERE/'Cards.gsx'),'--namespace','cards_model','--out',str(OUT)],cwd=GANDR,check=True)
subprocess.run([str(GANDR/'scripts/goose'),'build','-O2','-o',str(OUT/'suite_bench'),str(HERE/'suite_bench.goose')],cwd=GANDR,check=True)
inputs=[HERE/'Cards.gsx',HERE/'suite_bench.goose',HERE/'build.py',HERE/'suite_bench.build',HERE/'metrics.c',GANDR/'packages/server/transport.c',OUT/'cards_model.goose',OUT/'suite_bench',GANDR/'build/gsxc',GANDR/'.tools/goose-v2026.6-linux-x64/goose']
(OUT/'provenance.json').write_text(json.dumps({'gandrRoot':str(GANDR),'files':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs if p.is_file()},'flags':['Goose -O2; default optimized native C'],'cachedHtml':False},indent=2)+'\n')
