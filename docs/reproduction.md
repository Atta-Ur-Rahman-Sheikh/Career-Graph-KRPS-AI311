# Reproducing CareerGraph

Start in the repository root with the [local environment](../README.md#run-locally) active. The repository includes the graph, screenshots and final documents, so regeneration is optional.

## Graph and reasoning

Install Java for HermiT and the Python packages for RDFLib, Owlready2 and SHACL.

```sh
python -m pip install -r ontology/requirements.txt
python scripts/dataset.py
python scripts/check_ontology.py
python scripts/validate_graph.py
python scripts/apply_rule.py
```

The [validation logs](../results) record the expected outcomes. To inspect the inferred types interactively, open just the [populated ontology](../ontology/careergraph_populated.owl) in Protégé and follow the [reasoning examples](../ontology/README.md).

If the source data changes, run `python scripts/dataset.py --write` and then `python scripts/build_ontology.py`. These commands overwrite the role summaries and the three generated OWL files. Restart the local server and save [the local export](http://127.0.0.1:5050/graph.ttl) to `rdf/careergraph.ttl` before rechecking the graph. Review example annotations, reference links and expected query results when changing the sample.

## Browser tests

Install Google Chrome and run `python -m pip install playwright`. With the local server running on port 5050, run `python tests/browser_demo.py`. To check all eight roles at seven viewport widths, start the [Worker preview](../deployment/README.md#rebuild) on port 5066 and run `python tests/responsive.py`. The deployment guide covers live external lookups.

## Figures and IEEE report

- `python scripts/figures.py` generates the [model diagrams](figures) from graph statements and role observations.
- `python scripts/report_screens.py` starts a temporary server and captures the local interface in Chrome.
- `python scripts/live_screens.py` captures the two live joins in the deployed application. It needs both external services to respond.
- The [original Protégé screenshots](screenshots/protege) come from the desktop application.

With Tectonic on PATH, run `python scripts/render_report.py` to build the [report](CareerGraph-report.pdf) from [main.tex](ieee/main.tex). The first run may download TeX packages. The committed images are sufficient for compilation.
