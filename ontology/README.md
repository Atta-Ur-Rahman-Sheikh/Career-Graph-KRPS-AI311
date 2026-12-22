# CareerGraph in Protégé

Open **careergraph_populated.owl** with File → Open. Each file is self-contained RDF/XML. Open one at a time in an empty workspace. Importing all three together would mix the fictional profile and teaching examples into the Pakistan dataset.

| File | Contents |
|---|---|
| [careergraph.owl](careergraph.owl) | Schema only. Zero individuals. Use this for the class hierarchy and property definitions. |
| [careergraph_populated.owl](careergraph_populated.owl) | Complete graph with 44 ads, 13 companies, 8 roles, 148 skills, 659 observations, 321 role summaries and 28 sourced learning recommendations. No student data. |
| [annotated_individuals.owl](annotated_individuals.owl) | Four real ads (PK010, PK024, PK033 and PK043) with related evidence, selected full-sample summaries, 13 individually commented examples and a fictional student with a three-step learning plan. |

The annotated file is a teaching subset. Its role statistics have the same denominators as the full sample. Do not recalculate them using just the four examples.

## Five-minute reasoning demonstration

1. Open the annotated file. Select HermiT in the Reasoner menu, then start the reasoner. Allow classification to finish. Use the inferred hierarchy or the DL Query tab for the following checks. If you use DL Query, request instances. The expressions below use short IRI names. With the default Protégé 5.6.9 renderer the tested prerequisite query is `cg:hasPrerequisite value Statistics`. With the label renderer, choose the matching labels using autocomplete.
2. Find Full Stack Developer. Its asserted type is JobRole. The role has React and API integration among its candidate skills. The reasoner infers FullStackRole because the candidates include both a FrontendSkill and a BackendSkill.
3. Find Communication. SoftSkill is disjoint with TechnicalSkill. The complement definition makes Communication a NonTechnicalSkill. An unclassified skill would remain unknown.
4. Find job PK033. Python is an Option there. Compare PK024, which explicitly requires it. Inspect the two SkillEvidence nodes. Both jobs mention Python, while only one has the requiresSkill relationship to Python programming.
5. Inspect ModelEvaluation. It directly depends on MachineLearning, which depends on Statistics and PythonProgramming. The transitive property establishes both indirect prerequisites. The fictional student already has Python programming, so the example roadmap begins with Statistics.

| DL query | Expected example |
|---|---|
| `FullStackRole` | FullStackDeveloper |
| `MLRole and MultiSkillRole` | AIMLEngineer |
| `EntryLevelPosting` | PK010 and PK043 in the annotated file |
| `NonTechnicalSkill` | Communication |
| `hasPrerequisite value Statistics` | MachineLearning, ModelEvaluation and ModelTraining |
| `CoreSummary` | AIMLEngineer-PythonProgramming |

The full version also infers DataRole and DataOrMLRole for DataEngineer. The Python checker exercises a contradiction by assigning Skill to the Python language in memory. HermiT rejects it because Skill and Technology are disjoint. The files remain consistent.

## Conceptual model

```mermaid
flowchart LR
    J[JobPosting] -->|postedBy| C[Company]
    J -->|locatedIn| L[City]
    J -->|advertisesRole| R[JobRole]
    J -->|hasExperienceLevel| E[ExperienceLevel]
    J -->|hasWorkMode| W[WorkMode]
    J -->|hasEvidence| O[SkillEvidence]
    O -->|hasImportance| I[Importance]
    O -->|observedSkill| S[Skill]
    J -->|mentionsSkill / requiresSkill| S
    R -->|belongsToField| F[ComputingField]
    R -->|hasCoreCandidate| S
    B[RoleSkillSummary] -->|summaryRole| R
    B -->|summarySkill| S
    S -->|directPrerequisite| S
    P[PrerequisiteAdvice] -->|learningTarget / priorSkill| S
    S -->|usesTechnology| T[Technology]
    A[Student] -->|hasSkill| S
    A -->|targetsRole| R
    A -->|hasRoadmap| M[LearningRoadmap]
    M -->|hasStep| N[RoadmapStep]
    N -->|teachesSkill| S
    T -.->|owl:sameAs| WD[Wikidata e.g. Python Q28865]
    R -.->|skos:broadMatch| ES[ESCO software developer 2512.4]
```

## Course requirements

The shared schema has **48 local classes, 25 local object properties and 18 datatype properties**. External vocabulary terms are excluded from the counts.

