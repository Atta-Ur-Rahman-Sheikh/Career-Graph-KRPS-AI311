# Public deployment

[CareerGraph Pakistan](https://careergraph-pakistan.atta-dev.workers.dev/) · [SPARQL lab](https://careergraph-pakistan.atta-dev.workers.dev/#queries) · [Endpoint](https://careergraph-pakistan.atta-dev.workers.dev/sparql) · [Turtle](https://careergraph-pakistan.atta-dev.workers.dev/graph.ttl)

## Query the public graph

Open [the live triple count](https://careergraph-pakistan.atta-dev.workers.dev/sparql?query=SELECT%20%28COUNT%28%2A%29%20AS%20%3Fn%29%20WHERE%20%7B%3Fs%20%3Fp%20%3Fo%7D) in any browser. Expect 12,256. To exercise the entire public demonstration from the project root with Node.js 22 or newer, run

```sh
node deployment/check.mjs https://careergraph-pakistan.atta-dev.workers.dev
```

The public endpoint supports GET with a query parameter and POST with application/sparql-query or a form field named query. It responds with SPARQL Results JSON and accepts cross-origin reads. For example, in Python

```python
import json
from urllib.request import Request, urlopen

endpoint = "https://careergraph-pakistan.atta-dev.workers.dev/sparql"
query = b"""PREFIX cg: <https://example.org/careergraph/ontology#>
SELECT ?employer (COUNT(?job) AS ?ads) WHERE {
  ?job cg:postedBy/cg:companyName ?employer .
} GROUP BY ?employer ORDER BY DESC(?ads) LIMIT 5"""
request = Request(endpoint, query, {"Content-Type": "application/sparql-query", "User-Agent": "CareerGraph/1.0 (AI311 coursework)"})
with urlopen(request, timeout=30) as response:
    print(json.load(response)["results"]["bindings"])
```

## Scope and reproducibility

The public Cloudflare Worker serves the original frontend, a precomputed catalog, a read-only graph and a separate reference dataset. It derives recommendations from the selected skills on each request. No profile database or write route is provided. Request URLs may appear in hosting logs. Use skill identifiers only and avoid personal data.

The public SPARQL implementation parses queries with SPARQL.js and evaluates a limited subset in JavaScript. It supports the project queries, SELECT and ASK, triple patterns, selected property paths, OPTIONAL, UNION, VALUES, simple filters, grouping, COUNT, sorting and pagination. Use the local Python/Oxigraph version for full query semantics, unsupported expressions or large exports. Public queries have an 8,000-character limit, a work budget, a 20,000-row intermediate limit and a maximum of 500 returned rows. Only the two exact SERVICE templates are permitted.

The public endpoint defaults to the 18 December 2026 reference snapshot for questions 09 and 10. In the hosted lab, turning off the snapshot splits an unchanged template into a local request and a direct browser request for the approved external values. The browser joins rows by full item IRI. Its live results are labeled separately and an external failure never silently substitutes cached rows. A request with `?snapshot=0` asks the host to fetch live results. External services can time out. The direct browser joins worked for both sources on Cloudflare, with one retry for DBpedia. The saved reference data remains available. The server reports failures explicitly. The local Python endpoint defaults to live mode when called directly. DBpedia uses a live GET lookup and local binding join. Wikidata uses native SERVICE with a GET fallback for connection errors. For native SERVICE only, use /sparql?native=1 locally. The hosted Worker and Python server handle outbound traffic separately. Use the lab checkbox to select the source. The saved live results in results/live were obtained with the Python version.

The graph preserves its original example.org identifiers. The Turtle download and endpoint have public HTTPS addresses. The identifiers themselves are demonstration names.

## Rebuild

Install the [Python runtime](../README.md#run-locally), Node.js 24 and npm. Run these commands from the repository root.

```sh
npm ci --prefix deployment --ignore-scripts --no-audit --no-fund
python deployment/build.py
node deployment/check.mjs
node deployment/preview.mjs
```

Open [the local preview](http://127.0.0.1:5066/) and press Ctrl+C to stop it. The build generates the catalog, RDF data and a self-contained Worker in `deployment/dist/`. Git ignores that directory. Only `worker.mjs` is deployed. The bundle contains the application, graph, query templates and saved reference data.

## Publish to Cloudflare Workers

The live Worker is `careergraph-pakistan` on the `atta-dev.workers.dev` subdomain. After rebuilding and testing, use the signed-in Cloudflare account that owns that Worker. Run `npx wrangler@4 login` if needed. Check the account with `npx wrangler@4 whoami` before publishing.

```sh
npx wrangler@4 deploy --config deployment/wrangler.jsonc --dry-run
npx wrangler@4 deploy --config deployment/wrangler.jsonc
node deployment/check.mjs https://careergraph-pakistan.atta-dev.workers.dev
```

The Worker needs no database or API keys. Publishing replaces the running Worker version. Local edits do not deploy automatically. The Python example includes a project User-Agent because Cloudflare can reject the default urllib client with HTTP 403.

## Browser verification

Install Playwright for Python, with Google Chrome available locally. Run the following from the project root to verify the published UI. Omit --live to exercise only the saved external data.

```sh
python tests/public_demo.py https://careergraph-pakistan.atta-dev.workers.dev --live
```

The browser test resets the example after adding Statistics, checks the learning steps, switches data sources and runs a custom ASK query. It also checks page width at 375 pixels. The public lab produced five live Wikidata descriptions and twelve live DBpedia labels on 22 December 2026. Source text can change after collection.
