"""Team 4 - Phase 5 Entity Definition: semantic mapping of the Karma input files with Web-Karma.

The script drives a running Karma server (Web-Karma v2.5.8, http://localhost:8080) through the same
commands its web UI sends, so that every model is a genuine Karma model (R2RML + worksheet history)
and every triple is produced by Karma's own RDF generator:

  1. ImportOntologyCommand      - Team4_Teleology_v2.owl
  2. ImportCSVFileCommand       - each karma_input/<EType>.csv
  3. SetMetaPropertyCommand     - column `uri`          -> isUriOfClass <EType>
                                  column `<prop>_uri`   -> isUriOfClass Entity_GID_1 (link target)
  4. SetSemanticTypeCommand     - every data column     -> etg:<prop> of <EType>, with the xsd type of
                                  the property range and the language tag for has_name_GID-2@en / @mn
  5. ChangeInternalNodeLinksCommand - <EType> --etg:<prop>--> Entity_GID_1 for each `<prop>_uri` column
  6. GenerateR2RMLModelCommand  - karma_models/<EType>-model.ttl
  7. PublishRDFCommand          - karma_rdf/<EType>.nt

The targets of the object properties are typed Entity_GID_1 (the root EType, superclass of every leaf):
the referenced column may mix ETypes (Soum / District / Aimag ...), and each referenced entity is typed
with its own leaf EType in its own file. Finally all files are merged into kg/Team4_Tourism_KG.ttl.

Usage: start Karma (Karma.exe, or Tomcat of the Karma bundle), then  python karma_mapping.py [EType ...]
"""
import csv
import json
import sys
import time
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
KG = HERE.parent / "Team4_Phase5_KG"
KIN = KG / "karma_input"
OWL = KG / "teleology" / "Team4_Teleology_v2.owl"
TTL = KG / "teleology" / "Team4_Teleology_v2.ttl"
OUT_MODELS = KG / "karma_models"
OUT_RDF = KG / "karma_rdf"
OUT_KG = KG / "kg"

KARMA = "http://localhost:8080/"
ETG = "http://knowdive.disi.unitn.it/etype#"
XSD = "http://www.w3.org/2001/XMLSchema#"
KMDEV = "http://isi.edu/integration/karma/dev#"
ROOT_ETYPE = "Entity_GID_1"
RES = "https://w3id.org/kge-mn/tourism/resource/"


# ---------------------------------------------------------------- ontology: property ranges
def datatype_ranges():
    import rdflib
    from rdflib.namespace import OWL as O, RDF, RDFS
    g = rdflib.Graph().parse(TTL)
    out = {}
    for p in g.subjects(RDF.type, O.DatatypeProperty):
        for r in g.objects(p, RDFS.range):
            out[str(p)[len(ETG):]] = str(r)
    return out