| Requirement | Implementation |
|---|---|
| Enumeration of individuals | ExperienceLevel, WorkMode and Importance use owl:oneOf with explicitly different members. The enumerations and the Entry-specific equivalent class appear in both files with individuals. The strictly empty schema retains the classes and property ranges without nominal values. |
| Cardinality | MultiSkillRole is a JobRole with at least three distinct Skill fillers for hasCoreCandidate. Skill individuals are declared different. Each posting has exactly one primary role and company. |
| Class restriction | TechnicalPosting requires some TechnicalSkill. TechnicalOnlyPosting also restricts all required skills to TechnicalSkill. OWL cannot infer closure from a finite list of recorded skills. |
| Union | DataOrMLRole is DataRole or MLRole. DataSkill unites analysis and data engineering skills. |
| Intersection | FullStackRole combines JobRole and two existential restrictions for frontend and backend skills. |
| Complement | NonTechnicalSkill is Skill intersected with the complement of TechnicalSkill. |
| Functional | A posting has at most one normalized experience level. It can have several cities. |
| Inverse functional | hasEvidence assigns each observation to one posting. hasRoadmap assigns each personal plan to one owner. |
| Ranges | Every local property has a declared domain and range. For example, postedBy points to Company, observedSkill to Skill and advertisesRole to JobRole. |
| Reasoning and consistency | OWLAPI checked the OWL 2 DL profile. HermiT classified the files and found no unsatisfiable named classes. The checker repeats the inference and consistency tests. |

## Modelling decisions

- Vocabulary IRIs start with `https://example.org/careergraph/ontology#`. Individual IRIs use a type and stable ID, for example `https://example.org/careergraph/posting/PK024`. The example.org base is a project placeholder. Choose a domain you control before publishing linked data.
- Roles and skills specialize skos:Concept. JobPosting, Company and City specialize the corresponding Schema.org JobPosting, Organization and City classes. Individual source pages are recorded with dcterms:source. External vocabularies are referenced without downloading imports.
- Every ad-to-skill pair has a SkillEvidence node. Only Required observations become requiresSkill assertions on a **posting**. Role-level hasCoreCandidate is a separate frequency signal at 50% or more, producing 60 links across eight roles. RoleSkillSummary preserves the counts, shares and flags. Avoid treating candidates as universal hiring conditions.
- Missing experience and work mode remain unknown. Dates use ISO calendar strings so the graph does not invent time-of-day information. Numeric experience uses decimals, including half a year.
- Direct prerequisites are curated learning suggestions. Their sources and rationales are on PrerequisiteAdvice. Use the direct edges for ordering. Use the transitive superproperty for reachability.
- Technology mappings are a curated subset. Five technology individuals link to Wikidata, including [Python](https://www.wikidata.org/wiki/Q28865) and [Docker](https://www.wikidata.org/wiki/Q15206305). Backend, mobile and full stack developer roles link to the broader [ESCO software developer concept](https://esco.ec.europa.eu/en/classification/occupation?uri=http%3A%2F%2Fdata.europa.eu%2Fesco%2Foccupation%2Ff2b15a0e-e65a-438a-affb-29b9d50b77d1). None of the ability nodes are declared identical to software products.
- The four selected ad examples, a demo student and the plan illustrate explanations. Courses, certifications and qualifications were not extracted as structured tables. They are outside this version.

## Rebuild and verify

The OWL files open without Python. Rebuilding uses Python and RDFLib. The full checker also requires Java on PATH and Owlready2. Run these commands from the project root.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r ontology/requirements.txt
.\.venv\Scripts\python.exe scripts/dataset.py
.\.venv\Scripts\python.exe scripts/build_ontology.py
.\.venv\Scripts\python.exe scripts/check_ontology.py
```

Use `--no-reasoner` on the checker to run only the RDF and CSV tests. Generation replaces all three OWL files. Preserve manual Protégé changes in a separate copy or implement them in the builder. The curated examples and notes correspond to the December 2026 sample and should be reviewed if source data changes.

For the rest of the course project, document your own Protégé views, publish the graph through a SPARQL endpoint and run the competency questions locally and through federation. The OWL files do not deploy a service.

## Integrity constraints and optional rule

Run `python scripts/validate_graph.py` after installing the ontology requirements. It compares the asserted Turtle export to the populated OWL plus external links, accounting for blank node identifiers, plain string syntax and numeric representations. It also checks posting metadata, observation ownership, summaries, prerequisite advice and cycles against shapes.ttl. These constraints apply to recorded values.

Run `python scripts/apply_rule.py` for the optional SHACL-AF example. A student with a recorded skill that appears in a role’s candidate set receives a demo:partialMatch assertion. The script checks the result against set intersection and repeats with an empty profile. It never saves those assertions to the OWL files.
