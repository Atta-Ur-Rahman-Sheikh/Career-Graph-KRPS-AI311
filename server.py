"""CareerGraph local demo, backed by two independent in-memory Oxigraph stores."""
import argparse
import json
import re
import time
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit, urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from pyoxigraph import Literal, NamedNode

from pyoxigraph import Store, RdfFormat, QueryResultsFormat, QueryBoolean, QuerySolutions

ROOT = Path(__file__).resolve().parent
PREFIX = """PREFIX cg: <https://example.org/careergraph/ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX dct: <http://purl.org/dc/terms/>
"""
QUERIES = {p.stem: p.read_text(encoding="utf-8").strip() for p in sorted((ROOT / "queries").glob("*.rq"))}
STATIC = {"/": ("index.html", "text/html"), "/style.css": ("style.css", "text/css"),
          "/app.js": ("app.js", "text/javascript"), "/fonts.css": ("fonts.css", "text/css"),
          "/mark.svg": ("mark.svg", "image/svg+xml")}
REMOTE = ["https://query.wikidata.org/sparql", "https://dbpedia.org/sparql"]


def load_graph():
    store = Store()
    store.load(path=ROOT / "ontology/careergraph_populated.owl", format=RdfFormat.RDF_XML)
    store.load(path=ROOT / "rdf/external.ttl", format=RdfFormat.TURTLE)
    return store


def catalog(store):
    def select(pattern):
        result = store.query(PREFIX + " SELECT * WHERE {" + pattern + "}")
        for row in result:
            yield {var.value: row[var].value for var in result.variables if row[var] is not None}

    def key(iri):
        return iri.rsplit("/", 1)[1]

    skills = {key(r["s"]): r["name"] for r in select("?s cg:skillName ?name")}
    roles = {key(r["r"]): dict(name=r["name"], field=r["field"], core=[], jobs=[])
             for r in select("?r cg:belongsToField/rdfs:label ?field ; rdfs:label ?name")}
    for r in select("?r cg:hasCoreCandidate ?s"):
        roles[key(r["r"])]["core"].append(key(r["s"]))
    jobs = {}
    for r in select("""?p cg:jobTitle ?title ; cg:postedBy/cg:companyName ?company ;
                       cg:advertisesRole ?role ; dct:source ?url .
                       OPTIONAL { ?p cg:hasExperienceLevel/rdfs:label ?level }
                       OPTIONAL { ?p cg:hasWorkMode/rdfs:label ?mode }"""):
        pid = key(r.pop("p"))
        roles[key(r.pop("role"))]["jobs"].append(pid)
        jobs[pid] = dict(**r, cities=[], skills={})
    for r in select("?p cg:locatedIn/rdfs:label ?city"):
        jobs[key(r["p"])]["cities"].append(r["city"])
    for r in select("?p cg:hasEvidence ?e . ?e cg:observedSkill ?s ; cg:hasImportance/rdfs:label ?label"):
        jobs[key(r["p"])]["skills"][key(r["s"])] = r["label"]
    prior = defaultdict(list)
    for r in select("?e cg:learningTarget ?s ; cg:priorSkill ?prior ; cg:rationale ?why ; dct:source ?url"):
        prior[key(r["s"])].append(dict(id=key(r["prior"]), why=r["why"], url=r["url"]))
    for role in roles.values():
        role["core"].sort(key=skills.get)
        role["jobs"].sort()
    for job in jobs.values():
        job["cities"].sort()
    return dict(roles=roles, skills=skills, jobs=jobs, prior=prior, triples=len(store), queries=QUERIES)


def recommend(data, known, target):
    """Coverage uses the full role sample. Dependencies are ordered before dependents."""
    if target not in data["roles"] or not known.issubset(data["skills"]):
        raise ValueError("Unknown skill or track")
    scores = []
    for code, role in data["roles"].items():
        skills = set(role["core"])
        hits = len(skills & known)
        scores.append(dict(id=code, hits=hits, total=len(skills), score=hits / len(skills) if skills else 0))
    scores.sort(key=lambda r: (-r["score"], data["roles"][r["id"]]["name"]))
    gaps = set(data["roles"][target]["core"]) - known
    done, visiting, steps = set(known), set(), []

    def visit(skill):
        if skill in done:
            return
        if skill in visiting:
            raise ValueError("Circular prerequisite at " + skill)
        visiting.add(skill)
        for edge in sorted(data["prior"].get(skill, []), key=lambda x: x["id"]):
            visit(edge["id"])
        visiting.remove(skill)
        steps.append(dict(id=skill, supporting=skill not in gaps))
        done.add(skill)

    for gap in sorted(gaps, key=data["skills"].get):
        visit(gap)
    return dict(scores=scores, gaps=sorted(gaps), steps=steps)


