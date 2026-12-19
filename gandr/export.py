#!/usr/bin/env python3
"""Validate the selected local cards captures and append compact publication JSON."""
from pathlib import Path
import argparse,datetime,gzip,hashlib,json,math,re,statistics,subprocess
ROOT=Path(__file__).resolve().parents[1]
IDS={'gandr','go-html-template','react'}
def sha(data):return hashlib.sha256(data).hexdigest()
def read(path):return json.loads(path.read_bytes())
def close(a,b):assert math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-9),(a,b)
def pct(xs,p):
    xs=sorted(xs);rank=(len(xs)-1)*p/100;lo=math.floor(rank);hi=math.ceil(rank)
    return xs[lo]+(xs[hi]-xs[lo])*(rank-lo)
def validate_ssr(result,processes):
    assert result['status']=='pass' and result['capture_kind']=='engineering'
    assert [w['id'] for w in result['workloads']]==['cards'] and result['workloads'][0]['cardinality']==32
    assert {r['id'] for r in result['renderers']}==IDS
    assert len(processes)==9
    assert {x['canonical_sha256'] for x in result['parity'].values() for x in x.values()}.__len__()==1
    for id in IDS:
        parity=result['parity'][id]['cards'];assert parity['status']=='pass'
        group=[p for p in processes if p['framework_id']==id]
        assert len(group)==3 and {p['repeat'] for p in group}=={0,1,2}
        for p in group:
            assert p['workload']=='cards' and p['workload_cardinality']==32
            assert p['iterations']==2000 and p['warmup']==200
            assert p['output_bytes']==parity['output_bytes']
            for field in ['min_us','mean_us','p50_us','p95_us','p99_us','max_us']:
                assert isinstance(p[field],(float,int)) and math.isfinite(p[field]) and p[field]>=0
            assert p['min_us']<=p['p50_us']<=p['p95_us']<=p['p99_us']<=p['max_us']
            if id=='gandr':
                xs=p['samples_us'];assert len(xs)==2000 and all(math.isfinite(x) and x>=0 for x in xs)
                for field,value in [('min_us',min(xs)),('max_us',max(xs)),('mean_us',statistics.mean(xs)),('p50_us',pct(xs,50)),('p95_us',pct(xs,95)),('p99_us',pct(xs,99))]:close(p[field],value)
        cell=result['measurements'][id]['cards']
        for field in ['mean_us','p50_us','p95_us','p99_us']:close(cell[field],statistics.median(p[field] for p in group))
        assert cell['independent_processes']==3 and cell['samples_per_process']==2000 and cell['warmups_per_process']==200

