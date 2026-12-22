# Verification results

| Evidence | How to reproduce |
| --- | --- |
| [OWL consistency and inferred types](reasoning.txt) | `python scripts/check_ontology.py` |
| [Graph equivalence, SHACL constraints and negative controls](validation.txt) | `python scripts/validate_graph.py` |
| [Partial role matches on the annotated student](rule.txt) | `python scripts/apply_rule.py` |
| [All ten reference answers](offline) | Start the local server and run `python run_queries.py`. |
| [Live Wikidata and DBpedia answers](live) | Run `python run_queries.py --live` with network access. |

The [queries](../queries) return 8, 8, 8, 5, 7, 3, 193, 1, 5 and 12 rows in order against the saved graph. Queries 01–08 run locally in both modes, so Git stores those results only once. Queries 09 and 10 also have separate live responses to document the external lookups. Live data may change.

The [Worker test](../deployment/check.mjs) compares every binding against the offline answers. Run commands from the repository root. See the [setup instructions](../docs/reproduction.md) for dependencies.
