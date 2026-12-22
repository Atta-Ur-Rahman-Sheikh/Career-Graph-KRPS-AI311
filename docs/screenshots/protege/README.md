# Protégé desktop evidence

These seven captures show [careergraph_populated.owl](../../../ontology/careergraph_populated.owl) opened on its own in Protégé Desktop 5.6.9. The [IEEE report](../../CareerGraph-report.pdf) uses crops of the original windows so the relevant assertions remain legible.

| Report figure | Full capture |
| --- | --- |
| 2 · Classification | [Full Stack Role definition](01-definition.jpeg) · [Before HermiT](06-asserted.jpeg) · [After HermiT](07-inferred.jpeg) |
| 3 · Graph validation | [Graph metrics](03-metrics.jpeg) · [DL Query result](08-prerequisites.jpeg) |
| 6 · Python evidence | [PK024 required](04-python-required.jpeg) · [PK033 option](05-python-option.jpeg) |

**Setup** — Open each OWL file on its own using File → Open. They are complete ontologies. Do not import them into one another. Use the toolbar search for entities. In a focused hierarchy pane, Ctrl+F searches that view. If Protégé shows labels, search for “Full Stack Role” instead of FullStackRole. Use the class icon for FullStackRole and the individual icon for FullStackDeveloper.

## A. Schema and class relationships

Open [careergraph_populated.owl](../../../ontology/careergraph_populated.owl) with the reasoner off. The [schema](../../../ontology/careergraph.owl) also contains this class definition.

- [x] **01-definition.jpeg** — Go to Entities → Classes. Expand owl:Thing → skos:Concept → JobRole and select FullStackRole. If the tree is displayed differently, search for the class. In Description, expand Equivalent To. Widen the pane until both hasCoreCandidate restrictions are readable. Expand Skill → TechnicalSkill in the tree if space allows.

- Optional **OntoGraf exploration** — Enable Window → Tabs → OntoGraf. In OntoGraf search for JobPosting and select the local CareerGraph class. Check the IRI ends in ontology#JobPosting, since Schema.org has another JobPosting class. Expand the node with its plus control or a double-click. Show the domain/range relationships. Expand JobRole once if needed. Keep about six to nine nodes, including JobPosting, Company, City, JobRole, SkillEvidence and Skill. Hide unrelated branches and adjust the layout and zoom. Include the edge legend if your version shows one. Save the graph as PNG using the camera/export control, or capture the tab.

  If labels are hidden, describe the key edges in the caption. JobPosting points to Company through postedBy, to JobRole through advertisesRole and to SkillEvidence through hasEvidence. Use the schema file for a class-only view.

## B. Loaded graph and real evidence

Keep the populated file open.

- [x] **03-metrics.jpeg** — Select Active Ontology and find Ontology metrics. Capture the ontology identifier and class, property, individual and axiom counts. Use the actual numbers on screen. The builder counts 48 local classes, 25 local object properties and 18 local datatype properties. Referenced external terms can increase Protégé totals. Axioms and RDF triples are different counts.

- [x] **04-python-required.jpeg** — In Entities → Individuals or Individuals by class, select SkillEvidence. Search for PK024-PythonProgramming or the label “PK024 | PythonProgramming | Required”. Capture the selected individual and Object property assertions. Keep evidenceFor, observedSkill and hasImportance visible.
- [x] **05-python-option.jpeg** — Repeat for PK033-PythonProgramming or “PK033 | PythonProgramming | Option”. Keep the same pane sizes. Check that the posting and importance changed, while the skill stayed the same.

## C. Classification and learning order

Use the populated file to match the screenshots. For a smaller demonstration, open [annotated_individuals.owl](../../../ontology/annotated_individuals.owl) separately. This subset contains four real advertisements and a fictional student. The candidate skills still use the full sample.

- [x] **06-asserted.jpeg** — With the reasoner stopped, select the individual FullStackDeveloper (label “Full Stack Developer”). Capture Types showing JobRole and the hasCoreCandidate assertions. Include React development and API development or integration if they fit.
- [x] **07-inferred.jpeg** — Keep the same individual selected. Select Reasoner → HermiT. Then choose Reasoner → Start reasoner or press Ctrl+R. Wait for classification. Capture the inferred FullStackRole and MultiSkillRole types, usually highlighted in yellow. If hidden, enable individual type inferences in Reasoner preferences or use the DL Query fallback below.

- [x] **08-prerequisites.jpeg** — Enable Window → Tabs → DL Query. Check Instances or Individuals, leave any direct-only filter off, enter `cg:hasPrerequisite value Statistics` and click Execute. Capture both the expression and the three results. Allow time for reasoning.

### Verified DL Query results

These are the results of running HermiT against the project files. Result order may vary. Use autocomplete for rendered names. When labels contain spaces, use the quoted label suggested by Protégé, for example `'Full Stack Role'`.

| Query | Annotated file | Populated file |
|---|---|---|
| `FullStackRole` | FullStackDeveloper | Same |
| `MLRole` | AIMLEngineer | Same |
| `EntryLevelPosting` | PK010, PK043 | PK010, PK028, PK043, PK044 |
| `NonTechnicalSkill` | Communication, ProblemSolving, Teamwork | Same |
| `cg:hasPrerequisite value Statistics` | MachineLearning, ModelTraining, ModelEvaluation | Same |
| `DataRole` | No matching roles in this subset | DataAnalyst, DataEngineer |

### Optional appendix

- **Enumeration** — In either file with individuals, select Importance under Classes. Capture Equivalent To with Required, Preferred, Option and Mentioned.
- **Cardinality** — Select MultiSkillRole. Show the minimum of three distinct Skill values for hasCoreCandidate.
- **Transitivity** — Select hasPrerequisite in Object properties. Show the Transitive characteristic and the Skill domain and range.
- **Evidence ownership** — Select hasEvidence. Show Inverse functional, its JobPosting domain and SkillEvidence range.
- **Inferred class hierarchy** — After classification, switch to the inferred tree and expand Skill → NonTechnicalSkill → SoftSkill. Compare with the asserted tree. SoftSkill is disjoint with TechnicalSkill.
- **Additional validation** — Query EntryLevelPosting on the full graph and show the four matching IDs. Never label the teaching subset as the complete graph.

### Capture and reporting tips

Use Win+Shift+S and rectangular snip on Windows. Keep the selected entity, pane headings, relevant axioms and results readable. Export graphs as PNG wherever possible. Check legibility at the final printed size. Do not claim the candidate skill threshold proves a universal requirement. The threshold is a project choice of at least half the sampled role ads.

Keep the conceptual model, Python evidence, Oxigraph-backed application visualization, endpoint and SPARQL results in their respective report sections. A DL Query demonstrates OWL reasoning. It cannot replace the SPARQL and federation requirements.

[Protégé navigation and reasoning](https://protegeproject.github.io/protege/getting-started/) · [OntoGraf controls](https://protegewiki.stanford.edu/wiki/OntoGraf) · [DL Query](https://protegewiki.stanford.edu/wiki/DLQueryTab) · [Displayed inferences](https://protegeproject.github.io/protege/preferences/reasoner/)
