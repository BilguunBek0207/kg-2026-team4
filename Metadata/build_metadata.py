"""Build the iTelos metadata of the project (People, Project, Dataset).

Outputs (in Team4_Phase5_KG/metadata/):
  Team4_Metadata.xlsx   - metadata sheet with the attributes of the iTelos schema (L20)
  Team4_Metadata.ttl    - the same metadata in RDF (DCAT, Dublin Core, VoID, FOAF)
and the report section overleaf_upload/section/10-metadataDefinition.tex.

Sizes and counts are read from the files, so the script can be run again
after the KG is rebuilt.  Usage:  python build_metadata.py
"""
from pathlib import Path
from urllib.parse import quote
import csv, json

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from rdflib import Graph, Literal, Namespace, URIRef, BNode
from rdflib.namespace import DCAT, DCTERMS, FOAF, RDF, RDFS, XSD, VOID

P5 = Path(__file__).resolve().parents[1]
HI = P5.parent
KG = P5 / "Team4_Phase5_KG"
OUT = KG / "metadata"
TEX = P5 / "overleaf_upload" / "section" / "10-metadataDefinition.tex"

REPO = "https://github.com/BilguunBek0207/kg-2026-team4"
BLOB = REPO + "/tree/main/"
NS = "https://w3id.org/kge-mn/tourism/"
VERSION = "1.0"
RELEASE = "2026-12-13"
ODBL = "https://opendatacommons.org/licenses/odbl/1-0/"
CCBYSA = "https://creativecommons.org/licenses/by-sa/4.0/"


def url(path):
    return BLOB + quote(path)


def size(p):
    p = Path(p)
    return p.stat().st_size if p.is_file() else sum(f.stat().st_size for f in p.rglob("*") if f.is_file())


def rows(p):
    with open(p, encoding="utf-8") as f:
        return sum(1 for _ in f) - 1


# ---------------------------------------------------------------- people
PEOPLE = [
    dict(id="team4-baasansuren", firstName="Baasansuren", lastName="D.", email="", nationality="Mongolian",
         gender="", affiliation="KGE-MN 2025, Team 4", webpage="",
         role="Project Manager, Data Scientist"),
    dict(id="team4-bilguun", firstName="Bilguun", lastName="", email="", nationality="Mongolian",
         gender="", affiliation="KGE-MN 2025, Team 4", webpage="https://github.com/BilguunBek0207",
         role="Domain Expert, Knowledge Engineer"),
]

# ---------------------------------------------------------------- datasets
summary = json.load(open(KG / "karma_summary.json", encoding="utf-8"))
std = P5 / "work" / "std_v1" / "Team4_Standard_Dataset"
std_rows = sum(rows(f) for f in (std / "csv").glob("*.csv"))
lang = HI / "Phase3_Language_Definition" / "Team4_Phase3_Language_Resources" / "language"
aligned = KG / "aligned_v1" / "csv"
aligned_rows = sum(rows(f) for f in aligned.glob("*.csv"))
kg_ttl = KG / "kg" / "Team4_Tourism_KG.ttl"
entities = sum(rows(f) for f in (KG / "karma_input").glob("*.csv"))

PH2 = "Phase 2 - Information Gathering/Team4_Standard_Dataset_v1.0"
PH3 = "Phase 3 - Language Definition/Team4_Phase3_Language_Resources/language"
PH5 = "Phase 5 - Data Definition/Team4_Phase5_KG"

