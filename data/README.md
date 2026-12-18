# CareerGraph Pakistan job sample

**Collected 18 December 2026.** The unit of observation is one distinct job advertisement that names Pakistan or a Pakistani city. This is a purposive sample of 44 ads from 13 employers. It covers Lahore, Islamabad and Karachi, including remote roles associated with these cities. It is a snapshot for a student knowledge graph. Advertisements may close or change.

## Start here

Open [postings](raw/postings.csv) for titles, locations, dates and the individual source URLs. Join on `posting_id` to see [skill observations](processed/posting_skills.csv). Use the [skill dictionary](processed/skills.csv) for labels. Open [role evidence](processed/role_skills.csv) for precomputed counts across ads.

For example, the [Game District Senior ML Engineer ad](https://gamedistrict.applytojob.com/apply/3MSmxuD0j1/Senior-ML-Engineer) is PK024. It calls for Python and treats deep learning experience as desirable. The [10Pearls AI Automation Engineer ad](https://10pearls.applytojob.com/apply/3XyCgYgvx3/AI-Automation-Engineer) is PK033. It permits other programming languages in place of Python. Across the seven AI/ML postings, six have a Required Python observation and one has an Option observation. This distinction affects the ranking.

| Career track | Ads |
|---|---:|
| AI and ML Engineer | 7 |
| Data and BI Analyst | 6 |
| Data Engineer | 6 |
| Full Stack Developer | 6 |
| Backend Developer | 5 |
| Cloud and DevOps Engineer | 5 |
| Software QA Engineer | 5 |
| Mobile Developer | 4 |

## Tables and joins

Files are UTF-8, comma-delimited, with a header row. Import IDs as strings. An empty cell means unavailable or unclear. Never replace an unknown minimum experience with zero.

| File | Key | Contents |
|---|---|---|
| [raw/postings.csv](raw/postings.csv) | posting_id | Selected source facts and normalized fields. One primary role per posting. Dates are ISO 8601 calendar dates. |
| [raw/exclusions.csv](raw/exclusions.csv) | source_url | Two duplicate examples, the retained IDs and the reasons. This is not a log of all search results. |
| [processed/companies.csv](processed/companies.csv) | company_id | Display name of the hiring organization. |
| [processed/roles.csv](processed/roles.csv) | role_id | Local career and field vocabulary. Roles are broader than individual titles. |
| [processed/posting_locations.csv](processed/posting_locations.csv) | posting_id, city, country_code | One row per distinct city associated with an ad. Count distinct posting IDs after joining. |
| [processed/skills.csv](processed/skills.csv) | skill_id | Normalized skill names and a primary category for each. Product-related skills describe the ability to use that technology. |
| [processed/posting_skills.csv](processed/posting_skills.csv) | posting_id, skill_id | One interpreted importance label for a selected skill in a specific advertisement. |
| [processed/role_skills.csv](processed/role_skills.csv) | role_id, skill_id | Derived count of each label, total ads for the role, required share and candidate flag. |
| [processed/prerequisites.csv](processed/prerequisites.csv) | skill_id, prerequisite_id | Suggested learning order. Learn prerequisite_id before skill_id. Each row has a rationale and reference. |

## How the sample was collected

Searches targeted public employer boards for computing roles in Pakistan. Selection required a readable title, location evidence and substantive skill details. Public Greenhouse and Lever listings supplied structured metadata for Joblogic, Careem, Motive, PackageX and US Mobile. Other sources included employer pages on JazzHR, Manatal and SmartRecruiters. [Softpers' structured posting](https://api.smartrecruiters.com/v1/companies/SoftpersInteractive/postings/744000159104179) confirms Lahore and the release date. No applicant profiles, contact details or full ad descriptions are included.

- The URL on every posting is the primary evidence. Collection dates reflect this review, including web-indexed copies. First publication is supplied only where the board explicitly exposed the date. The sample includes some older listings. None of the dates guarantee a role is still open.
- Locations are lightly normalized. A location on a remote role can refer to the recruiting geography. One version was selected where boards advertised equivalent work separately across cities. The two Joblogic reporting roles were retained because their experience bands differ. The DPL data engineer descriptions matched but the boards differed on work mode. The alternate is in the exclusion log.
- The title and responsibilities guide the primary role. For example, Joblogic's Python automation role maps to backend development, while its reporting positions map to data and BI analysis. AI/ML includes applied ML and agent engineering. Cloud/DevOps includes platform operations. The notes column explains borderline mappings.
- Seniority is based on the title, level tag or explicit wording, including invitations to recent graduates. The two fields for years describe the main experience requirement. Subskill years are generally omitted. A plus sign on an upper endpoint leaves the maximum open. A single number populates the lower bound only. A six-month threshold is 0.5 years.
- Only four postings have the Entry label and 13 have no clear level. This sample overrepresents experienced hires and some employers. Joblogic and 10Pearls each contribute eight ads. Avoid claims about national prevalence or all graduate jobs.

## Annotation decisions

Skill selection and normalization were performed with AI assistance and are open to team review. The observations cover selected technical and interpersonal skills. They are not a complete transcription. A missing record means no annotation was made. The vocabulary includes some broader skills alongside specific tools. For instance, REST experience can also support API integration. Avoid counting both as independent obstacles when scoring a student.

| Label | Interpretation |
|---|---|
| Required | Explicit qualification, must-have or clear expectation in the candidate profile. Also used for the underlying competency where a tool choice is offered. |
| Preferred | Desirable, bonus, optional or nice-to-have. |
| Option | One example technology or alternative within a broader request. Alternative groups are not encoded, so avoid asking for every option. |
| Mentioned | Appears in the work, responsibilities or stack without a clear individual skill requirement. |

The denominator for required_share is all distinct ads mapped to that role. A core_candidate has a Required observation in at least half of those ads. The cutoff is a modelling choice for review. Treat these as candidates for the role-level requiresSkill relation. Check the evidence before asserting mandatory requirements, especially when roles span different technology stacks. A share is rounded to four decimal places for display. The flag uses the unrounded count.

For RDF, link JobPosting to JobRole via advertisesRole, to Company via postedBy and to Skill via mentionsSkill. Preserve importance on a SkillEvidence node linking the posting and skill. Keep source_url as provenance. Represent skill and technology separately.

The learning edges are curated suggestions based on the linked tutorials and documentation. They do not express employer requirements. Some apply to a particular route, such as browser JavaScript or SQL-based ETL. They give partial coverage of the skill vocabulary. A missing edge does not imply that a topic has no prerequisites.

## Originality and limits

This collection was assembled from individual advertisements in December 2026. It does not convert the proposed LinkedIn Kaggle dump. Searches on 18 December included the following terms.

- `"Pakistan" "job postings" "RDF" jobs "10Pearls" "Joblogic" knowledge graph Pakistan skills RDF data`
- `site:github.com Pakistan jobs dataset OWL RDF "Joblogic" "Game District" Pakistan jobs SPARQL`
- `"Pakistan" job postings dataset linked data Pakistan job postings skill dataset RDF careers 2026 Lahore Karachi Islamabad`

The searches did not surface an RDF publication of this exact selection with these annotations. Other Pakistan job datasets exist, including [this job ad collection](https://huggingface.co/datasets/skillzdunya/pakistan-government-and-private-job-ads). A limited search cannot establish worldwide absence. The source pages remain subject to their publishers' terms. This collection makes no claim of an open licence for the original advertisements. Review redistribution terms before publishing a public graph.

## Validate or update

Use Python 3.10+ from the project root. The validator uses only the standard library and requires no network access.

```powershell
python scripts/dataset.py
```

It checks keys, joins, duplicate URLs, dates, experience bounds, country codes, observation labels, prerequisite cycles and the complete derived table. It cannot verify whether a page remains live or settle ambiguous wording.

To extend the sample, assign a new stable posting ID, add its normalized city and skill rows, and update the company, role or skill dictionaries if needed. Keep existing IDs unchanged. Recompute the derived table with the following command.

```powershell
python scripts/dataset.py --write
```

The generator rebuilds role counts from the saved annotations. Collection and interpretation of new advertisements remain separate steps.
