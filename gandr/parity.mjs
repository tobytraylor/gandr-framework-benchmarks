import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {chromium} from 'playwright';
import {canonicalDocument} from '../benchmarks/rendering/canonical/dom.mjs';
import {gandrDocument,normalization} from './dom.mjs';
const out=new URL('./build/parity/',import.meta.url);mkdirSync(out,{recursive:true});
const own='benchmarks/rendering/external/gandr/build/suite_bench';
execFileSync(own,['--workload','cards','--dump',new URL('gandr.html',out).pathname,'--dump-only']);
execFileSync(own,['--workload','cards','--dump',new URL('varied.html',out).pathname,'--dump-only','--vary-title']);
execFileSync(process.execPath,['benchmarks/rendering/external/react/suite_bench.mjs','--workload','cards','--dump',new URL('react.html',out).pathname,'--dump-only'],{env:{...process.env,NODE_ENV:'production'}});
const ownHtml=readFileSync(new URL('gandr.html',out),'utf8'),reference=readFileSync(new URL('react.html',out),'utf8'),varied=readFileSync(new URL('varied.html',out),'utf8');
const browser=await chromium.launch({headless:true});const checks=[];
try {
 const page=await browser.newPage();const expected=await canonicalDocument(page,reference);
 assert.notDeepEqual(await canonicalDocument(page,ownHtml),expected);checks.push('unmodified upstream comparison rejects hydration markers');
 assert.deepEqual(await gandrDocument(page,ownHtml),expected);checks.push('documented hydration-only comparison matches all DOM content, classes and attributes');
 assert(varied.includes('Changed &lt;section&gt; &amp; title'));
 assert.notDeepEqual(await gandrDocument(page,varied),expected);checks.push('runtime prepared-state variation changes output and escaping');
 for(const [name,from,to] of [
  ['content','Latency Analysis','Incorrect content'],
  ['class','class="card"','class="wrong"'],
  ['ordinary attribute','data-section="even"','data-section="wrong"'],
  ['nontransparent span','<span data-gs-text="1">','<span data-gs-text="1" class="visible-style">'],
  ['invalid marker','data-gs-node="0"','data-gs-node="wrong"'],
 ]) { assert(ownHtml.includes(from),name); assert.notDeepEqual(await gandrDocument(page,ownHtml.replace(from,to)),expected,name);checks.push(name+' negative control rejected'); }
 writeFileSync(new URL('proof.json',out),JSON.stringify({scope:'local adapter admission; not unchanged upstream parity',normalization,browser:browser.version(),checks,bytes:{gandr:Buffer.byteLength(ownHtml),react:Buffer.byteLength(reference)},sha256:{gandr:createHash('sha256').update(ownHtml).digest('hex'),react:createHash('sha256').update(reference).digest('hex')}},null,2)+'\n');
 console.log(checks.length+' source-backed Gandr/React parity and negative-control checks passed');
}finally{await browser.close();}