DATASETS = [
    dict(key="standard-dataset", name="Mongolian Tourism Standard Dataset", phase="Phase 2",
         version=VERSION, fmt="CSV, GeoJSON, JSON", level="Data", license="ODbL 1.0", license_uri=ODBL,
         path=PH2, size=size(std),
         desc=f"Cleaned and integrated data on Mongolian tourism from team data production, geoBoundaries, "
              f"Natural Earth, Wikidata and OpenStreetMap: {std_rows:,} records in 9 entity files.",
         keywords="tourism; Mongolia; accommodation; tourist attraction; geographic feature; administrative unit"),
    dict(key="language-resource", name="Mongolian Tourism Language Resource", phase="Phase 3",
         version=VERSION, fmt="Excel (xlsx), SKOS Turtle, CSV", level="Language", license="CC BY-SA 4.0",
         license_uri=CCBYSA, path=PH3, size=size(lang),
         desc=f"Domain language of the project: {rows(lang / 'language_resource.csv')} concepts with UKC "
              f"concept identifiers, English and Mongolian words and glosses.",
         keywords="language resource; UKC; concepts; English; Mongolian"),
    dict(key="teleology", name="Mongolian Tourism Teleology v2", phase="Phase 4 / 5",
         version="2.0", fmt="OWL (RDF/XML), Turtle", level="Knowledge", license="CC BY-SA 4.0",
         license_uri=CCBYSA, path=PH5 + "/teleology", size=size(KG / "teleology" / "Team4_Teleology_v2.owl"),
         desc="Teleology of the KG aligned to the UKC: 38 leaf ETypes, 14 object properties and 30 data "
              "properties, with English and Mongolian labels.",
         keywords="teleology; ontology; OWL; EType; UKC"),
    dict(key="aligned-datasets", name="Mongolian Tourism Aligned Datasets", phase="Phase 4 / 5",
         version=VERSION, fmt="CSV", level="Data", license="ODbL 1.0", license_uri=ODBL,
         path=PH5 + "/aligned_v1", size=size(KG / "aligned_v1"),
         desc=f"The standard dataset aligned to the teleology v2: one file per leaf EType "
              f"(38 files, {aligned_rows:,} entities), with columns named after the teleology properties.",
         keywords="aligned dataset; teleology; CSV"),
    dict(key="karma-mapping", name="Mongolian Tourism Karma Mapping Model", phase="Phase 5",
         version=VERSION, fmt="R2RML (Turtle)", level="Knowledge", license="CC BY-SA 4.0",
         license_uri=CCBYSA, path=PH5 + "/karma_models", size=size(KG / "karma_models"),
         desc="Web-Karma models (R2RML) that map the 38 aligned files to the teleology v2, one per leaf "
              "EType, and the merged file Team4_Karma_Mapping.ttl.",
         keywords="Karma; R2RML; mapping; entity definition"),
    dict(key="kg", name="Mongolian Tourism Knowledge Graph", phase="Phase 5",
         version=VERSION, fmt="RDF Turtle, N-Triples", level="Data", license="ODbL 1.0", license_uri=ODBL,
         path=PH5 + "/kg", size=size(kg_ttl),
         desc=f"Knowledge graph of tourism in Mongolia: {entities:,} entities of 38 ETypes, "
              f"{summary['triples_merged']:,} triples, names in English and Mongolian. It answers the "
              f"competency questions of travellers, tour operators and camp owners.",
         keywords="knowledge graph; tourism; Mongolia; RDF; iTelos"),
]

PROJECT = dict(
    title="Mongolian Tourism Knowledge Graph",
    url=REPO,
    keywords="knowledge graph; tourism; Mongolia; iTelos; teleology; Karma",
    type="Knowledge Resource Generation",
    desc="KGE-MN 2025 project of Team 4. Following the iTelos methodology, the project builds a knowledge "
         "graph of tourism in Mongolia (attractions, accommodation, service points, activities, tour routes, "
         "geographic features and administrative units) to answer 14 competency questions.",
    start="2026-11-04", end=RELEASE, funding="None (course project)",
    inputs="Team data production; geoBoundaries; Natural Earth; Wikidata; OpenStreetMap; GeoNames; UKC; "
           "schema.org",
    outputs="; ".join(d["name"] for d in DATASETS),
    coordinator="Baasansuren D. (Project Manager)",
    obs="Course: Knowledge Graph Engineering, KGE-MN 2025.",
)


