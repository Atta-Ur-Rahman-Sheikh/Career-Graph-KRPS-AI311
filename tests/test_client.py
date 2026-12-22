"""Regression tests for result provenance and the HTTP client."""
import json
from io import BytesIO
from unittest.mock import patch
import tempfile
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import run_queries

from server import QUERIES, load_graph, sparql


class FederationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.store = load_graph()

    def test_get_joins_real_local_terms(self):
        data = {"results":{"bindings":[{
            "item":{"type":"uri","value":"http://dbpedia.org/resource/Docker_(software)"},
            "label":{"type":"literal","value":'Docker "test"\nlabel',"xml:lang":"en"}
        }]}}
        with patch("server.time.sleep"), patch("server.urlopen", side_effect=[TimeoutError(), BytesIO(json.dumps(data).encode())]) as request:
            answer = json.loads(sparql(self.store,QUERIES["10-dbpedia"],0))
        self.assertEqual(request.call_count, 2)
        self.assertTrue(request.call_args.args[0].full_url.startswith("https://dbpedia.org/sparql?"))
        row, = answer["results"]["bindings"]
        self.assertEqual(row["technology"]["value"], "Docker")
        self.assertEqual(row["label"]["value"],'Docker "test"\nlabel')

    def test_failed_lookup_is_never_a_snapshot(self):
        with patch("server.time.sleep"), patch("server.urlopen",side_effect=OSError("offline")):
            with self.assertRaisesRegex(OSError, "lookup failed"):
                sparql(self.store,QUERIES["10-dbpedia"],0)


class QueryClientTests(unittest.TestCase):
    def test_live_overrides_snapshot_without_hiding_other_options(self):
        endpoint = "http://localhost/sparql?format=json&snapshot=1"
        live = run_queries.query_url(endpoint, True)
        self.assertEqual(parse_qs(urlsplit(live).query), {"snapshot": ["0"], "format": ["json"]})
        saved = run_queries.query_url(live, False)
        self.assertEqual(parse_qs(urlsplit(saved).query)["snapshot"], ["1"])

    def test_snapshot_cannot_overwrite_live_batch(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(run_queries, "ROOT", Path(tmp)):
            root = Path(tmp)
            (root / "queries").mkdir()
            (root / "queries/01.rq").write_text("SELECT * WHERE { ?s ?p ?o }")
            (root / "queries/09.rq").write_text("SELECT * WHERE { SERVICE <https://example.org/sparql> { ?s ?p ?o } }")
            out = root / "results/live"
            out.mkdir(parents=True)
            (out / "01.json").write_text("original")
            local = {"results": {"bindings": []}}
            saved = {**local, "head": {"link": ["/reference"]}}
            with patch.object(run_queries, "execute", side_effect=[local, saved]):
                with self.assertRaisesRegex(RuntimeError, "snapshot"):
                    run_queries.run("https://example.org/sparql", True)
            self.assertEqual((out / "01.json").read_text(), "original")
            self.assertFalse((out / "09.json").exists())
