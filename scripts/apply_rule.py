"""Apply a SHACL-AF rule only to a copy of the annotated, fictional example."""
from pathlib import Path
from rdflib import Graph, Namespace, RDF
from pyshacl import shacl_rules

ROOT = Path(__file__).resolve().parents[1]
cg = Namespace("https://example.org/careergraph/ontology#")
demo = Namespace("https://example.org/careergraph/demo#")
data = Graph().parse(ROOT/"ontology/annotated_individuals.owl", format="xml")
rules = Graph().parse(ROOT/"ontology/partial_match.ttl")
student, = data.subjects(RDF.type,cg.Student)
known = set(data.objects(student,cg.hasSkill))
expected = {role: known.intersection(data.objects(role,cg.hasCoreCandidate))
            for role in data.subjects(RDF.type,cg.JobRole)}
if list(data.triples((None,demo.partialMatch,None))):
    raise AssertionError("Expected no asserted matches")
derived = shacl_rules(data, shacl_graph=rules, inplace=False)
actual = set(derived.objects(student,demo.partialMatch))
if not actual or actual != {r for r,skills in expected.items() if skills}:
    raise AssertionError("Derived role set disagrees with the graph")
print("Demo01 | annotated subset | rule-based overlap only")
for role in sorted(actual):
    skills = sorted(str(s).split("/")[-1] for s in expected[role])
    print(str(role).split("/")[-1], " | ", ", ".join(skills))
data.remove((student,cg.hasSkill,None))
negative = shacl_rules(data, shacl_graph=rules, inplace=False)
if list(negative.objects(student,demo.partialMatch)):
    raise AssertionError("No skills should produce no matches")
print("Negative control passed. No recorded skills produced no inferred matches.")
