"""Run the competency questions by HTTP and preserve standard SPARQL JSON results."""
import argparse
import json
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parent


def execute(endpoint, text):
    req = Request(endpoint, text.encode(), headers={"Content-Type": "application/sparql-query",
                                                    "User-Agent": "CareerGraph/1.0 (AI311 coursework)",
                                                    "Accept": "application/sparql-results+json"})
    with urlopen(req, timeout=90) as response:
        return json.load(response)


def query_url(endpoint, live):
    url = urlsplit(endpoint)
    params = [(k,v) for k,v in parse_qsl(url.query) if k != "snapshot"]
    params.append(("snapshot", "0" if live else "1"))
    return urlunsplit(url._replace(query=urlencode(params)))


def run(endpoint, live=False):
    out = ROOT / "results" / ("live" if live else "offline")
    out.mkdir(exist_ok=True, parents=True)
    pending = {}
    for path in sorted((ROOT / "queries").glob("*.rq")):
        query = path.read_text(encoding="utf-8")
        federated = "SERVICE <" in query
        mode = "live" if live else "snapshot"
        result = execute(query_url(endpoint, live) if federated else endpoint, query)
        if live and federated and "/reference" in result.get("head", {}).get("link", []):
            raise RuntimeError("A snapshot response cannot be recorded as live")
        pending[path.stem] = result
        print(path.stem, len(result["results"]["bindings"]), mode if federated else "local", flush=True)
    # Publish the batch only after both external lookups have succeeded.
    for stem, result in pending.items():
        (out / (stem + ".json")).write_text(json.dumps(result, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--endpoint", default="http://127.0.0.1:5050/sparql")
    parser.add_argument("--live", action="store_true", help="Use the actual remote SERVICE URLs")
    args = parser.parse_args()
    run(args.endpoint, args.live)