def validate_http(result):
    assert result['status']=='pass' and result['captureKind']=='engineering'
    assert {x['id'] for x in result['engines']}==IDS
    assert result['methodology']['repeats']==3 and result['methodology']['durationSeconds']==5
    assert result['methodology']['preRollSeconds']==1 and result['methodology']['closedLoopConcurrency']==64
    assert result['generatorLimitedPhases']==[]
    for engine in result['engines']:
        assert set(engine['workloads'])=={'cards'}
        cell=engine['workloads']['cards'];assert cell['parity']['byteIdenticalToCanonicalDump'] is True
        assert cell['canonicalDump']['sha256']==cell['parity']['sha256']
        phases=cell['phases'];assert len(phases)==6
        assert {(p['mode'],p['repeat']) for p in phases}=={(kind,n) for kind in ['closed','open'] for n in [1,2,3]}
        for p in phases:
            assert p['errorCount']==0 and p['loadGeneratorValid'] is True
            assert p['generator']['busiestWorkerUtilization']<=p['generator']['cpuLimit']
            close(p['completionThroughputRps'],p['steadyStateCompletedResponses']/5)
    ports=[x['port'] for x in result['methodology']['executionSequence']]
    assert len(ports)==18 and all(5575<=p<=5599 for p in ports)

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--gandr-root',type=Path,required=True);parser.add_argument('--apply',action='store_true');args=parser.parse_args()
    ssr=read(ROOT/'gandr/results/cards-rendering.json');http=read(ROOT/'gandr/results/cards-http.json')
    raw_path=ROOT/'benchmarks/rendering/results/local/raw'/ssr['capture_id']/'process-summaries.json.gz'
    raw=gzip.decompress(raw_path.read_bytes());processes=json.loads(raw)
    validate_ssr(ssr,processes);validate_http(http)
    proof=read(ROOT/'gandr/build/parity/proof.json');assert len(proof['checks'])==8
    assert proof['sha256']['gandr']==http['engines'][next(i for i,e in enumerate(http['engines']) if e['id']=='gandr')]['workloads']['cards']['parity']['sha256']
    for name,expected in http['gandrBuild']['files'].items():assert sha(Path(name).read_bytes())==expected,name
    # Recheck the upstream write-once captures and their complete retained source snapshots.
    expression='''import {readFileSync} from 'node:fs';import {verifyRetainedSource} from './tooling/capture/retained-source.mjs';for(const [file,base] of [['gandr/results/cards-rendering.json','benchmarks/rendering/results/local'],['gandr/results/cards-http.json','benchmarks/http/results/local']])verifyRetainedSource(base,JSON.parse(readFileSync(file)));'''
    subprocess.run([str(ROOT/'gandr/.tools/bun-linux-x64/bun'),'-e',expression],cwd=ROOT,check=True)
    rows=[]
    for id in ['gandr','go-html-template','react']:
        render=ssr['measurements'][id]['cards'];engine=next(e for e in http['engines'] if e['id']==id);phases=engine['workloads']['cards']['phases']
        closed=[p for p in phases if p['mode']=='closed'];opened=[p for p in phases if p['mode']=='open']
        rows.append({'id':id,'label':{'gandr':'Gandr','go-html-template':'Go html/template','react':'React'}[id],
            'ssrVersion':ssr['versions'][{'gandr':'Gandr','go-html-template':'Go html/template','react':'React'}[id]],
            'ssrMedianUs':render['p50_us'],'ssrP95Us':render['p95_us'],'responseBytes':render['output_bytes'],
            'httpRuntime':{'gandr':'Native Goose / libuv; Connection: close','go-html-template':'Go 1.27.5 / net/http; GOMAXPROCS=1','react':f"Node {engine['health'].get('runtimeVersion','unknown')} / node:http"}[id],
            'httpRequestsPerSecond':statistics.median(p['completionThroughputRps'] for p in closed),
            'httpCpuMsPerResponse':statistics.median(p['cpu']['cpuMsPerSuccessfulRequest'] for p in closed),
            'httpFixedRateP50Ms':statistics.median(p['latencyMs']['scheduledComplete']['p50'] for p in opened),
            'httpFixedRateP99Ms':statistics.median(p['latencyMs']['scheduledComplete']['p99'] for p in opened)})
    bundle={'rendering.json':(ROOT/'gandr/results/cards-rendering.json').read_bytes(),'http.json':(ROOT/'gandr/results/cards-http.json').read_bytes(),'process-summaries.json':raw,'admission.json':(ROOT/'gandr/build/parity/proof.json').read_bytes()}
    id=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+sha(bundle['rendering.json']+bundle['http.json'])[:8]
    summary={'schema':1,'id':id,'scope':'Local engineering comparison; one fixed 32-card page; not an official upstream full campaign','workload':'cards','cardinality':32,'rows':rows,'ssrProcesses':3,'ssrIterationsPerProcess':2000,'ssrWarmupsPerProcess':200,'httpRepeats':3,'httpDurationSeconds':5,'httpConcurrency':64,'httpFixedRateRps':2000,'parityNormalization':proof['normalization'],'machineContext':'Shared local development machine; no CPU isolation claim. HTTP servers pinned to logical CPU 2.','upstream':{'repository':'https://github.com/Proa-Labs/framework-benchmarks','revision':'9ba5beb6a1d0dcd51ed4dcec3d9be5048bc8012e'},'limitations':['Gandr fixed component topology; normal dynamic strings and props; HTML generated fresh, no cached fixture response.','Gandr hydration bytes retained and charged; browser equivalence ignores only documented numeric markers and pure text wrappers.','Renderer-only React uses Bun; HTTP React uses Node. Do not merge these timing boundaries.','Gandr transport closes each connection, while Go and React can retain HTTP connections.','Data/template preparation excluded from render timer; fresh allocation and serialization included.','Go/React retain per-process summaries; Gandr additionally retains every individual render observation.','Single cards workload is not general SSR/streaming/framework compatibility.']}
    bundle['summary.json']=(json.dumps(summary,indent=2)+'\n').encode()
    manifest={'schema':1,'id':id,'status':'passed','artifacts':{name:{'bytes':len(data),'sha256':sha(data)} for name,data in bundle.items()},'fullArchives':'External independent framework-benchmarks checkout; no sources, executables, caches or traces included','sourceValidation':'Both upstream retained capture/source snapshots verified at export; native compiler/model/transport artifact hashes rechecked','exporterSha256':sha(Path(__file__).read_bytes()),'originalCompressedProcessSummariesSha256':sha(raw_path.read_bytes())}
    bundle['manifest.json']=(json.dumps(manifest,indent=2)+'\n').encode()
    destination=args.gandr_root.resolve()/'results/server-benchmark/runs'/id
    print(json.dumps({'destination':str(destination),'bytes':sum(map(len,bundle.values())),'files':list(bundle),'rows':rows},indent=2))
    if args.apply:
        destination.mkdir(parents=True,exist_ok=False)
        for name,data in bundle.items():
            with (destination/name).open('xb') as file:file.write(data)
        (ROOT/'gandr/build/publication.json').write_text(json.dumps({'directory':str(destination),'manifestSha256':sha(bundle['manifest.json'])},indent=2)+'\n')
if __name__=='__main__':main()
