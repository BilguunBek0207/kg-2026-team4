"""Generate LaTeX for report Section 7 (Language Definition) + revision-history row from the outputs."""
import os, sys
import pandas as pd
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "out")
VER = sys.argv[2] if len(sys.argv) > 2 else "v1.0"
lang = pd.read_csv(os.path.join(OUT, "language", "language_resource.csv"), dtype=str).fillna("")
summ = pd.read_csv(os.path.join(OUT, "filtered", "filtering_summary.csv"))
log = pd.read_csv(os.path.join(OUT, "filtered", "filtering_log.csv")).fillna("")
cov = pd.read_csv(os.path.join(OUT, "filtered", "concept_coverage.csv"))

def tex(s):
    s = str(s)
    for a, b in [("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("$", r"\$"), ("#", r"\#"),
                 ("_", r"\_"), ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"), ("^", r"\^{}")]:
        s = s.replace(a, b)
    return s


def table(spec, header, body, caption, label, size="small"):
    out = [r"\begin{table}[htbp]", r"\centering\%s" % size, r"\begin{tabular}{%s}" % spec.replace("p{", r">{\raggedright\arraybackslash}p{"), r"\hline",
           r"\rowcolor[HTML]{1F3864} " + " & ".join(r"\color{white}\textbf{%s}" % h for h in header) + r" \\ \hline"]
    out += [" & ".join(map(str, r)) + r" \\ \hline" for r in body]
    out += [r"\end{tabular}", r"\caption{%s}" % caption, r"\label{%s}" % label, r"\end{table}"]
    return out

kinds = ["EType", "SubType", "ObjectProperty", "DataProperty", "Value"]
kname = {"EType": "ETypes", "SubType": "Sub-types (type values)", "ObjectProperty": "Object properties",
         "DataProperty": "Data properties", "Value": "Other attribute values"}
opt = lambda r, x: r["Definition option"].startswith(x)
rows = []
for k in kinds:
    s = lang[lang.Kind == k]
    rows.append((kname[k], sum(opt(r, "1") for _, r in s.iterrows()), sum(opt(r, "2") for _, r in s.iterrows()),
                 sum(opt(r, "3") for _, r in s.iterrows()), len(s)))
tot = [sum(r[i] for r in rows) for i in range(1, 5)]
n_inst = int((cov.instances_or_values > 0).sum())

L = []
A = L.append
A(r"\section{Language Definition}")
A(r"\label{sec:language}")
A(r"The Language Definition phase removes language heterogeneity from the project. Its inputs are the "
  r"Purpose Formalization sheet (PFSheet\_Team4), the purpose ER model and the standard dataset produced "
  rf"in Phase~2 (Section~\ref{{sec:infogathering}}). Its outputs are (i) the \emph{{language resource}}: the set of concepts "
  r"used to represent the KG, each with a unique identifier, words and a gloss in English and Mongolian, and "
  r"(ii) the \emph{filtered resources}: the standard dataset reduced to the elements that are defined by these concepts. "
  r"The phase has two activities: concept identification (Section~\ref{sec:lang-concepts}) and dataset filtering "
  r"(Section~\ref{sec:lang-filter}).")
A("")
A(r"\subsection{Concept identification}\label{sec:lang-concepts}")
A(r"\noindent\textbf{Step 1 -- Concept selection.} Candidate concepts were taken from four places: the ETypes and "
  r"relationships of the purpose ER model; the data properties of every EType in the PFSheet and in the data "
  r"dictionary of the standard dataset; the controlled vocabularies created in Phase~2 (\texttt{level}, "
  r"\texttt{feature\_type}, \texttt{attraction\_type}, \texttt{accommodation\_type}, \texttt{service\_type}, "
  r"\texttt{activity\_category}, \texttt{season}, \texttt{currency}); and the 18-item activity list. Each "
  r"candidate was kept only if it is needed to answer at least one competency question (CQ1--CQ8) or to "
  r"record provenance. Compound column names were reduced to the concept they express: for example all "
  r"\texttt{*\_type} columns use the concept \emph{type}, \texttt{name} and \texttt{name\_mn} use \emph{name} "
  r"(with a language tag), and \texttt{duration\_hours}/\texttt{duration\_days} use \emph{duration} together with "
  r"the unit concepts \emph{hour} and \emph{day}. Inverse object properties of the ontology "
  r"(\texttt{offeredBy}, \texttt{isStopOf}, \ldots) reuse the concept of their main property.")
A("")
A(r"\noindent\textbf{Step 2 -- UKC alignment.} For every selected concept the team followed the three options of "
  r"the course template. \textbf{Option 1:} the word was searched in the Universal Knowledge Core (UKC) portal "
  r"(\url{https://ukc.datascientia.eu/concept}); the sense whose gloss matches the meaning in our domain was "
  r"chosen and its identifier recorded as \texttt{UKC-<concept id>} (the global identifier, GID, is also kept). "
  r"The English gloss and, where available, the Mongolian lemma (UKC lexicon \emph{mon}) were taken from the UKC. "
  r"\textbf{Option 2:} if the UKC had no suitable concept but OpenStreetMap Map Features defines it, the URL of the "
  r"OSM tag page was used as the identifier. \textbf{Option 3:} otherwise a new concept was created in the "
  r"project range \texttt{KGE25-4-xxxx} under the namespace \url{https://w3id.org/kge-mn/tourism/concept/}, with "
  r"words and glosses written by the team in both languages.")
A(r"Sense selection required care because many words are polysemous. Examples: \emph{lake} has three UKC "
  r"senses (a body of water and two pigments; we chose UKC-46230); \emph{spring} is both a water source "
  r"(UKC-46531) and a season (UKC-73430); \emph{camp} has nine senses and the sense \emph{temporary lodgings "
  r"in the country for travelers or vacationers} (UKC-15520) was chosen for the Mongolian ger camp; \emph{range}, "
  r"\emph{pass} and \emph{resort} were resolved in the same way. For object properties the verb senses were used "
  r"(e.g.\ \emph{lie} -- \emph{be located or situated somewhere}, UKC-105846, for \texttt{isLocatedIn}).")
A("")
L.extend(table("|p{5cm}|c|c|c|c|", ["Kind of concept", "UKC (opt. 1)", "OSM (opt. 2)", "New (opt. 3)", "Total"],
    [list(r) for r in rows] + [[r"\textbf{Total}", *[r"\textbf{%d}" % t for t in tot]]],
    "Concepts of the language resource by kind and definition option", "tab:lang-counts"))
A("")
A(rf"Of the {tot[3]} concepts, {tot[0]} ({100*tot[0]/tot[3]:.0f}\%) were found in the UKC. The concepts that "
  r"had to be created are typical \emph{Core} and \emph{Contextual} concepts of Mongolian tourism "
  r"(Table~\ref{tab:lang-new}): the administrative unit \emph{soum}, the accommodation type \emph{homestay}, "
  r"activities such as \emph{camel riding} and \emph{sandboarding}, and the project-specific ETypes "
  r"\emph{service point} and \emph{activity offer}. Common concepts (lake, hotel, price, season, \ldots) were all "
  r"available in the UKC, which confirms that the alignment effort depends on how domain-specific the concepts are.")
A("")
body = []
for _, r in lang[~lang["Definition option"].str.startswith("1")].iterrows():
    cid = tex(r.ConceptID) if not r.ConceptID.startswith("http") else "OSM " + tex(r.ConceptID.split("/wiki/")[1].split(":",1)[1].replace("%3D", "="))
    body.append([cid, tex(r["Word-en"]), tex(r["Gloss-en"]), tex(r["Word-mn"])])
L.extend(table("|p{3.3cm}|p{3.0cm}|p{6.6cm}|p{3.2cm}|", ["ConceptID", "Word (en)", "Gloss (en)", "Word (mn)"], body,
    "Concepts not found in the UKC (definition options 2 and 3)", "tab:lang-new", "footnotesize"))
sample = ["Lake", "TouristCamp", "Aimag", "isLocatedIn", "capacity", "openSeason", "HorseRiding", "Summer"]
body = []
for k in sample:
    r = lang[lang["KG name"] == k].iloc[0]
    body.append([tex(r.ConceptID), tex(r["Word-en"].split(" (UKC:")[0]), tex(r["Gloss-en"]), tex(r["Word-mn"]), tex(r["Gloss-mn"])])
SAMPLE_TABLE = table("|p{2.3cm}|p{2.4cm}|p{4.4cm}|p{2.6cm}|p{4.4cm}|", ["ConceptID", "Word-en", "Gloss-en", "Word-mn", "Gloss-mn"], body,
    r"Excerpt of the language resource (\texttt{Team4\_Language\_Resource.xlsx})", "tab:lang-excerpt", "footnotesize")
A("")
A(r"\noindent\textbf{Mongolian lexicalisation.} The UKC Mongolian lexicon contains a lemma for "
  f"{int((lang['UKC Mongolian lemma']!='').sum())} of the {tot[0]} UKC concepts we use, but almost no Mongolian glosses. "
  r"The Domain Expert therefore checked every Mongolian word, replaced lemmas that are not used in the tourism "
  r"domain (e.g.\ the UKC lemma for \emph{camping} is the generic \emph{аялал} `trip'; we use \emph{майхан аялал}) and "
  r"wrote all Mongolian glosses. UKC lexical gaps in Mongolian (e.g.\ \emph{wetland}, \emph{national park}, "
  r"\emph{boating}, \emph{yurt}) were filled with the terms used by Mongolian tourism sources (\emph{намгархаг газар}, "
  r"\emph{байгалийн цогцолборт газар}, \emph{завиар аялах}, \emph{гэр}).")
A("")
A(r"\noindent\textbf{Step 3 -- Language resource building.} The concepts were collected in the course template "
  r"(\texttt{Team4\_Language\_Resource.xlsx}). The first five columns follow the template: \emph{ConceptID}, "
  r"\emph{Word-en}, \emph{Gloss-en}, \emph{Word-Other language} and \emph{Gloss-Other language} (Mongolian). "
  r"For traceability we added the concept label in the form \texttt{ConceptLabel\_ConceptID} "
  r"(e.g.\ \texttt{Lake\_UKC-46230}), the kind of concept, the definition option, the UKC GID, the UKC Mongolian "
  r"lemma, the purpose element it was selected from, the dataset columns and values it defines, and the name used "
  r"in the KG. Two further sheets give the column-to-concept and value-to-concept mappings used by the "
  r"filtering step. The same resource is published as CSV and as a SKOS concept scheme "
  r"(\texttt{language\_resource.ttl}, English and Mongolian \texttt{prefLabel}/\texttt{altLabel}/\texttt{definition}).")
A("")
L.extend(SAMPLE_TABLE)
A("")
FILTER_CAPTION = (r"Filtered resources: rows and columns before (in) and after (out) filtering" +
    ("" if VER == "v1.0" else rf" (run on standard dataset {VER})"))
A(r"\subsection{Dataset filtering}\label{sec:lang-filter}")
A(r"The filtering step aligns the data layer with the language layer. It was implemented as a script "
  r"(\texttt{filter\_dataset.py}) that reads the standard dataset and applies four rules: "
  r"(1)~every file must correspond to an EType concept; (2)~every column must be mapped to a concept, otherwise it "
  r"is removed; (3)~every value of a controlled-vocabulary column must be mapped to a concept -- an entity whose type "
  r"has no concept is removed, and the concept identifier of its type is added in a new column "
  r"(\texttt{type\_concept\_id}, \texttt{activity\_concept\_id}); (4)~references to removed entities are cleared, and "
  r"weak entities (\emph{ActivityOffer}, \emph{RouteStop}) that lose a mandatory reference are removed. Every removal "
  r"is recorded in \texttt{filtering\_log.csv}.")
if VER != "v1.0":
    A(rf"In this submission the filtering was executed on the standard dataset {VER} "
      r"(administrative units, Natural Earth features and all team-produced data), which is the version stored in the "
      r"team repository; the bulk OpenStreetMap and Wikidata records of v1.0 (Table~\ref{tab:ig-dataset}) are filtered by "
      r"the same script and rules. The column decisions below apply unchanged to v1.0; the value mapping already "
      r"contains the OSM and Wikidata type values of v1.0 (e.g.\ \emph{cafe}, \emph{pharmacy}, \emph{railway station}, "
      r"\emph{guesthouse}), and v1.0 records whose type has no concept will be removed and logged.")
A("")
body = []
for _, r in summ.iterrows():
    cid = r.concept_id if not str(r.concept_id).startswith("http") else "OSM tourism=attraction"
    body.append([tex(r.file), tex(r.etype), tex(cid), f"{r.rows_before:,}".replace(",", r"\,"), f"{r.rows_after:,}".replace(",", r"\,"), r.columns_before, r.columns_after])
body.append([r"\textbf{Total}", "", "", f"{summ.rows_before.sum():,}".replace(",", r"\,"), f"{summ.rows_after.sum():,}".replace(",", r"\,"), summ.columns_before.sum(), summ.columns_after.sum()])
L.extend(table("|p{3.4cm}|p{2.6cm}|p{3.4cm}|c|c|c|c|", ["File", "EType", "EType concept", "Rows in", "Rows out", "Cols in", "Cols out"], body,
    FILTER_CAPTION, "tab:lang-filter", "footnotesize"))
A("")
cols = log[log.level == "column"]
rowsrm = log[(log.level == "row")]
A(r"\noindent\textbf{Removed elements.} " + (
  "The following columns were removed because they are not defined by any concept: " +
  "; ".join(f"\\texttt{{{tex(r.etype_file)}.{tex(r.element)}}} ({tex(r.reason)})" for _, r in cols.iterrows()) + ". "
  if len(cols) else "No column was removed. "))
if len(rowsrm):
    top = rowsrm.sort_values("count", ascending=False).head(8)
    A(f"{int(rowsrm['count'].sum()):,} entities were removed because their type is outside the language "
      "(largest groups: " + "; ".join(f"{tex(r.etype_file)} {tex(r.element)} ({int(r['count'])})" for _, r in top.iterrows()) + ").")
else:
    A("No entity was removed: every type value of the dataset is defined by a concept.")
refs = log[log.level == "reference"]
if len(refs):
    A(f"{int(refs['count'].sum())} references to removed entities were cleared.")
A("")
A(rf"\noindent\textbf{{Result.}} The language resource contains {tot[3]} concepts ({tot[0]} UKC, {tot[1]} OSM, {tot[2]} new); "
  rf"{n_inst} of them are instantiated by the filtered data. The remaining concepts are kept because they are needed "
  r"by the ER model or by the CQs but have no data yet (e.g.\ \emph{opening hours}, \emph{entrance fee}, the season "
  r"\emph{winter}). The filtered resources are the input of the Knowledge Definition phase, where the concepts of "
  r"the language resource become the classes and properties of the knowledge teleontology.")
A("")
A(r"\noindent\textbf{Open issues.} (i) The new concepts (Option~3) should be submitted to the UKC after a quality check; "
  r"(ii) some Mongolian words for UKC concepts are rare or descriptive and will be validated with a second native "
  r"speaker; (iii) OSM-based concepts (Option~2) have no Mongolian gloss in their source and were translated by the team.")
open(os.path.join(OUT, "section7_language_definition.tex"), "w", encoding="utf-8").write("\n".join(L) + "\n")

rev = ("    \\revision{1.1}{26.11.2026}{Baasansuren}{Phase 3 -- Language Definition (Section 7), work shared equally: concept selection from the ER model, PFSheet and dataset; UKC look-up and alignment; language resource spreadsheet and SKOS file; dataset filtering script and filtered resources; Section 7}\n"
       "    \\revision{1.1}{26.11.2026}{Bilguun}{Phase 3 -- Language Definition (Section 7), work shared equally: UKC sense selection and review of every concept; Mongolian words and glosses; definition of the 15 new concepts (KGE25-4-xxxx); review of the filtering rules and of Section 7}")
open(os.path.join(OUT, "revision_history_row.tex"), "w", encoding="utf-8").write(rev + "\n")
print("written", os.path.join(OUT, "section7_language_definition.tex"))