def live_lookup(query):
    """Evaluate the fixed remote subquery via GET and join typed bindings locally."""
    match = re.search(r"SERVICE <(https:[^>]+)> \{([\s\S]+?)\n  \}", query)
    if not match or match[1] not in REMOTE:
        raise ValueError("Unrecognized federation template")
    endpoint, body = match.groups()
    field = "label" if endpoint == REMOTE[1] else "description"
    prefixes = [line for line in query.splitlines()
                if line.startswith("PREFIX ") and line.split()[1] in body]
    remote = "\n".join(prefixes) + "\nSELECT * WHERE {" + body + "}"
    url = endpoint + "?" + urlencode({"format": "json", "query": remote})
    req = Request(url, headers={"User-Agent": "CareerGraph/1.0 (AI311 linked data project)",
                                "Accept": "application/sparql-results+json"})
    try:
        for attempt in range(2):
            try:
                with urlopen(req, timeout=14) as response:
                    rows = json.loads(response.read(512000))["results"]["bindings"]
                break
            except OSError as err:
                if isinstance(err, HTTPError):
                    err.close()
                    if err.code not in (502, 503, 504) or err.headers.get("Retry-After"):
                        raise
                if attempt:
                    raise
                time.sleep(1)
        if not isinstance(rows, list) or not 0 < len(rows) <= 100:
            raise ValueError("Unexpected result size")
        values = []
        for row in rows:
            item, label = row["item"], row[field]
            if (item["type"] != "uri" or label["type"] != "literal"
                    or label.get("xml:lang", "").lower() != "en"):
                raise ValueError("Unexpected reference binding")
            # Oxigraph escapes literal contents and validates IRIs.
            values.append(f"({NamedNode(item['value'])} {Literal(label['value'], language='en')})")
    except (ValueError, TypeError, KeyError, OSError) as exc:
        raise OSError(f"Live {field} lookup failed") from exc
    clause = "VALUES (?item ?" + field + ") { " + " ".join(values) + " }"
    return query[:match.start()] + clause + query[match.end():]


def sparql(store, query, port, offline=False, secondary=False, native=False):
    query = query.replace("\r\n", "\n").strip()
    approved = query in [q for q in QUERIES.values() if "SERVICE <" in q]
    if re.search(r"\bservice\b|\\[uU]", query, re.I) and (secondary or not approved):
        raise ValueError("Use an unmodified federation preset for SERVICE queries.")

    def evaluate(text):
        result = store.query(text)
        if not isinstance(result, (QuerySolutions, QueryBoolean)):
            raise ValueError("Use SELECT or ASK. Download Turtle at /graph.ttl.")
        return result.serialize(format=QueryResultsFormat.JSON)

    if not approved:
        return evaluate(query)
    if offline:
        for url in REMOTE:
            query = query.replace(url, f"http://127.0.0.1:{port}/reference")
        return evaluate(query)
    if native:
        return evaluate(query)
    # DBpedia GET avoids intermittent failures of its SERVICE POST path.
    if REMOTE[1] in query:
        return evaluate(live_lookup(query))
    try:
        return evaluate(query)
    except (OSError, RuntimeError):
        return evaluate(live_lookup(query))


class Handler(BaseHTTPRequestHandler):
    def send(self, content, mime="application/json", status=200):
        if not isinstance(content, bytes):
            content = json.dumps(content, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def handle_request(self):
        srv = self.server
        if self.headers.get("Host", "").split(":")[0] not in ("127.0.0.1", "localhost"):
            return self.send({"error": "Local access only"}, status=403)
        parts = urlsplit(self.path)
        route = parts.path
        params = parse_qs(parts.query)
        if self.command == "POST":
            size = int(self.headers.get("Content-Length", 0))
            if size < 0 or size > 65536:
                raise ValueError("Invalid request size")
            body = self.rfile.read(size).decode()
            if self.headers.get_content_type() == "application/sparql-query":
                params["query"] = [body]
            else:
                params.update(parse_qs(body))
        if route in STATIC:
            name, mime = STATIC[route]
            return self.send((ROOT / "app" / name).read_bytes(), mime)
        if route == "/catalog":
            return self.send(srv.data)
        if route == "/plan":
            return self.send(recommend(srv.data, set(params.get("known", [])), params["target"][0]))
        if route == "/graph.ttl":
            return self.send(srv.turtle, "text/turtle")
        if route in ("/sparql", "/reference"):
            secondary = route == "/reference"
            return self.send(sparql(srv.reference if secondary else srv.store, params["query"][0],
                                    srv.server_port, params.get("snapshot") == ["1"], secondary, params.get("native") == ["1"]),
                             "application/sparql-results+json")
        return self.send({"error": "Unknown route"}, status=404)

    def do_GET(self):
        try:
            self.handle_request()
        except (SyntaxError, KeyError, ValueError, TypeError) as err:
            self.send({"error": str(err)}, status=400)
        except (OSError, RuntimeError) as err:
            self.send({"error": f"Query failed: {err}. For federation try the local snapshot."}, status=502)

    do_POST = do_GET


def make_server(port=5050):
    store = load_graph()
    reference = Store()
    reference.load(path=ROOT / "rdf/snapshot.ttl", format=RdfFormat.TURTLE)
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.store, server.reference = store, reference
    server.data = catalog(store)
    from pyoxigraph import DefaultGraph
    server.turtle = store.dump(format=RdfFormat.TURTLE, from_graph=DefaultGraph())
    return server


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=5050)
    args = parser.parse_args()
    with make_server(args.port) as httpd:
        print(f"CareerGraph at http://127.0.0.1:{httpd.server_port}/  |  Ctrl+C to stop", flush=True)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
