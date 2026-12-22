"""Generate zoomable vector figures from OWL axioms and role observations."""
import csv
from pathlib import Path
from html import escape
from pyoxigraph import Store, RdfFormat

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/figures"
OUT.mkdir(parents=True, exist_ok=True)
g = Store()
g.load(path=ROOT / "ontology/careergraph.owl", format=RdfFormat.RDF_XML)
svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 HEIGHT">
<style>text{font:17px 'Segoe UI',sans-serif;fill:#153e40}.rel{font:15px Consolas,monospace;fill:#006856}.strong{font-weight:bold}</style>
<defs><marker id="end" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8" fill="#53897b"/></marker></defs>"""
def box(x,y,text):
    return f'<rect x="{x-98}" y="{y-20}" width="196" height="40" rx="8" fill="#ddf2e9"/><text x="{x}" y="{y+6}" text-anchor="middle" class="strong">{escape(text)}</text>'

triples = {}
for r in g.query("""PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT * WHERE { ?p a <http://www.w3.org/2002/07/owl#ObjectProperty> ; rdfs:domain ?d ; rdfs:range ?r }"""):
    key,source,target = (r[k].value.split("#")[-1] for k in ("p","d","r"))
    triples[key] = (source, target)
# Ordered paths through the schema. Repeat a class where paths share a node.
paths = [("advertisesRole","belongsToField"),("hasEvidence","hasImportance"),
         ("observedSkill","usesTechnology"),("summaryRole","hasCoreCandidate"),
         ("targetsRole","hasCoreCandidate"),("hasRoadmap","hasStep"),
         ("teachesSkill","directPrerequisite")]
parts = [svg.replace("HEIGHT","480")]
for i,(p,q) in enumerate(paths):
    a,b = triples[p]
    middle,c = triples[q]
    assert b == middle
    y = 35 + 68*i
    for x,label in [(100,a),(460,b),(820,c)]:
        parts.append(box(x,y,label))
    for x,label in [(200,p),(560,q)]:
        parts.append(f'<path d="M{x} {y+8}h156" stroke="#53897b" stroke-width="2" marker-end="url(#end)"/><text x="{x+78}" y="{y-4}" class="rel" text-anchor="middle">{label}</text>')
(OUT/"schema.svg").write_text("".join(parts)+"</svg>",encoding="utf-8")
with (ROOT/"data/processed/role_skills.csv").open(encoding="utf-8") as f:
    rows=list(csv.DictReader(f))
parts=[svg.replace("HEIGHT","220")]
for i, threshold in enumerate([40,50,60,75]):
    n=sum(int(r["required_count"])*100 >= threshold*int(r["role_postings"]) for r in rows)
    y=16+i*52
    color="#006956" if threshold==50 else "#91c9ba"
    parts.append(f'<text x="10" y="{y+23}">{threshold}%</text><rect x="92" y="{y}" width="{n*10}" height="32" rx="3" fill="{color}"/><text x="{108+n*10}" y="{y+23}" class="strong">{n} pairs</text>')
(OUT/"sensitivity.svg").write_text("".join(parts)+"</svg>",encoding="utf-8")

# Trace the two real Python observations to their common skill and distinct postings.
populated = Store()
populated.load(path=ROOT / "ontology/careergraph_populated.owl", format=RdfFormat.RDF_XML)
evidence = list(populated.query("""
PREFIX cg: <https://example.org/careergraph/ontology#>
SELECT ?ev ?post ?company ?importance ?skill ?name WHERE {
  VALUES ?ev { <https://example.org/careergraph/evidence/PK024-PythonProgramming>
               <https://example.org/careergraph/evidence/PK033-PythonProgramming> }
  ?ev cg:evidenceFor ?post ; cg:observedSkill ?skill ; cg:hasImportance ?importance .
  ?skill cg:skillName ?name .
  ?post cg:postedBy/cg:companyName ?company .
} ORDER BY ?post
"""))
assert len(evidence) == 2 and evidence[0]["skill"] == evidence[1]["skill"]
parts = [svg.replace("HEIGHT","306"), box(460,153,evidence[0]["name"].value)]
for i,row in enumerate(evidence):
    y = 32 + i*242
    post = row["post"].value.rsplit("/",1)[1]
    level = row["importance"].value.rsplit("/",1)[1].split("#")[-1]
    parts += [box(100,y,post), box(460,y,post+" evidence"), box(820,y,level)]
    parts.append(f'<text x="100" y="{y+(45 if not i else -32)}" text-anchor="middle">{escape(row["company"].value)}</text>')
    for a,b,label in [(362,201,"evidenceFor"),(558,719,"hasImportance")]:
        parts.append(f'<path d="M{a} {y+8}H{b}" stroke="#53897b" stroke-width="2" marker-end="url(#end)"/><text x="{(a+b)/2}" y="{y-4}" class="rel" text-anchor="middle">{label}</text>')
    direction = 1 if i == 0 else -1
    parts.append(f'<path d="M460 {y+20*direction}V{153-22*direction}" stroke="#53897b" stroke-width="2" marker-end="url(#end)"/><text x="475" y="{(y+153)/2+4}" class="rel">observedSkill</text>')
(OUT/"evidence.svg").write_text("".join(parts)+"</svg>",encoding="utf-8")

# Draw a second view of the schema and of the specific linked resources.
populated.load(path=ROOT/"rdf/external.ttl",format=RdfFormat.TURTLE)
prefixes = """PREFIX cg: <https://example.org/careergraph/ontology#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX schema: <https://schema.org/>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX dct: <http://purl.org/dc/terms/>
PREFIX role: <https://example.org/careergraph/role/>
PREFIX tech: <https://example.org/careergraph/technology/>
PREFIX job: <https://example.org/careergraph/posting/>
"""
links=[
    ("cg:JobPosting","rdfs:subClassOf","schema:JobPosting","schema:JobPosting"),
    ("cg:Company","rdfs:subClassOf","schema:Organization","schema:Organization"),
    ("cg:City","rdfs:subClassOf","schema:City","schema:City"),
    ("cg:JobRole","rdfs:subClassOf","skos:Concept","skos:Concept"),
    ("cg:Skill","rdfs:subClassOf","skos:Concept","skos:Concept"),
    ("cg:ComputingField","rdfs:subClassOf","skos:Concept","skos:Concept"),
    ("job:PK024","dct:source","?url","Game District vacancy"),
    ("role:FullStackDeveloper","skos:broadMatch","<http://data.europa.eu/esco/occupation/f2b15a0e-e65a-438a-affb-29b9d50b77d1>","ESCO software developer"),
    ("tech:Python","owl:sameAs","<http://www.wikidata.org/entity/Q28865>","Wikidata Q28865"),
    ("tech:Python","owl:sameAs","<http://dbpedia.org/resource/Python_(programming_language)>","DBpedia Python language")
]
parts=[svg.replace("HEIGHT","620")]
for i,(s,p,o,label) in enumerate(links):
    assert bool(populated.query(prefixes+f"ASK {{ {s} {p} {o} }}")), (s,p,o)
    y=58+56*i+(25 if i>=6 else 0)
    if i in (0,6):
        heading="Class hierarchy" if i==0 else "Individual links"
        parts.append(f'<text x="5" y="{y-34}" class="strong">{heading}</text>')
    for x,t,color in [(2,s,"#dff3eb"),(580,label,"#e6edf6")]:
        parts.append(f'<rect x="{x}" y="{y-20}" width="334" height="40" rx="7" fill="{color}"/><text x="{x+167}" y="{y+6}" text-anchor="middle" class="strong">{escape(t)}</text>')
    parts.append(f'<path d="M338 {y+8}H575" stroke="#53897b" stroke-width="2" marker-end="url(#end)"/><text x="458" y="{y-3}" class="rel" text-anchor="middle">{p}</text>')
(OUT/"linked-model.svg").write_text("".join(parts)+"</svg>",encoding="utf-8")