# ---------------------------------------------------------------- xlsx
def write_xlsx():
    wb = Workbook()
    head = PatternFill("solid", fgColor="1F3864")

    def sheet(ws, cols, data):
        ws.append(cols)
        for c in ws[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = head
            c.alignment = Alignment(wrap_text=True, vertical="top")
        for r in data:
            ws.append(r)
        for i, col in enumerate(ws.columns, 1):
            ws.column_dimensions[col[0].column_letter].width = min(60, max(14, max(len(str(c.value or "")) for c in col) * 0.8))
            for c in col[1:]:
                c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.freeze_panes = "A2"

    ws = wb.active
    ws.title = "People"
    sheet(ws, ["ds:comIdentifier", "ds:firstName", "ds:lastName", "ds:email", "ds:nationality", "ds:gender",
               "ds:affiliation", "ds:personalWebpage", "role (project)"],
          [[p["id"], p["firstName"], p["lastName"], p["email"], p["nationality"], p["gender"],
            p["affiliation"], p["webpage"], p["role"]] for p in PEOPLE])

    p = PROJECT
    sheet(wb.create_sheet("Project"),
          ["ds:prjTitle", "ds:prjURL", "ds:prjKeywords", "ds:prjType", "ds:prjDescription", "ds:prjStartDate",
           "ds:prjEndDate", "ds:prjFundingAgency", "ds:prjInput", "ds:prjOutput", "ds:prjCoordinator",
           "ds:prjObservations"],
          [[p["title"], p["url"], p["keywords"], p["type"], p["desc"], p["start"], p["end"], p["funding"],
            p["inputs"], p["outputs"], p["coordinator"], p["obs"]]])

    sheet(wb.create_sheet("Dataset"),
          ["ds:DatName", "ds:DatDescription", "ds:DatVersion", "ds:DatURL", "ds:DatLicense", "ds:DatKeyword",
           "ds:DatPublisher", "ds:DatCreator", "ds:DatOwner", "ds:DatLanguage", "ds:DatLevel", "ds:DatSize",
           "ds:DatPublicationTimestamp", "ds:DatDomain", "ds:DatFileFormat", "phase"],
          [[d["name"], d["desc"], d["version"], url(d["path"]), d["license"], d["keywords"],
            "KGE-MN 2025, Team 4", "Baasansuren D.; Bilguun", "KGE-MN 2025, Team 4", "English; Mongolian",
            d["level"], d["size"], RELEASE, "Tourism (society and territory)", d["fmt"], d["phase"]]
           for d in DATASETS])
    wb.save(OUT / "Team4_Metadata.xlsx")


# ---------------------------------------------------------------- rdf
def write_ttl():
    g = Graph()
    M = Namespace(NS + "metadata/")
    g.bind("dcat", DCAT); g.bind("dct", DCTERMS); g.bind("foaf", FOAF); g.bind("void", VOID); g.bind("md", M)

    people = {}
    for p in PEOPLE:
        u = M[p["id"]]
        people[p["firstName"]] = u
        g.add((u, RDF.type, FOAF.Person))
        g.add((u, FOAF.givenName, Literal(p["firstName"])))
        if p["lastName"]:
            g.add((u, FOAF.familyName, Literal(p["lastName"])))
        g.add((u, FOAF.name, Literal(f"{p['firstName']} {p['lastName']}".strip())))
        g.add((u, RDFS.comment, Literal(p["role"], lang="en")))
        if p["webpage"]:
            g.add((u, FOAF.homepage, URIRef(p["webpage"])))
    team = M["team4"]
    g.add((team, RDF.type, FOAF.Organization))
    g.add((team, FOAF.name, Literal(PEOPLE[0]["affiliation"])))
    for u in people.values():
        g.add((team, FOAF.member, u))

    prj = M["project"]
    g.add((prj, RDF.type, FOAF.Project))
    g.add((prj, DCTERMS.title, Literal(PROJECT["title"], lang="en")))
    g.add((prj, DCTERMS.description, Literal(PROJECT["desc"], lang="en")))
    g.add((prj, FOAF.homepage, URIRef(REPO)))
    g.add((prj, DCTERMS.type, Literal(PROJECT["type"])))
    g.add((prj, DCAT.startDate, Literal(PROJECT["start"], datatype=XSD.date)))
    g.add((prj, DCAT.endDate, Literal(PROJECT["end"], datatype=XSD.date)))
    g.add((prj, DCTERMS.creator, people["Bilguun"]))
    g.add((prj, DCTERMS.creator, people["Baasansuren"]))
    for s in PROJECT["inputs"].split("; "):
        g.add((prj, DCTERMS.source, Literal(s)))

    cat = M["catalog"]
    g.add((cat, RDF.type, DCAT.Catalog))
    g.add((cat, DCTERMS.title, Literal("Mongolian Tourism KG resources (KGE-MN 2025, Team 4)", lang="en")))
    g.add((cat, DCTERMS.publisher, team))
    g.add((cat, FOAF.homepage, URIRef(REPO)))
    for d in DATASETS:
        u = M["dataset/" + d["key"]]
        g.add((cat, DCAT.dataset, u))
        g.add((prj, FOAF.made, u))
        g.add((u, RDF.type, DCAT.Dataset))
        if d["key"] == "kg":
            g.add((u, RDF.type, VOID.Dataset))
            g.add((u, VOID.triples, Literal(summary["triples_merged"], datatype=XSD.integer)))
            g.add((u, VOID.entities, Literal(entities, datatype=XSD.integer)))
            g.add((u, VOID.uriSpace, Literal(NS + "resource/")))
            g.add((u, VOID.vocabulary, URIRef("http://knowdive.disi.unitn.it/etype#")))
        g.add((u, DCTERMS.title, Literal(d["name"], lang="en")))
        g.add((u, DCTERMS.description, Literal(d["desc"], lang="en")))
        g.add((u, URIRef(str(DCAT) + "version"), Literal(d["version"])))
        g.add((u, DCTERMS.license, URIRef(d["license_uri"])))
        for k in d["keywords"].split("; "):
            g.add((u, DCAT.keyword, Literal(k, lang="en")))
        g.add((u, DCTERMS.publisher, team))
        g.add((u, DCTERMS.rightsHolder, team))
        for p in people.values():
            g.add((u, DCTERMS.creator, p))
        g.add((u, DCTERMS.language, URIRef("http://id.loc.gov/vocabulary/iso639-1/en")))
        g.add((u, DCTERMS.language, URIRef("http://id.loc.gov/vocabulary/iso639-1/mn")))
        g.add((u, DCTERMS.issued, Literal(RELEASE, datatype=XSD.date)))
        g.add((u, DCAT.theme, Literal("Tourism (society and territory)", lang="en")))
        g.add((u, DCAT.landingPage, URIRef(url(d["path"]))))
        g.add((u, DCTERMS.spatial, URIRef("https://www.wikidata.org/entity/Q711")))
        dist = BNode()
        g.add((u, DCAT.distribution, dist))
        g.add((dist, RDF.type, DCAT.Distribution))
        g.add((dist, DCAT.accessURL, URIRef(url(d["path"]))))
        g.add((dist, DCTERMS["format"], Literal(d["fmt"])))
        g.add((dist, DCAT.byteSize, Literal(d["size"], datatype=XSD.nonNegativeInteger)))
    g.serialize(OUT / "Team4_Metadata.ttl", format="turtle")
    return len(g)


# ---------------------------------------------------------------- latex
def tex(s):
    return s.replace("&", "\\&").replace("_", "\\_").replace("%", "\\%").replace("#", "\\#")


def mb(n):
    return f"{n / 1e6:.1f}\\,MB" if n >= 1e5 else f"{n / 1e3:.0f}\\,kB"


def write_tex(ntriples):
    ds_rows = "\n".join(
        f"{tex(d['name'])} & {d['phase']} & {d['version']} & {tex(d['fmt'])} & {d['license']} & {mb(d['size'])} \\\\ \\hline"
        for d in DATASETS)
    TEX.write_text(rf"""\section{{Metadata Definition}}\label{{sec:metadata}}
To make our resources easy to find and to reuse, we described them with the iTelos metadata schema of the course, which has three parts: \emph{{People}}, \emph{{Project}} and \emph{{Dataset}}. The metadata are in the folder \texttt{{Metadata}} of the project repository (\url{{{REPO}}}) in two forms: the metadata sheet \texttt{{Team4\_Metadata.xlsx}}, with one column per attribute of the schema (\texttt{{ds:...}}), and the same information in RDF (\texttt{{Team4\_Metadata.ttl}}, {ntriples} triples), written with standard vocabularies: DCAT and Dublin Core for the catalogue and the datasets, VoID for the size of the KG, and FOAF for people and the project. The sizes and counts in the metadata are computed from the files by a script (\texttt{{build\_metadata.py}}), so they stay correct when the KG is built again.

\subsection{{People and project metadata}}
\emph{{People}}: the two members of Team~4, Baasansuren~D. (Project Manager, Data Scientist) and Bilguun (Domain Expert, Knowledge Engineer), with name, nationality, affiliation and role. \emph{{Project}}: the title (\kgname), the URL of the repository, the type \emph{{{PROJECT['type']}}}, the description, start and end dates ({PROJECT['start']} to {PROJECT['end']}), the coordinator (the Project Manager), the inputs (team data production, geoBoundaries, Natural Earth, Wikidata, OpenStreetMap, GeoNames, the UKC and schema.org) and the outputs (the six datasets of Table~\ref{{tab:md-datasets}}).

\subsection{{Dataset metadata}}
Table~\ref{{tab:md-datasets}} lists the resources that the project produced, one for each layer of iTelos: language (Phase~3), knowledge (Phases~4 and~5) and data (Phases~2 and~5). For each of them the metadata give name, description, version, URL, licence, keywords, publisher, creators, owner, natural languages (English and Mongolian), level, size, publication date, domain (tourism, \emph{{society and territory}}) and file format. The datasets that contain OpenStreetMap data use the Open Database License (ODbL~1.0), because OSM data are shared under ODbL and derived databases must keep it; the language and knowledge resources, which we wrote ourselves, use CC~BY-SA~4.0.

\begin{{table}}[htbp]
\centering\footnotesize
\begin{{tabular}}{{|l|l|c|l|l|r|}}
\hline
\rowcolor[HTML]{{1F3864}} \color{{white}}\textbf{{Dataset}} & \color{{white}}\textbf{{Phase}} & \color{{white}}\textbf{{Version}} & \color{{white}}\textbf{{Format}} & \color{{white}}\textbf{{Licence}} & \color{{white}}\textbf{{Size}} \\ \hline
{ds_rows}
\end{{tabular}}
\caption{{Datasets described in the metadata}}
\label{{tab:md-datasets}}
\end{{table}}

\subsection{{Project repository}}
All the outputs of the project are in the public GitHub repository \url{{{REPO}}}, which follows the structure of the course template: one folder per phase (\texttt{{Phase 1 - Purpose Formalization}} to \texttt{{Phase 5 - Data Definition}}), with the resources, the scripts that produced them and a \texttt{{README}}, and the folders \texttt{{Metadata}}, \texttt{{Evaluation}} and \texttt{{Documentation}} (the project report). The final KG is \texttt{{Phase 5 - Data Definition/Team4\_Phase5\_KG/kg/Team4\_Tourism\_KG.ttl}}.
""", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    write_xlsx()
    n = write_ttl()
    write_tex(n)
    for d in DATASETS:
        print(f"{d['name']:42} {d['size']:>10,}  {d['desc'][:70]}")
    print("metadata triples:", n)
