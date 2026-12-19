# Gandr: selected local SSR and HTTP experiments

This directory contains the contributor integration for the independent local
[Gandr fork](https://github.com/tobytraylor/gandr-framework-benchmarks) of
[Proa Labs framework-benchmarks](https://github.com/Proa-Labs/framework-benchmarks),
pinned at `9ba5beb6a1d0dcd51ed4dcec3d9be5048bc8012e`.
It is not part of Gandr's framework distribution. The GitHub repository retains
its upstream fork relationship. PR submission is deferred until Gandr is public.

The initial scope is **one 32-card page and three renderers**, not the full
upstream campaign: Gandr, Go `html/template`, and React. The page fixture and
reference components come from this repository's canonical sources under
`benchmarks/rendering/external/{shared,react}` (Apache-2.0). Gandr's actual
components are in `benchmarks/rendering/external/gandr/Cards.gsx`.

## Prerequisites

Use the upstream pinned Bun1.4.2, its frozen workspace dependencies, pinned
Playwright Chromium, Python3 for contributor build/export orchestration,
Node for the React HTTP server, Go1.27.5 for the measured Go adapter, and a
Gandr source checkout with its pinned Goose compiler, C compiler and libuv.
Set `GANDR_ROOT` to that checkout and put the selected Go compiler first in
`PATH`. Private local tool/browser downloads are ignored under `gandr/.tools`.
No Python, Bun or benchmark harness is added to Gandr consumer applications.

```sh
bun install --frozen-lockfile --ignore-scripts
bun node_modules/playwright/cli.js install chromium --only-shell
GANDR_ROOT=/path/to/gandr python3 benchmarks/rendering/external/gandr/build.py
bun gandr/parity.mjs
GOMAXPROCS=1 bun benchmarks/rendering/canonical/run.mjs \
  --renderers gandr,go-html-template,react --workloads cards --repeats 3 \
  --out gandr/results/cards-rendering.json
BENCH_SERVER_CPU=2 GOMAXPROCS=1 bun benchmarks/http/run.mjs \
  --engines gandr,go-html-template,react --workloads cards --no-build \
  --out gandr/results/cards-http.json
python3 gandr/export.py --gandr-root /path/to/gandr
# Add --apply only when the validated compact publication is wanted.
```

Use a valid permitted CPU for `BENCH_SERVER_CPU`; it pins server processes,
not client workers, and is not CPU isolation. All local HTTP listeners use
Gandr's registered ports5594–5596. The fork does not use the upstream runner's
rotating15720+ port scheme. Standalone upstream server defaults must not be
launched without explicitly selecting a reserved port.

## What is measured

The compiler is the normal Gandr GSX compiler. It lowers a fixed4×8 component
hierarchy and ordinary dynamic text signals/props into its native model.
There is no handwritten HTML renderer or pre-rendered fixture response.
A small ordinary Goose host adds the document head/body shell. Fixture/model
preparation is outside the render timer; allocating and serializing a fresh
owned output is inside it; output destruction follows the timer. Three
independent process rotations each run200 warmups and2,000 timed renders.
Gandr retains its individual observations; Go/React follow their existing
per-process-summary contracts.

Renderer-only React runs on **Bun**, exactly as the upstream selected renderer
runner invokes it. HTTP React runs on **Node**, explicitly selected in this
fork. Both produce identical fixture bytes; versions are recorded. Do not
merge render-only and HTTP timing boundaries or call React/Bun a Node result.

The HTTP experiment uses the unchanged generic `packages/server/transport.c`
from the selected Gandr checkout, copied only to an ignored build directory
and hash recorded. Each request generates HTML afresh. Current Gandr HTTP
replies `Connection: close`; the other servers can retain connections.
Clients request keep-alive for all engines, and this transport difference is
measured and disclosed. No response compression or HTML cache is enabled.
Every response is hashed against that engine's browser-admitted native dump.

The existing upstream HTTP protocol uses64 closed-loop connections and a
separate2,000requests/s arrival schedule,1s preroll+5s measurement,24 warmup
requests and3 rotated repeats. CPU/RSS include the server process; driver
utilization/lag guards remain active. Generator-limited, incomplete and failed
attempts must not be published as valid capacity measurements.

## Explicit local DOM-equivalence extension

Unmodified upstream DOM admission rejects Gandr's hydration markup. The local
`gandr/dom.mjs` rule ignores **only** numeric `data-gs-node` attributes and
unwraps numeric `data-gs-text` spans that have no other attributes and contain
only text/comments. It preserves ordinary attributes, classes and content.
The raw measured HTML retains these extra bytes and is larger than the
reference output. This is documented local admission, not unchanged upstream
parity or upstream acceptance.

`gandr/parity.mjs` proves strict rejection, this narrow equivalence, runtime
input variation/escaping, and content/class/attribute/nontransparent-wrapper/
invalid-marker negative controls. Its captured dumps and proof are ignored
under `gandr/build`. The upstream reference mutation remains in the normal
renderer runner as well.

## Evidence boundary

Local results/caches/full retained source archives stay in this independent
fork. `gandr/export.py` checks exact captured-source archives, native build
hashes, complete process/HTTP rotations, generator validity and arithmetic,
then appends only compact JSON to Gandr when `--apply` is explicit.
Existing captures are not overwritten or combined. The preliminary system
Go1.22.2 rendering capture and interrupted HTTP attempt are retained separately
under `gandr/results/attempt-system-go-1.22`; publication uses Go1.27.5.

This does not establish streaming SSR, database performance, general application
compatibility, or production server readiness. The Rust adapter's shared Cargo
package depends on Proa sources, so Leptos/Dioxus are not included in this first
selected run. No private Proa source, cloud credentials or remote infrastructure
is needed for the chosen three-renderer test.

The compact validated capture is mirrored under [gandr/published](published).
Full source archives, native binaries and tool downloads are kept local and ignored.
