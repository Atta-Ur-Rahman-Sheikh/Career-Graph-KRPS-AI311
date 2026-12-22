# CareerGraph Pakistan · AI311

CareerGraph compares a student's skills with eight computing career tracks in Pakistan. Each recommendation links back to the job ads that support it. The dataset covers 44 ads from 13 employers, with 659 observations across 148 skills.

[Open CareerGraph](https://careergraph-pakistan.atta-dev.workers.dev/) · [SPARQL lab](https://careergraph-pakistan.atta-dev.workers.dev/#queries) · [Query endpoint](https://careergraph-pakistan.atta-dev.workers.dev/sparql) · [Turtle download](https://careergraph-pakistan.atta-dev.workers.dev/graph.ttl)

## Project submission

| Material | Files |
| --- | --- |
| Final deliverables | [IEEE report](docs/CareerGraph-report.pdf) · [Presentation slides](docs/CareerGraph-slides.pdf) · [LaTeX source](docs/ieee/main.tex) |
| Dataset | [Collection and annotation](data/README.md) · [Raw ads and exclusions](data/raw) · [Processed CSVs](data/processed) |
| Knowledge model | [Conceptual model](docs/figures/schema.svg) · [Vocabulary mappings](docs/figures/linked-model.svg) · [OWL ontology with individuals](ontology/careergraph_populated.owl) |
| Reasoning and validation | [Protégé guide](ontology/README.md) · [Desktop screenshots](docs/screenshots/protege) · [HermiT, SHACL and rule results](results) |
| Graph and queries | [RDF files](rdf) · [Ten SPARQL queries](queries) · [Saved answers](results/offline) · [Live source results](results/live) |
| Application | [Web interface](app) · [Python server](server.py) · [Cloudflare deployment](deployment) · [Screenshot gallery](docs/figures) |

## Try the example

The starting profile includes Python, SQL and communication. **Career match** shows three of eight core skills for AI/ML Engineer. Select Python programming to compare PK024, where Python is required, with PK033, where it is one option.

**Learning plan** adds Statistics as a prerequisite for applied machine learning. Mark Statistics as known to shorten the plan from six steps to five. Coverage stays at three of eight because Statistics falls below the core-skill threshold. **Skill graph** shows these dependencies and their sources.

A skill counts as core when at least half of the sampled ads in a track require it. Coverage measures the overlap with the supplied profile. The sample is too small to estimate national demand or hiring chances.

![CareerGraph showing the three-skill example and ranked roles](docs/figures/match.png)

## Run locally

Use Python 3.10 or later. On Windows, double-click [run.bat](run.bat) to create a virtual environment, install PyOxigraph and start the server. On other systems, run the following from the repository root in a Python virtual environment.

```sh
python -m pip install -r requirements.txt
python server.py
```

Open [localhost:5050](http://127.0.0.1:5050/). Use `python server.py --port 5051` if the default port is occupied. Stop the server with Ctrl+C. The local server is intended for a trusted computer.

The local Oxigraph store combines [the populated ontology](ontology/careergraph_populated.owl) and [28 DBpedia links](rdf/external.ttl). The [Turtle export](rdf/careergraph.ttl) contains the same 12,256 asserted triples. For GraphDB, import that export once into an empty repository. Keep the [annotated teaching example](ontology/annotated_individuals.owl) separate.

## Run the queries

With the local server running, use a second terminal in the same environment. The first command uses the saved reference graph. The second contacts Wikidata and DBpedia.

```sh
python run_queries.py
python run_queries.py --live
```

The [query lab](http://127.0.0.1:5050/#queries) runs ten fixed examples independently of the profile editor. Queries 09 and 10 use a [dated snapshot](rdf/snapshot.ttl) by default in the interface. Clear **Saved snapshot** to request live data. If a source fails, the lab reports the error.

The local [SPARQL endpoint](http://127.0.0.1:5050/sparql?query=ASK%20%7B%20%3Fs%20%3Fp%20%3Fo%20%7D) accepts GET with `query` or POST with `application/sparql-query` or form data. Use `?snapshot=1` for local replay or `?native=1` for native SERVICE evaluation. The [public Worker](deployment/README.md) implements a bounded read-only subset of SELECT and ASK.

## Verify and reproduce

Run the dataset checks and regression tests without starting a server.

```sh
python scripts/dataset.py
python -m unittest discover -s tests -v
```

See the [reproduction guide](docs/reproduction.md) for graph generation, reasoning, browser checks and report compilation. The [Cloudflare guide](deployment/README.md) explains how to build and test the standalone Worker.