# ---------------------------------------------------------------- Karma client
class Karma:
    def __init__(self):
        self.s = requests.Session()
        self.ws = self.s.get(KARMA + "KarmaServlet", params={"rand": int(time.time())}).json()["workspaceId"]

    def post(self, cmd, **kw):
        data = {"workspaceId": self.ws, "command": cmd, "selectionName": "DEFAULT_TEST"}
        data.update(kw)
        r = self.s.post(KARMA + "RequestController", data=data)
        r.raise_for_status()
        js = r.json()
        for e in js.get("elements", []):
            if e.get("updateType") == "KarmaError":
                raise RuntimeError(f"{cmd}: {e.get('Error')}")
        return js

    def import_file(self, cmd, path, **opts):
        with open(path, "rb") as fh:
            r = self.s.post(KARMA + "RequestController",
                            params={"workspaceId": self.ws, "filter": "false", "isPreview": "true", "command": cmd},
                            files={"files[]": (Path(path).name, fh)})
        cid = r.json()["elements"][0]["commandId"]
        o = dict(commandId=cid, execute="true", interactionType="importTable", isUserInteraction="true",
                 savePreset="false", columnsJson="")
        o.update(opts)
        return self.post(cmd, **o)

    @staticmethod
    def info(ws, hnode=None, extra=()):
        ni = []
        if hnode:
            ni.append({"name": "hNodeId", "value": hnode, "type": "hNodeId"})
        ni.append({"name": "worksheetId", "value": ws, "type": "worksheetId"})
        ni.append({"name": "selectionName", "value": "DEFAULT_TEST", "type": "other"})
        ni.extend(extra)
        return json.dumps(ni)

    def set_uri_of_class(self, ws, hnode, cls, node_id):
        st = [{"FullType": KMDEV + "classLink", "DomainUri": ETG + cls, "DomainId": ETG + node_id,
               "DomainLabel": "etg:" + node_id, "isPrimary": True, "isProvenance": False}]
        extra = [{"name": "metaPropertyName", "value": "isUriOfClass", "type": "other"},
                 {"name": "metaPropertyUri", "value": ETG + cls, "type": "other"},
                 {"name": "metaPropertyId", "value": ETG + node_id, "type": "other"},
                 {"name": "SemanticTypesArray", "value": st, "type": "other"},
                 {"name": "trainAndShowUpdates", "value": False, "type": "other"},
                 {"name": "rdfLiteralType", "value": "", "type": "other"},
                 {"name": "language", "value": "", "type": "other"}]
        return self.post("SetMetaPropertyCommand", worksheetId=ws, hNodeId=hnode,
                         metaPropertyName="isUriOfClass", metaPropertyUri=ETG + cls, metaPropertyId=ETG + node_id,
                         SemanticTypesArray=json.dumps(st), trainAndShowUpdates="false", rdfLiteralType="",
                         language="", newInfo=self.info(ws, hnode, extra))

    def set_semantic_type(self, ws, hnode, prop, cls, node_id, literal="", lang=""):
        st = [{"FullType": ETG + prop, "DomainUri": ETG + cls, "DomainId": ETG + node_id,
               "DomainLabel": "etg:" + node_id, "isPrimary": True, "isProvenance": False}]
        extra = [{"name": "SemanticTypesArray", "value": st, "type": "other"},
                 {"name": "trainAndShowUpdates", "value": False, "type": "other"},
                 {"name": "rdfLiteralType", "value": literal, "type": "other"},
                 {"name": "language", "value": lang, "type": "other"}]
        return self.post("SetSemanticTypeCommand", worksheetId=ws, hNodeId=hnode,
                         SemanticTypesArray=json.dumps(st), trainAndShowUpdates="false",
                         rdfLiteralType=literal, language=lang, newInfo=self.info(ws, hnode, extra))

    def add_links(self, ws, alignment_id, edges):
        ne = [{"edgeSourceId": ETG + s_id, "edgeSourceUri": ETG + s_cls, "edgeTargetId": ETG + t_id,
               "edgeTargetUri": ETG + t_cls, "edgeId": ETG + prop, "isProvenance": False}
              for s_id, s_cls, t_id, t_cls, prop in edges]
        extra = [{"name": "alignmentId", "value": alignment_id, "type": "other"},
                 {"name": "initialEdges", "value": [], "type": "other"},
                 {"name": "newEdges", "value": ne, "type": "other"}]
        return self.post("ChangeInternalNodeLinksCommand", worksheetId=ws, alignmentId=alignment_id,
                         initialEdges="[]", newEdges=json.dumps(ne), newInfo=self.info(ws, extra=extra))

    def set_properties(self, ws, **kw):
        pr = {"hasPrefix": False, "hasBaseURI": False, "graphLabel": kw.get("graphLabel", ""),
              "hasServiceProperties": False}
        if "prefix" in kw:
            pr.update(hasPrefix=True, prefix=kw["prefix"])
        if "baseURI" in kw:
            pr.update(hasBaseURI=True, baseURI=kw["baseURI"])
        return self.post("SetWorksheetPropertiesCommand", worksheetId=ws, properties=json.dumps(pr),
                         newInfo=self.info(ws, extra=[{"name": "properties", "value": pr, "type": "other"}]))

    def publish_model(self, ws, graph_uri=""):
        # with a graph URI the model is also stored in Karma's model repository (karma_models), so the
        # Karma desktop app offers it ("apply existing model") as soon as the same CSV is imported
        store = KARMA + "openrdf-sesame/repositories/karma_models" if graph_uri else ""
        js = self.post("GenerateR2RMLModelCommand", worksheetId=ws, tripleStoreUrl=store, graphUri=graph_uri,
                       modelUri="", newInfo=self.info(ws))
        return next(e["fileUrl"] for e in js["elements"] if e.get("updateType") == "PublishR2RMLUpdate")

    def publish_rdf(self, ws):
        js = self.post("PublishRDFCommand", worksheetId=ws, addInverseProperties="false", saveToStore="false",
                       hostName="", dbName="", userName="", password="", modelName="karma",
                       tripleStoreUrl="http://localhost:8080/openrdf-sesame/repositories/karma_data",
                       graphUri="", replaceContext="false", generateBloomFilters="false", newInfo=self.info(ws))
        up = next(e for e in js["elements"] if e.get("updateType") == "PublishRDFUpdate")
        return up["fileUrl"], json.loads(up.get("errorReport") or "[]")

    def name_stored_models(self):
        """Karma's "apply existing model" dialog lists only models with km-dev:modelName."""
        update = ("PREFIX km-dev: <http://isi.edu/integration/karma/dev#> "
                  "INSERT { GRAPH ?g { ?m km-dev:modelName ?l } } WHERE { GRAPH ?g { ?m a km-dev:R2RMLMapping ; "
                  "km-dev:hasModelLabel ?l . FILTER NOT EXISTS { ?m km-dev:modelName ?x } } }")
        self.s.post(KARMA + "openrdf-sesame/repositories/karma_models/statements",
                    data={"update": update}).raise_for_status()

    def delete_worksheet(self, ws):
        self.post("DeleteWorksheetCommand", worksheetId=ws, newInfo=self.info(ws))

    def download(self, rel, dest):
        r = self.s.get(KARMA + rel)
        r.raise_for_status()
        dest.write_bytes(r.content)


