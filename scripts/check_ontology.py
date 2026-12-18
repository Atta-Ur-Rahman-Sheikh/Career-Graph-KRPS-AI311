"""Compare serialized facts with CSV inputs, then run HermiT through Owlready2."""
import argparse
from collections import Counter

from rdflib import Graph, Literal, URIRef
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, XSD

from build_ontology import BASE, CG, EXAMPLES, OUT, resource, rows
from dataset import check


def nodes(g, cls):
    return set(g.subjects(RDF.type, cls))


def require(g, subject, predicate, obj):
    check((subject, predicate, obj) in g, f"Missing {subject} {predicate} {obj}")


def verify_csv(g):
    postings = rows("raw/postings")
    check(len(nodes(g, CG.JobPosting)) == len(postings), "Unexpected posting count")
    for row in postings:
        job = resource("posting", row["posting_id"])
        require(g, job, CG.advertisesRole, resource("role", row["role_id"]))
        require(g, job, CG.postedBy, resource("company", row["company_id"]))
        require(g, job, DCTERMS.source, URIRef(row["source_url"]))
        level = row["experience_level"]
        check(set(g.objects(job, CG.hasExperienceLevel)) == ({CG[level]} if level else set()), job)
    for row in rows("processed/skills"):
        require(g, resource("skill", row["skill_id"]), RDF.type, CG[row["category"]])
    for row in rows("processed/posting_locations"):
        require(g, resource("posting", row["posting_id"]), CG.locatedIn, resource("city", row["city"]))
    observations = rows("processed/posting_skills")
    check(len(nodes(g, CG.SkillEvidence)) == len(observations), "Unexpected observation count")
    for row in observations:
        pid, sid = row["posting_id"], row["skill_id"]
        job, skill = resource("posting", pid), resource("skill", sid)
        record = resource("evidence", pid + "-" + sid)
        require(g, job, CG.hasEvidence, record)
        require(g, record, CG.observedSkill, skill)
        require(g, record, CG.hasImportance, CG[row["importance"]])
        require(g, job, CG.mentionsSkill, skill)
        check(((job, CG.requiresSkill, skill) in g) == (row["importance"] == "Required"), record)
    summaries = rows("processed/role_skills")
    check(len(nodes(g, CG.RoleSkillSummary)) == len(summaries), "Unexpected summary count")
    for row in summaries:
        rid, sid = row["role_id"], row["skill_id"]
        role, skill = resource("role", rid), resource("skill", sid)
        record = resource("summary", rid + "-" + sid)
        require(g, record, CG.summaryRole, role)
        require(g, record, CG.summarySkill, skill)
        require(g, record, CG.requiredCount, Literal(row["required_count"], datatype=XSD.nonNegativeInteger))
        check(((role, CG.hasCoreCandidate, skill) in g) == (row["core_candidate"] == "true"), record)
    for row in rows("processed/prerequisites"):
        require(g, resource("skill", row["skill_id"]), CG.directPrerequisite, resource("skill", row["prerequisite_id"]))
    check(not nodes(g, CG.Student), "Fictional profile leaked into the sample")


def classify(file, variant, graph):
    import owlready2 as owl
    owl.reasoning.JAVA_MEMORY = 1024
    world = owl.World()
    with file.open("rb") as stream:
        world.get_ontology(BASE + variant).load(fileobj=stream)
    owl.sync_reasoner(world, infer_property_values=variant == "annotated", debug=0)
    check(not list(world.inconsistent_classes()), "Unsatisfiable named classes")
    print("  HermiT consistent. No unsatisfiable named classes.")
    if variant != "schema":
        cases = {
            "role/FullStackDeveloper": ["FullStackRole", "MultiSkillRole"],
            "role/AIMLEngineer": ["MLRole", "DataOrMLRole", "MultiSkillRole"],
            "skill/Communication": ["NonTechnicalSkill"],
            "posting/PK043": ["EntryLevelPosting", "TechnicalPosting"],
            "summary/AIMLEngineer-PythonProgramming": ["CoreSummary"],
        }
        if variant == "populated":
            cases["role/DataEngineer"] = ["DataRole", "DataOrMLRole"]
        for path, classes in cases.items():
            entity = world[BASE + path]
            for cls in classes:
                check((URIRef(BASE + path), RDF.type, CG[cls]) not in graph, "Unexpected asserted class")
                check(world[str(CG[cls])] in entity.INDIRECT_is_a, f"Missing inference {path} -> {cls}")
            print(f"  {path} inferred as {', '.join(classes)}")
    if variant == "annotated":
        prior = world[str(CG.hasPrerequisite)][world[BASE + "skill/ModelEvaluation"]]
        check(world[BASE + "skill/Statistics"] in prior, "Missing indirect prerequisite")
        print("  Model evaluation indirectly depends on statistics.")
        # Deliberate error in this isolated world only. The files are never saved.
        world[BASE + "technology/Python"].is_a.append(world[str(CG.Skill)])
        try:
            owl.sync_reasoner(world, debug=0)
        except owl.OwlReadyInconsistentOntologyError:
            print("  Negative control passed. HermiT rejected a technology typed as a skill.")
        else:
            raise ValueError("The negative control should be inconsistent.")
    world.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-reasoner", action="store_true", help="Only run RDF and CSV checks")
    args = parser.parse_args()
    for variant, name in (("schema", "careergraph.owl"), ("populated", "careergraph_populated.owl"),
                          ("annotated", "annotated_individuals.owl")):
        file = OUT / name
        g = Graph().parse(file, format="xml")
        counts = Counter({kind: sum(str(n).startswith(str(CG)) for n in nodes(g, kind))
                          for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)})
        check(counts[OWL.Class] >= 20 and counts[OWL.ObjectProperty] >= 7 and counts[OWL.DatatypeProperty] >= 7, name)
        print(f"{name}: {len(g)} triples. Local classes, object properties, datatype properties: {list(counts.values())}")
        for axiom in (OWL.intersectionOf, OWL.unionOf, OWL.complementOf, OWL.minQualifiedCardinality,
                      OWL.someValuesFrom, OWL.allValuesFrom):
            check(any(g.subjects(axiom, None)), axiom)
        check(nodes(g, OWL.InverseFunctionalProperty), "Missing inverse functional property")
        check(nodes(g, OWL.FunctionalProperty) & nodes(g, OWL.ObjectProperty), "Missing functional object property")
        if variant == "schema":
            check(not nodes(g, OWL.NamedIndividual), "Individuals in schema")
        else:
            check(len(list(g.subjects(OWL.oneOf, None))) == 3, "Missing enumeration")
        if variant == "populated":
            verify_csv(g)
        if variant == "annotated":
            check(nodes(g, CG.JobPosting) == {resource("posting", pid) for pid in EXAMPLES}, name)
            annotated = nodes(g, OWL.NamedIndividual) & set(g.subjects(RDFS.comment, None))
            check(len(annotated) >= 10, "Insufficient commented examples")
            print(f"  {len(annotated)} individuals with explanatory comments.")
        if not args.no_reasoner:
            classify(file, variant, g)


if __name__ == "__main__":
    main()
