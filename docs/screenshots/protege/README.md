# CareerGraph screenshot checklist

Save the PNGs in this folder. These eight captures make six report figures if you pair 04 with 05 and 06 with 07. The AI311 brief asks for a visualized ontology, graph validation and reasoning evidence. It does not prescribe a screenshot count.

**Setup** — Open each OWL file on its own using File → Open. They are complete ontologies. Do not import them into one another. Use the toolbar search for entities. In a focused hierarchy pane, Ctrl+F searches that view. If Protégé shows labels, search for “Full Stack Role” instead of FullStackRole. Use the class icon for FullStackRole and the individual icon for FullStackDeveloper.

## A. Schema and class relationships

Open [careergraph.owl](../../../ontology/careergraph.owl) with the reasoner off.

- [ ] **01-definition.png** — Go to Entities → Classes. Expand owl:Thing → skos:Concept → JobRole and select FullStackRole. If the tree is displayed differently, search for the class. In Description, expand Equivalent To. Widen the pane until both hasCoreCandidate restrictions are readable. Expand Skill → TechnicalSkill in the tree if space allows.

  *Figure 1. CareerGraph defines a full-stack role through candidate skills in both frontend and backend development.*

- [ ] **02-ontograf.png** — Enable Window → Tabs → OntoGraf. In OntoGraf search for JobPosting and select the local CareerGraph class. Check the IRI ends in ontology#JobPosting, since Schema.org has another JobPosting class. Expand the node with its plus control or a double-click. Show the domain/range relationships. Expand JobRole once if needed. Keep about six to nine nodes, including JobPosting, Company, City, JobRole, SkillEvidence and Skill. Hide unrelated branches and adjust the layout and zoom. Include the edge legend if your version shows one. Save the graph as PNG using the camera/export control, or capture the tab.

  *Figure 2. Each advertisement links to an employer, a location and a career role. SkillEvidence records how the advertisement describes a skill.*

  If labels are hidden, describe the key edges in the caption. JobPosting points to Company through postedBy, to JobRole through advertisesRole and to SkillEvidence through hasEvidence. This is the class diagram. The actual posting facts appear in the next figures.

## B. Loaded graph and real evidence

Open [careergraph_populated.owl](../../../ontology/careergraph_populated.owl) separately.

- [ ] **03-metrics.png** — Select Active Ontology and find Ontology metrics. Capture the ontology identifier and class, property, individual and axiom counts. Use the actual numbers on screen. The builder counts 48 local classes, 25 local object properties and 18 local datatype properties. Referenced external terms can increase Protégé totals. Axioms and RDF triples are different counts.

  *Figure 3. The populated ontology contains 44 advertisements across eight career tracks. Evidence and role summaries are modelled as individuals.*

- [ ] **04-python-required.png** — In Entities → Individuals or Individuals by class, select SkillEvidence. Search for PK024-PythonProgramming or the label “PK024 | PythonProgramming | Required”. Capture the selected individual and Object property assertions. Keep evidenceFor, observedSkill and hasImportance visible.
- [ ] **05-python-option.png** — Repeat for PK033-PythonProgramming or “PK033 | PythonProgramming | Option”. Keep the same pane sizes. Check that the posting and importance changed, while the skill stayed the same.

  *Figure 4a–b. Game District’s PK024 requires Python. The 10Pearls PK033 advertisement accepts Python as one of several options. The graph preserves this distinction.*

## C. Classification and learning order

Open [annotated_individuals.owl](../../../ontology/annotated_individuals.owl) separately. This subset contains four real advertisements and a fictional student. The candidate skills still use the full sample.

- [ ] **06-asserted.png** — With the reasoner stopped, select the individual FullStackDeveloper (label “Full Stack Developer”). Capture Types showing JobRole and the hasCoreCandidate assertions. Include React development and API development or integration if they fit.
- [ ] **07-inferred.png** — Keep the same individual selected. Select Reasoner → HermiT. Then choose Reasoner → Start reasoner or press Ctrl+R. Wait for classification. Capture the inferred FullStackRole and MultiSkillRole types, usually highlighted in yellow. If hidden, enable individual type inferences in Reasoner preferences or use the DL Query fallback below.

  *Figure 5a–b. Full Stack Developer starts as an asserted JobRole. HermiT infers FullStackRole from the frontend and backend candidates, and MultiSkillRole from at least three distinct candidate skills.*

- [ ] **08-prerequisites.png** — Enable Window → Tabs → DL Query. Check Instances or Individuals, leave any direct-only filter off, enter `hasPrerequisite value Statistics` and click Execute. Capture both the expression and the three results. Allow time for reasoning.

  *Figure 6. Machine learning depends directly on statistics. Model training and model evaluation inherit this dependency through machine learning.*

### Verified DL Query results

These are the results of running HermiT against the project files. Result order may vary. Use autocomplete for rendered names. When labels contain spaces, use the quoted label suggested by Protégé, for example `'Full Stack Role'`.

| Query | Annotated file | Populated file |
|---|---|---|
| `FullStackRole` | FullStackDeveloper | Same |
| `MLRole` | AIMLEngineer | Same |
| `EntryLevelPosting` | PK010, PK043 | PK010, PK028, PK043, PK044 |
| `NonTechnicalSkill` | Communication, ProblemSolving, Teamwork | Same |
| `hasPrerequisite value Statistics` | MachineLearning, ModelTraining, ModelEvaluation | Same |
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

Keep the conceptual model, Python evidence, GraphDB visualization, endpoint and SPARQL results in their respective report sections. A DL Query demonstrates OWL reasoning. It cannot replace the SPARQL and federation requirements.

[Protégé navigation and reasoning](https://protegeproject.github.io/protege/getting-started/) · [OntoGraf controls](https://protegewiki.stanford.edu/wiki/OntoGraf) · [DL Query](https://protegewiki.stanford.edu/wiki/DLQueryTab) · [Displayed inferences](https://protegeproject.github.io/protege/preferences/reasoner/)
