import threading
import unittest
from urllib.error import HTTPError

from server import make_server, recommend, QUERIES
from run_queries import execute


class GraphTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = make_server(0)
        cls.data = cls.server.data
        cls.url = f"http://127.0.0.1:{cls.server.server_port}/sparql"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_queries(self):
        counts = [8, 8, 8, 5, 7, 3, 193, 1, 5, 12]
        self.assertEqual(len(counts), len(QUERIES))
        for n, query in zip(counts, QUERIES.values()):
            with self.subTest(query=query.splitlines()[0]):
                rows = execute(self.url + "?snapshot=1", query)["results"]["bindings"]
                self.assertEqual(n, len(rows))

    def test_data(self):
        self.assertEqual(44, len(self.data["jobs"]))
        self.assertEqual(148, len(self.data["skills"]))
        self.assertEqual(659, sum(len(job["skills"]) for job in self.data["jobs"].values()))
        self.assertEqual(60, sum(len(role["core"]) for role in self.data["roles"].values()))
        for pid, label in [("PK024", "Required"), ("PK033", "Option")]:
            self.assertEqual(self.data["jobs"][pid]["skills"]["PythonProgramming"], label)

    def test_order(self):
        profile = {"SQL", "PythonProgramming", "Communication"}
        result = recommend(self.data, profile, "AIMLEngineer")
        steps = [s["id"] for s in result["steps"]]
        self.assertEqual(len(result["gaps"]), 5)
        self.assertEqual(len(steps), 6)
        self.assertFalse(profile.intersection(steps))
        self.assertLess(steps.index("Statistics"), steps.index("MachineLearning"))
        self.assertLess(steps.index("MachineLearning"), steps.index("ModelEvaluation"))
        for role in self.data["roles"]:
            self.assertFalse(recommend(self.data, set(self.data["skills"]), role)["steps"])
            sequence = [s["id"] for s in recommend(self.data, set(), role)["steps"]]
            for i, skill in enumerate(sequence):
                for edge in self.data["prior"].get(skill, []):
                    self.assertIn(edge["id"], sequence[:i])

    def test_cycle(self):
        with self.assertRaisesRegex(ValueError, "Circular"):
            recommend(dict(self.data, prior={"SQL": [{"id": "SQL"}]}), set(), "AIMLEngineer")

    def test_read_only(self):
        for q in ["CLEAR ALL", "SELECT * WHERE { SERVICE <https://example.org/> { ?s ?p ?o } }"]:
            with self.assertRaises(HTTPError) as ex:
                execute(self.url, q)
            self.assertEqual(400, ex.exception.code)
            ex.exception.close()
        self.assertTrue(execute(self.url, "ASK { ?s ?p ?o }")["boolean"])
