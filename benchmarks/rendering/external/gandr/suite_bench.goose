import std;
import os;
import cards_model from "./build";

fn argument(name: const u8[:], fallback: const u8[:]) -> u8[>..] {
    let argv=args();
    for i in argv.len { if argv[i]==name { assert(i+1<argv.len); return str(argv[i+1]); } }
    return str(fallback);
}
fn number(name: const u8[:], fallback: const u8[:]) -> i64 {
    let value=argument(name,fallback); let parsed,ok=parse_int(value); assert(ok); return parsed;
}
fn render(out:u8[>..]&,state:const cards_model::State&) {
    out.append("<html lang=\"en\"><head><title>SSR Benchmark Page</title><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"></head><body>");
    cards_model::html(out,state);
    out.append("</body></html>");
}
fn percentile(values:const f64[:],percent:f64)->f64 {
    let rank=percent/100.0*(values.len-1) as f64; let lower=rank as i64; let upper=min(lower+1,values.len-1);
    return values[lower]+(values[upper]-values[lower])*(rank-lower as f64);
}
// Same generic libuv capability layer used by native Gandr applications.
extern fn r_start(port:i32,capacity:i32,deadline_ms:i64,work_limit:i32)->i32;
extern fn r_next()->i32;
extern fn r_id()->i64;
extern fn r_data(out:u8[>..]&);
extern fn r_reply_type(id:i64,status:i32,mime:i32,body:const u8[:])->bool;
extern fn r_no_store(id:i64)->bool;
extern fn r_finish()->i32;
extern fn bench_cpu_us()->i64;
extern fn bench_peak_rss_bytes()->i64;
fn serve(port:i64,state:const cards_model::State&) {
    assert(port>=5575 && port<=5599);
    assert(r_start(port as i32,8192,5000,16)==0);
    print("Gandr native libuv server on ",port);
    loop {
        let event=r_next();if event==0 { break; }
        let id=r_id();var path:u8[>..]=[];r_data(path);
        if event!=1 { continue; }
        assert(r_no_store(id));
        if path=="/health" {
            assert(r_reply_type(id,200,6,"{\"status\":\"ok\",\"engine\":\"gandr\",\"framework\":\"Gandr Goose v2026.6\",\"id\":\"canonical_pages_v1\",\"workerThreads\":1,\"workloads\":{\"cards\":{\"path\":\"/cards\",\"cardinality\":32}},\"renderPath\":\"Normal generated GSX html into fresh owned Goose builder; generic Gandr libuv transport; Connection close\"}"));
        } else if path=="/metrics" {
            var response:u8[>..]=[];format(response,"{\"cpuTimeMicros\":",bench_cpu_us(),",\"peakRssBytes\":",bench_peak_rss_bytes(),"}");
            assert(r_reply_type(id,200,6,response));
        } else if path=="/cards" {
            var html:u8[>..]=[];render(html,state);assert(r_reply_type(id,200,1,html));
        } else { assert(r_reply_type(id,404,0,"not found")); }
    }
    assert(r_finish()==0);
}
fn main() {
    let port=number("--serve","0");if port>0 { let state=cards_model::initial();assert(cards_model::valid(state));serve(port,state);return; }
    let workload=argument("--workload","cards"); assert(workload=="cards");
    let iterations=number("--iterations","2000");let warmup=number("--warmup","200"); assert(iterations>0 && warmup>=0);
    let out_path=argument("--out","");let dump_path=argument("--dump","");
    var dump_only=false;var vary=false;for arg in args() { if arg=="--dump-only" { dump_only=true; } if arg=="--vary-title" { vary=true; } }
    var state=cards_model::initial();assert(cards_model::valid(state));
    if vary { state.v0=cards_model::text("Changed <section> & title"); }
    var dump:u8[>..]=[];render(dump,state);if dump_path.len>0 { assert(write_file(dump_path,dump)); }
    if dump_only { print("Gandr cards: ",dump.len," bytes");return; }
    for i in warmup { var html:u8[>..]=[];render(html,state); assert(html.len==dump.len); }
    var samples:f64[>..]=[];var total:f64=0;
    for i in iterations {
        let started=clock_ns();var html:u8[>..]=[];render(html,state);let elapsed=(clock_ns()-started) as f64/1000.0;
        assert(html.len==dump.len);samples.push(elapsed);total+=elapsed;
    }
    var sorted:f64[>..]=[];sorted.append(samples);sort(sorted[..]);
    var report:u8[>..]=[];
    format(report,"{\"schema_version\":1,\"framework\":\"Gandr\",\"framework_id\":\"gandr\",\"language\":\"Goose / GSX\",\"language_version\":\"v2026.6\",\"workload\":\"cards\",\"workload_cardinality\":32,\"allocation_policy\":\"Normal generated GSX model html; fresh owned Goose builder, destruction outside timer; prepared state outside timer; hydration metadata retained\",\"iterations\":",iterations,",\"warmup\":",warmup,",\"output_bytes\":",dump.len,",\"min_us\":",sorted[0],",\"mean_us\":",total/iterations as f64,",\"p50_us\":",percentile(sorted,50.0),",\"p95_us\":",percentile(sorted,95.0),",\"p99_us\":",percentile(sorted,99.0),",\"max_us\":",sorted[sorted.len-1],",\"timestamp\":\"",time_ns(),"\"}");
    report.pop();report.append(",\"samples_us\":[");for v,i in samples { if i>0 { report.push(','); }format(report,v); }report.append("]}");
    if out_path.len>0 { assert(write_file(out_path,report)); }print("Gandr cards ",percentile(sorted,50.0)," us p50; ",dump.len," bytes");
}
