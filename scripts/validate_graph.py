"""Validate RDF integrity independently of OWL consistency. Run from any directory."""
from pathlib import Path
from rdflib import Graph, Namespace, RDF, Literal, XSD
from rdflib.compare import isomorphic
from pyshacl import validate
from rdflib.namespace import SH

root = Path(__file__).resolve().parents[1]
cg = Namespace("https://example.org/careergraph/ontology#")
shapes = Graph().parse(root / "ontology/shapes.ttl")
full = Graph().parse(root / "ontology/careergraph_populated.owl", format="xml")
full.parse(root / "rdf/external.ttl")
export = Graph().parse(root / "rdf/careergraph.ttl")
def canonical(g):
    """Match Oxigraph's numeric representation and RDF 1.1 plain strings."""
    result = Graph()
    for s,p,o in g:
        if isinstance(o,Literal):
            if o.datatype == XSD.string:
                o=Literal(str(o))
            elif o.datatype == XSD.nonNegativeInteger:
                if int(o)<0:
                    raise ValueError(f"Negative count at {s}")
                o=Literal(int(o),datatype=XSD.integer)
            elif o.datatype == XSD.decimal:
                o=Literal(format(o.toPython().normalize(),"f"),datatype=XSD.decimal)
        result.add((s,p,o))
    return result


if not isomorphic(canonical(full), canonical(export)):
    raise ValueError("Turtle export differs from OWL plus external links")
print(f"Export matches source graph after string, number and blank-node normalization ({len(full)} triples).")
subset = Graph().parse(root / "ontology/annotated_individuals.owl", format="xml")
for label,g in [("Published graph",full),("Teaching subset",subset)]:
    conforms, report, details = validate(g, shacl_graph=shapes, inference="none")
    if not conforms:
        raise ValueError(details[:1600])
    print(label, "conforms to all five SHACL shapes.")
    required = {(job, skill) for e in g.subjects(cg.hasImportance,cg.Required)
                for job in g.objects(e,cg.evidenceFor) for skill in g.objects(e,cg.observedSkill)}
    if required != set(g.subject_objects(cg.requiresSkill)):
        raise ValueError("Required observations and requiresSkill links disagree")
    print(len(required),"required posting-skill pairs agree with their observations.")
# Only mutate the in-memory copy of the small graph.
e=next(subset.subjects(RDF.type,cg.SkillEvidence))
subset.remove((e,cg.hasImportance,None))
a,b=next(subset.subject_objects(cg.directPrerequisite))
subset.add((b,cg.directPrerequisite,a))
ok, report, details=validate(subset, shacl_graph=shapes, inference="none")
failures=set(report.objects(None,SH.sourceConstraintComponent))
if ok or not {SH.MinCountConstraintComponent,SH.SPARQLConstraintComponent} <= failures:
    raise ValueError("Missing field and cycle must both be rejected.")
print("Negative controls passed. Missing importance and a prerequisite cycle were both rejected.")