# ---------------------------------------------------------------- mapping of one EType file
def map_file(k, path, ranges, log):
    etype = path.stem
    node = etype + "1"
    js = k.import_file("ImportCSVFileCommand", path, delimiter=",", CSVHeaderLineIndex="1", startRowIndex="2",
                       textQualifier='"', encoding="UTF-8", maxNumLines="-1")
    ws = next(w["worksheetId"] for e in js["elements"] if e.get("updateType") == "WorksheetListUpdate"
              for w in e["worksheets"] if w["title"] == path.name)
    cols = {c["columnName"]: c["hNodeId"] for e in js["elements"] if "columns" in e for c in e["columns"]}

    k.set_uri_of_class(ws, cols["uri"], etype, node)
    links, n_target, alignment_id = [], 0, None
    for col, hn in cols.items():
        if col == "uri":
            continue
        if col.endswith("_uri"):                       # object property -> referenced entity
            n_target += 1
            t_node = f"{ROOT_ETYPE}{n_target}"
            r = k.set_uri_of_class(ws, hn, ROOT_ETYPE, t_node)
            links.append((node, etype, t_node, ROOT_ETYPE, col[:-len("_uri")]))
            log.append((etype, col, "object", col[:-len("_uri")], ROOT_ETYPE, ""))
        else:                                          # data property
            prop, _, lang = col.partition("@")
            literal = ranges.get(prop, XSD + "string")
            r = k.set_semantic_type(ws, hn, prop, etype, node, literal, lang)
            log.append((etype, col, "data", prop, literal.replace(XSD, "xsd:"), lang))
        alignment_id = next((e["alignmentId"] for e in r["elements"] if "alignmentId" in e), alignment_id)
    if links:
        k.add_links(ws, alignment_id, links)

    k.set_properties(ws, prefix="tr", baseURI=RES, graphLabel=etype)
    model_url = k.publish_model(ws, f"http://localhost:8080/kge-mn/models/{etype}")
    rdf_url, errors = k.publish_rdf(ws)
    k.download(model_url, OUT_MODELS / f"{etype}-model.ttl")
    k.download(rdf_url, OUT_RDF / f"{etype}.nt")
    k.delete_worksheet(ws)
    return errors


def merge():
    import rdflib
    g = rdflib.Graph()
    g.bind("etg", ETG)
    g.bind("res", RES)
    g.bind("xsd", XSD)
    for f in sorted(OUT_RDF.glob("*.nt")):
        g.parse(f, format="nt")
    OUT_KG.mkdir(exist_ok=True)
    g.serialize(OUT_KG / "Team4_Tourism_KG.ttl", format="turtle")
    g.serialize(OUT_KG / "Team4_Tourism_KG.nt", format="nt")
    return g


def main():
    only = set(sys.argv[1:])
    for d in (OUT_MODELS, OUT_RDF):
        d.mkdir(exist_ok=True)
    ranges = datatype_ranges()
    k = Karma()
    k.import_file("ImportOntologyCommand", OWL)
    print("Karma workspace", k.ws, "- ontology imported")

    log, report = [], []
    for path in sorted(KIN.glob("*.csv")):
        if only and path.stem not in only:
            continue
        t = time.time()
        errors = map_file(k, path, ranges, log)
        n = sum(1 for _ in open(OUT_RDF / f"{path.stem}.nt", encoding="utf-8") if _.strip())
        report.append({"etype": path.stem, "triples": n, "karma_errors": len(errors)})
        print(f"  {path.stem:45s} {n:7d} triples  {len(errors)} errors  {time.time() - t:5.1f}s")

    k.name_stored_models()
    with open(KG / "karma_semantic_types.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["etype", "column", "kind", "property", "range_or_target", "language"])
        w.writerows(log)

    if not only:
        g = merge()
        summary = {"files": len(report), "triples_by_file": sum(r["triples"] for r in report),
                   "triples_merged": len(g), "karma_errors": sum(r["karma_errors"] for r in report),
                   "per_etype": report}
        (KG / "karma_summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
        print(json.dumps({k_: v for k_, v in summary.items() if k_ != "per_etype"}, indent=1))


if __name__ == "__main__":
    main()
