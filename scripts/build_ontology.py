"""Build self-contained OWL 2 ontologies from the validated CareerGraph CSVs."""
import csv
import re
from pathlib import Path
from urllib.parse import quote

from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.collection import Collection
from rdflib.compare import to_canonical_graph
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SKOS, XSD

import dataset

OUT = dataset.DATA.parent / "ontology"
BASE = "https://example.org/careergraph/"
CG = Namespace(BASE + "ontology#")
SCHEMA = Namespace("https://schema.org/")
LEVELS = ("Entry", "Mid", "Senior", "Lead", "Staff", "Principal")
MODES = ("Hybrid", "Onsite", "Remote")
EXAMPLES = {"PK010", "PK024", "PK033", "PK043"}


class ExportGraph(Graph):
    """Stable output order for version control, including anonymous OWL expressions."""

    def subjects(self, *args, **kwargs):
        return iter(sorted(set(super().subjects(*args, **kwargs))))

    def predicate_objects(self, *args, **kwargs):
        return iter(sorted(super().predicate_objects(*args, **kwargs)))


def resource(kind, key):
    return URIRef(BASE + kind + "/" + quote(key, safe=""))


def words(key):
    return re.sub(r"(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])", " ", key)


def rows(name):
    with (dataset.DATA / (name + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def note(g, node, message):
    g.add((node, RDFS.comment, Literal(message, lang="en")))


def rdf_list(g, members):
    head = BNode()
    Collection(g, head, members)
    return head


def individual(g, node, cls, label):
    g.add((node, RDF.type, OWL.NamedIndividual))
    g.add((node, RDF.type, cls))
    g.add((node, RDFS.label, Literal(label, lang="en")))
    return node


def different(g, nodes):
    if len(nodes) > 1:
        group = BNode()
        g.add((group, RDF.type, OWL.AllDifferent))
        g.add((group, OWL.distinctMembers, rdf_list(g, nodes)))


def schema(categories, variant):
    g = Graph(bind_namespaces="none")
    for prefix, ns in (("cg", CG), ("rdf", RDF), ("rdfs", RDFS), ("owl", OWL),
                       ("xsd", XSD), ("dcterms", DCTERMS), ("schema", SCHEMA), ("skos", SKOS)):
        g.bind(prefix, ns)
    ontology = URIRef(BASE + variant)
    g.add((ontology, RDF.type, OWL.Ontology))
    g.add((ontology, RDFS.label, Literal("CareerGraph | " + variant, lang="en")))
    note(g, ontology, {
        "schema": "CareerGraph schema. Controlled individuals and their enumeration axioms are in the two instance files.",
        "populated": "Pakistan computing vacancies. Core candidates summarize the sample and need review before use as requirements.",
        "annotated": "Four selected real ads and a fictional student exercise. Role statistics use the full sample.",
    }[variant])
    g.add((DCTERMS.source, RDF.type, OWL.AnnotationProperty))
    for external in (SCHEMA.JobPosting, SCHEMA.Organization, SCHEMA.City, SKOS.Concept):
        g.add((external, RDF.type, OWL.Class))
    g.add((SKOS.broadMatch, RDF.type, OWL.ObjectProperty))

    def cls(name, parent=None, description=None):
        node = CG[name]
        g.add((node, RDF.type, OWL.Class))
        g.add((node, RDFS.label, Literal(words(name), lang="en")))
        if parent:
            g.add((node, RDFS.subClassOf, parent))
        if description:
            note(g, node, description)
        return node

    cls("JobPosting", SCHEMA.JobPosting, "One distinct advertisement in the source sample.")
    cls("EntryLevelPosting", CG.JobPosting)
    cls("Company", SCHEMA.Organization)
    cls("City", SCHEMA.City)
    cls("JobRole", SKOS.Concept, "A normalized career track shared by multiple postings.")
    cls("Skill", SKOS.Concept, "A capability, including an ability to use a specific technology.")
    cls("ComputingField", SKOS.Concept)
    cls("SkillEvidence", description="One posting and skill pair with its interpreted importance.")
    cls("RoleSkillSummary", description="Counts for one role and skill over all sampled ads for that role.")
    cls("PrerequisiteAdvice", description="A sourced learning sequence for a particular study route.")
    for name in ("ExperienceLevel", "Importance", "WorkMode", "Technology", "Student",
                 "LearningRoadmap", "RoadmapStep"):
        cls(name)
    for name in ("ProgrammingLanguage", "Framework", "Tool", "Platform", "Library", "DatabaseSystem"):
        cls(name, CG.Technology)
    cls("TechnicalSkill", CG.Skill)
    for category in sorted(categories):
        cls(category, CG.Skill if category == "SoftSkill" else CG.TechnicalSkill)
    g.add((CG.TechnicalSkill, OWL.disjointWith, CG.SoftSkill))
    g.add((CG.Skill, OWL.disjointWith, CG.Technology))
    g.add((CG.JobPosting, OWL.disjointWith, CG.JobRole))

    def prop(name, domain, target, *kinds, description=None):
        is_data = str(target).startswith(str(XSD))
        p = CG[name]
        g.add((p, RDF.type, OWL.DatatypeProperty if is_data else OWL.ObjectProperty))
        g.add((p, RDFS.domain, domain))
        g.add((p, RDFS.range, target))
        for kind in kinds:
            g.add((p, RDF.type, kind))
        if description:
            note(g, p, description)

    func = OWL.FunctionalProperty
    inv = OWL.InverseFunctionalProperty
    prop("advertisesRole", CG.JobPosting, CG.JobRole, func)
    prop("postedBy", CG.JobPosting, CG.Company, func)
    prop("locatedIn", CG.JobPosting, CG.City)
    prop("hasExperienceLevel", CG.JobPosting, CG.ExperienceLevel, func)
    prop("hasWorkMode", CG.JobPosting, CG.WorkMode, func)
    prop("belongsToField", CG.JobRole, CG.ComputingField)
    prop("mentionsSkill", CG.JobPosting, CG.Skill, description="Includes options and incidental mentions.")
    prop("requiresSkill", CG.JobPosting, CG.Skill, description="Only Required annotations of a specific posting.")
    g.add((CG.requiresSkill, RDFS.subPropertyOf, CG.mentionsSkill))
    prop("hasEvidence", CG.JobPosting, CG.SkillEvidence, inv,
         description="Each annotation belongs to a single posting.")
    prop("evidenceFor", CG.SkillEvidence, CG.JobPosting, func)
    g.add((CG.hasEvidence, OWL.inverseOf, CG.evidenceFor))
    prop("observedSkill", CG.SkillEvidence, CG.Skill, func)
    prop("hasImportance", CG.SkillEvidence, CG.Importance, func)
    prop("summaryRole", CG.RoleSkillSummary, CG.JobRole, func)
    prop("summarySkill", CG.RoleSkillSummary, CG.Skill, func)
    prop("hasCoreCandidate", CG.JobRole, CG.Skill,
         description="Required by at least half the sampled ads for this role. A provisional signal.")
    prop("usesTechnology", CG.Skill, CG.Technology)
    prop("directPrerequisite", CG.Skill, CG.Skill)
    prop("hasPrerequisite", CG.Skill, CG.Skill, OWL.TransitiveProperty)
    g.add((CG.directPrerequisite, RDFS.subPropertyOf, CG.hasPrerequisite))
    prop("learningTarget", CG.PrerequisiteAdvice, CG.Skill, func)
    prop("priorSkill", CG.PrerequisiteAdvice, CG.Skill, func)
    prop("hasSkill", CG.Student, CG.Skill)
    prop("targetsRole", CG.Student, CG.JobRole)
    prop("hasRoadmap", CG.Student, CG.LearningRoadmap, inv,
         description="Each personalized plan has a single owner.")
    prop("hasStep", CG.LearningRoadmap, CG.RoadmapStep)
    prop("teachesSkill", CG.RoadmapStep, CG.Skill, func)

    for name in ("jobTitle", "locationText", "collectedOn", "firstPublished"):
        prop(name, CG.JobPosting, XSD.string, func)
    for name in ("minYears", "maxYears"):
        prop(name, CG.JobPosting, XSD.decimal, func)
    prop("companyName", CG.Company, XSD.string, func)
    prop("countryCode", CG.City, XSD.string, func)
    prop("skillName", CG.Skill, XSD.string, func)
    prop("stepIndex", CG.RoadmapStep, XSD.positiveInteger, func)
    prop("rationale", CG.PrerequisiteAdvice, XSD.string, func)
    for name in ("rolePostings", "requiredCount", "preferredCount", "optionCount", "mentionedCount"):
        prop(name, CG.RoleSkillSummary, XSD.nonNegativeInteger, func)
    prop("requiredShare", CG.RoleSkillSummary, XSD.decimal, func)
    prop("coreCandidate", CG.RoleSkillSummary, XSD.boolean, func)

    def restriction(p, op, value, on_class=None):
        r = BNode()
        g.add((r, RDF.type, OWL.Restriction))
        g.add((r, OWL.onProperty, p))
        g.add((r, op, value))
        if on_class:
            g.add((r, OWL.onClass, on_class))
        return r

    def some(p, target):
        return restriction(p, OWL.someValuesFrom, target)

    def define(name, parent, *members, op=OWL.intersectionOf):
        target = cls(name, parent)
        expr = BNode()
        g.add((expr, RDF.type, OWL.Class))
        g.add((expr, op, rdf_list(g, members)))
        g.add((target, OWL.equivalentClass, expr))

    for subject, props in (
        (CG.JobPosting, [CG.advertisesRole, CG.postedBy]),
        (CG.SkillEvidence, [CG.observedSkill, CG.evidenceFor, CG.hasImportance]),
        (CG.RoleSkillSummary, [CG.summaryRole, CG.summarySkill]),
        (CG.PrerequisiteAdvice, [CG.learningTarget, CG.priorSkill]),
        (CG.RoadmapStep, [CG.teachesSkill]),
    ):
        for p in props:
            g.add((subject, RDFS.subClassOf, restriction(
                p, OWL.cardinality, Literal(1, datatype=XSD.nonNegativeInteger))))
    define("MultiSkillRole", CG.JobRole, CG.JobRole, restriction(
        CG.hasCoreCandidate, OWL.minQualifiedCardinality, Literal(3, datatype=XSD.nonNegativeInteger), CG.Skill))
    define("MLRole", CG.JobRole, CG.JobRole, some(CG.hasCoreCandidate, CG.MLSkill))
    define("DataSkill", CG.TechnicalSkill, CG.DataAnalysisSkill, CG.DataEngineeringSkill, op=OWL.unionOf)
    define("DataRole", CG.JobRole, CG.JobRole, some(CG.hasCoreCandidate, CG.DataSkill))
    define("DataOrMLRole", CG.JobRole, CG.DataRole, CG.MLRole, op=OWL.unionOf)
    define("FullStackRole", CG.JobRole, CG.JobRole, some(CG.hasCoreCandidate, CG.FrontendSkill),
           some(CG.hasCoreCandidate, CG.BackendSkill))
    define("TechnicalPosting", CG.JobPosting, CG.JobPosting, some(CG.requiresSkill, CG.TechnicalSkill))
    define("TechnicalOnlyPosting", CG.JobPosting, CG.TechnicalPosting,
           restriction(CG.requiresSkill, OWL.allValuesFrom, CG.TechnicalSkill))
    note(g, CG.TechnicalOnlyPosting, "Needs positive evidence that all requirements are technical. Missing data cannot establish this.")
    complement = BNode()
    g.add((complement, RDF.type, OWL.Class))
    g.add((complement, OWL.complementOf, CG.TechnicalSkill))
    define("NonTechnicalSkill", CG.Skill, CG.Skill, complement)
    define("CoreSummary", CG.RoleSkillSummary, CG.RoleSkillSummary,
           restriction(CG.coreCandidate, OWL.hasValue, Literal(True)))
    return g


def vocabulary(g):
    for cls, values in [(CG.ExperienceLevel, LEVELS), (CG.Importance, dataset.LABELS), (CG.WorkMode, MODES)]:
        members = [individual(g, CG[key], cls, key) for key in values]
        expression = BNode()
        g.add((expression, RDF.type, OWL.Class))
        g.add((expression, OWL.oneOf, rdf_list(g, members)))
        g.add((cls, OWL.equivalentClass, expression))
        different(g, members)
    entry = CG.EntryLevelPosting
    expr = BNode()
    g.add((expr, RDF.type, OWL.Restriction))
    g.add((expr, OWL.onProperty, CG.hasExperienceLevel))
    g.add((expr, OWL.hasValue, CG.Entry))
    g.add((entry, OWL.equivalentClass, expr))


# Curated mapping from skill IDs to technology identities, separate from observed ads.
TECHNOLOGIES = {
    "ProgrammingLanguage": "PythonProgramming CSharp Java JavaScript Go R Swift PHP TypeScript Kotlin DartProgramming Bash",
    "Framework": "Angular Django FastAPI Flask Flutter NextJS Spring Vue DotNet PyTorch TensorFlow",
    "Tool": "Git Docker Jenkins Terraform Ansible Postman Jira Excel Tableau PowerBI Airflow Playwright Cypress Selenium",
    "Library": "React Pandas NumPy Keras LangChain",
    "Platform": "AWS Azure GoogleCloud Kubernetes Firebase Android",
    "DatabaseSystem": "MySQL MongoDB Redis PostgreSQL SQLServer Snowflake Redshift",
}
TECH_NAMES = {"PythonProgramming": "Python", "CSharp": "C#", "DartProgramming": "Dart",
              "DotNet": ".NET", "NextJS": "Next.js", "Spring": "Spring Boot", "Vue": "Vue.js",
              "PowerBI": "Power BI", "SQLServer": "SQL Server", "GoogleCloud": "Google Cloud"}
WIKIDATA = {"PythonProgramming": "Q28865", "JavaScript": "Q2005", "Java": "Q251",
            "R": "Q206904", "Docker": "Q15206305"}
ESCO_DEVELOPER = URIRef("http://data.europa.eu/esco/occupation/f2b15a0e-e65a-438a-affb-29b9d50b77d1")


def put(g, subject, prop, value):
    if value == "":
        return
    dtype = g.value(prop, RDFS.range, any=False)
    if dtype is None:
        raise ValueError(prop)
    g.add((subject, prop, Literal(value, datatype=dtype)))


def populate(g, skills, example):
    vocabulary(g)
    postings = [r for r in rows("raw/postings") if not example or r["posting_id"] in EXAMPLES]
    ids = {r["posting_id"] for r in postings}
    companies = {r["company_id"] for r in postings}
    roles = {r["role_id"] for r in postings}
    observations = [r for r in rows("processed/posting_skills") if r["posting_id"] in ids]
    summaries = [r for r in rows("processed/role_skills") if r["role_id"] in roles
                 and (not example or r["core_candidate"] == "true")]
    used = {r["skill_id"] for r in observations + summaries}
    advice = rows("processed/prerequisites")
    if example:
        # Include the transitive prerequisite set for the selected skills.
        previous = set()
        while previous != used:
            previous = used.copy()
            used.update(r["prerequisite_id"] for r in advice if r["skill_id"] in previous)
        advice = [r for r in advice if r["skill_id"] in used]
    else:
        used = {r["skill_id"] for r in skills}

    for row in rows("processed/companies"):
        if row["company_id"] in companies:
            company = individual(g, resource("company", row["company_id"]), CG.Company, row["company_name"])
            put(g, company, CG.companyName, row["company_name"])
    for row in rows("processed/roles"):
        if row["role_id"] in roles:
            role = individual(g, resource("role", row["role_id"]), CG.JobRole, row["role_name"])
            field = individual(g, resource("field", row["field_id"]), CG.ComputingField, words(row["field_id"]))
            g.add((role, CG.belongsToField, field))
            if row["role_id"] in {"FullStackDeveloper", "BackendDeveloper", "MobileDeveloper"}:
                g.add((role, SKOS.broadMatch, ESCO_DEVELOPER))

    for row in skills:
        if row["skill_id"] in used:
            skill = individual(g, resource("skill", row["skill_id"]), CG[row["category"]], row["skill_name"])
            put(g, skill, CG.skillName, row["skill_name"])
    different(g, [resource("skill", key) for key in sorted(used)])
    for kind, keys in TECHNOLOGIES.items():
        for key in keys.split():
            if key in used:
                name = TECH_NAMES.get(key, key)
                tech = individual(g, resource("technology", name), CG[kind], name)
                g.add((resource("skill", key), CG.usesTechnology, tech))
                if key in WIKIDATA:
                    g.add((tech, OWL.sameAs, URIRef("http://www.wikidata.org/entity/" + WIKIDATA[key])))

    for row in postings:
        pid = row["posting_id"]
        job = individual(g, resource("posting", pid), CG.JobPosting, f"{pid} | {row['title']}")
        g.add((job, CG.advertisesRole, resource("role", row["role_id"])))
        g.add((job, CG.postedBy, resource("company", row["company_id"])))
        g.add((job, DCTERMS.source, URIRef(row["source_url"])))
        if row["notes"]:
            note(g, job, row["notes"])
        for field, prop, allowed in (("experience_level", CG.hasExperienceLevel, LEVELS),
                                     ("work_mode", CG.hasWorkMode, MODES)):
            if row[field]:
                dataset.check(row[field] in allowed, row)
                g.add((job, prop, CG[row[field]]))
        for field, prop in (("title", CG.jobTitle), ("location_text", CG.locationText),
                            ("collected_on", CG.collectedOn), ("first_published", CG.firstPublished),
                            ("min_years", CG.minYears), ("max_years", CG.maxYears)):
            put(g, job, prop, row[field])
    for row in rows("processed/posting_locations"):
        if row["posting_id"] in ids:
            city = individual(g, resource("city", row["city"]), CG.City, row["city"])
            put(g, city, CG.countryCode, row["country_code"])
            g.add((resource("posting", row["posting_id"]), CG.locatedIn, city))

    for row in observations:
        pid, sid, importance = row["posting_id"], row["skill_id"], row["importance"]
        job, skill = resource("posting", pid), resource("skill", sid)
        evidence = individual(g, resource("evidence", pid + "-" + sid), CG.SkillEvidence,
                              f"{pid} | {sid} | {importance}")
        g.add((job, CG.hasEvidence, evidence))
        g.add((evidence, CG.evidenceFor, job))
        g.add((evidence, CG.observedSkill, skill))
        g.add((evidence, CG.hasImportance, CG[importance]))
        g.add((job, CG.mentionsSkill, skill))
        if importance == "Required":
            g.add((job, CG.requiresSkill, skill))

    for row in summaries:
        rid, sid = row["role_id"], row["skill_id"]
        role, skill = resource("role", rid), resource("skill", sid)
        summary = individual(g, resource("summary", rid + "-" + sid), CG.RoleSkillSummary,
                             f"{rid} | {sid} | {row['required_count']}/{row['role_postings']}")
        g.add((summary, CG.summaryRole, role))
        g.add((summary, CG.summarySkill, skill))
        for field in dataset.HEADER[2:]:
            key, rest = field.split("_")
            put(g, summary, CG[key + rest.title()], row[field])
        if row["core_candidate"] == "true":
            g.add((role, CG.hasCoreCandidate, skill))

    for row in advice:
        sid, prior = row["skill_id"], row["prerequisite_id"]
        node = individual(g, resource("advice", sid + "-" + prior), CG.PrerequisiteAdvice,
                          f"Learn {prior} before {sid}")
        g.add((node, DCTERMS.source, URIRef(row["source_url"])))
        put(g, node, CG.rationale, row["rationale"])
        skill, predecessor = resource("skill", sid), resource("skill", prior)
        g.add((node, CG.learningTarget, skill))
        g.add((node, CG.priorSkill, predecessor))
        g.add((skill, CG.directPrerequisite, predecessor))


def annotate(g):
    # These notes are deliberately specific to the four selected ads.
    comments = {
        "posting/PK010": "Careem invites new graduates. AWS is preferred while Java appears in the stack.",
        "posting/PK024": "Game District requires Python and SQL. Deep learning is desirable.",
        "posting/PK033": "10Pearls allows alternatives to Python. This is an Option observation.",
        "posting/PK043": "Abacus lists Angular and .NET for a junior role. Docker is optional.",
        "role/AIMLEngineer": "Six of seven ads require Python. Another accepts alternatives.",
        "role/FullStackDeveloper": "The sample contains both React and API integration as core candidates.",
        "role/BackendDeveloper": "Careem's graduate example PK010 belongs to this normalized role.",
        "skill/PythonProgramming": "A capability to write Python code. The Python language has its own identity.",
        "skill/Communication": "Soft skill used to demonstrate the complement of TechnicalSkill within Skill.",
        "skill/MachineLearning": "The selected learning route starts with statistics and Python.",
        "skill/ModelEvaluation": "A direct dependency on machine learning implies an indirect dependency on statistics.",
        "technology/Python": "Language linked to Wikidata Q28865. Its corresponding skill is Python programming.",
    }
    for path, message in comments.items():
        node = URIRef(BASE + path)
        dataset.check((node, RDF.type, OWL.NamedIndividual) in g, path)
        note(g, node, message)
    student = individual(g, resource("student", "Demo01"), CG.Student, "Demo student (fictional)")
    note(g, student, "Fictional profile for query practice. No student records were collected.")
    g.add((student, CG.targetsRole, resource("role", "AIMLEngineer")))
    for key in ("PythonProgramming", "SQL", "Communication"):
        g.add((student, CG.hasSkill, resource("skill", key)))
    plan = individual(g, resource("roadmap", "Demo01"), CG.LearningRoadmap, "Model evaluation practice plan")
    g.add((student, CG.hasRoadmap, plan))
    for index, key in enumerate(("Statistics", "MachineLearning", "ModelEvaluation"), 1):
        step = individual(g, resource("step", f"Demo01-{index}"), CG.RoadmapStep, f"Step {index} | {key}")
        g.add((plan, CG.hasStep, step))
        g.add((step, CG.teachesSkill, resource("skill", key)))
        put(g, step, CG.stepIndex, index)


def main():
    expected = dataset.build()
    with dataset.OUTPUT.open(encoding="utf-8-sig", newline="") as f:
        dataset.check(list(csv.reader(f)) == expected, "Run python scripts/dataset.py --write first.")
    skills = rows("processed/skills")
    OUT.mkdir(exist_ok=True)
    for variant, filename in (("schema", "careergraph.owl"), ("populated", "careergraph_populated.owl"),
                              ("annotated", "annotated_individuals.owl")):
        g = schema({r["category"] for r in skills}, variant)
        if variant != "schema":
            populate(g, skills, variant == "annotated")
        if variant == "annotated":
            annotate(g)
        stable = ExportGraph(bind_namespaces="none")
        for prefix, ns in g.namespaces():
            stable.bind(prefix, ns)
        stable += to_canonical_graph(g)
        xml = stable.serialize(format="xml", encoding="utf-8")
        # Check serialization before replacing the generated file.
        check = Graph().parse(data=xml, format="xml")
        dataset.check(len(check) == len(g), filename)
        (OUT / filename).write_bytes(xml)
        print(f"{filename}: {len(g)} triples, {len(set(g.subjects(RDF.type, OWL.NamedIndividual)))} named individuals")


if __name__ == "__main__":
    main()
