"""Team 4 - PFSheet (Purpose Formalization sheet), revised after the Phase 1 feedback (2026-12-09).
Sheet 'PFSheet' follows the course template (Persona, Scenario, Competency Question, Entities, Properties, Focus);
the other sheets give the details of the report (Section 5): personas, scenarios, ETypes, properties, relationships.
Usage: python build_pfsheet.py  ->  PFSheet.xlsx
"""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

FOCUS = {"AdministrativeUnit": "Common", "GeographicFeature": "Common", "TouristAttraction": "Core",
         "Accommodation": "Core", "Activity": "Core", "ServicePoint": "Contextual", "ActivityOffer": "Contextual",
         "TourRoute": "Contextual", "RouteStop": "Contextual"}
FILL = {"Common": "DDEBF7", "Core": "C6E0B4", "Contextual": "FCE4D6"}

PERSONAS = [
    ("Emma", "Independent foreign traveller, 30",
     "She visits Mongolia for three weeks in summer and plans her trip herself. She wants to know what to see in each aimag, where to sleep and which services are on the way."),
    ("Bold", "Domestic family traveller, 41",
     "Every summer he goes on a lake holiday with his family. He compares ger camps near a lake and checks for restaurants and fuel stations nearby."),
    ("Naraa", "Tour operator, 36",
     "She designs multi-day tours from Ulaanbaatar and needs to know which destinations and activities can be combined on one route, and what they cost."),
    ("Ganaa", "Ger camp owner, 48",
     "He runs a ger camp near Khuvsgul Lake and wants to know his competitors and possible partners for activities."),
    ("Khulan", "Researcher at an aimag tourism department, 33",
     "She studies how attractions and tourism services are spread over the aimags, to help regional planning."),
]
SCENARIOS = [
    ("S1", "Emma", "Planning a visit to an aimag", "Before her trip, Emma looks for the attractions in Khuvsgul aimag and in its soums."),
    ("S2", "Bold", "Finding accommodation near a lake", "Bold looks for ger camps and resorts close to Khuvsgul Lake that are open when his family travels."),
    ("S3", "Naraa", "Designing a tour route", "Naraa checks existing routes from Ulaanbaatar and the stops they visit, in order."),
    ("S4", "Emma", "Finding nearby services", "On the road, Emma checks which restaurants, hotels and fuel stations are near her next destination and when they are open."),
    ("S5", "Ganaa", "Studying competitors and partners", "Ganaa lists the other accommodations and activity providers around his camp."),
    ("S6", "Khulan", "Analysing natural resources and services", "Khulan counts natural features and tourism services per aimag to compare regions."),
    ("S7", "Emma", "Choosing activities", "Emma checks which activities (horse riding, kayaking, etc.) are offered at a destination, in which season and by whom."),
    ("S8", "Naraa", "Pricing a tour package", "Naraa compares the prices and durations of activities to calculate the price of a package tour."),
    ("S9", "Khulan", "Finding service gaps", "Khulan looks for tourist areas that have no basic services such as fuel or medical help."),
]
# (id, persona, scenario, question, ETypes, properties, type)
CQS = [
    ("CQ1", "Emma", "S1", "Which tourist attractions are located in Khuvsgul aimag, and in which soums?",
     ["TouristAttraction", "AdministrativeUnit"], "name; attraction_type; level; is located in; is part of", "look-up, path"),
    ("CQ2", "Bold", "S2", "Which ger camps and resorts are located within 20 km of Khuvsgul Lake?",
     ["Accommodation", "GeographicFeature"], "name; accommodation_type; latitude; longitude; capacity; open_season", "spatial filter"),
    ("CQ3", "Naraa", "S3", "Which tour routes start in Ulaanbaatar, how many days do they take and which attractions do they visit, in order?",
     ["TourRoute", "RouteStop", "TouristAttraction", "AdministrativeUnit"], "name; duration_days; starts at; stop_order; day_number; visits", "path, order"),
    ("CQ4", "Emma", "S4", "Which restaurants, accommodations and fuel stations are within 10 km of Terkhiin Tsagaan Lake, and what are their opening hours?",
     ["ServicePoint", "Accommodation", "GeographicFeature"], "name; service_type; opening_hours; latitude; longitude", "spatial filter, service point"),
    ("CQ5", "Ganaa", "S5", "Which other accommodations in the same soum as my camp offer horse riding, and what is their capacity?",
     ["Accommodation", "AdministrativeUnit", "ActivityOffer", "Activity"], "name; capacity; is located in; provides; is offered as", "path"),
    ("CQ6", "Khulan", "S6", "How many lakes, mountains and rivers are recorded in each aimag?",
     ["GeographicFeature", "AdministrativeUnit"], "feature_type; is located in; is part of; level", "aggregation"),
    ("CQ7", "Emma", "S7", "Which activities can be done at Khuvsgul Lake in summer, who offers them and at what price?",
     ["Activity", "ActivityOffer", "Accommodation", "GeographicFeature"], "name; season; price; currency; takes place at; provides", "temporal, price"),
    ("CQ8", "Khulan", "S6", "Which aimag has the largest number of accommodations and service points per tourist attraction?",
     ["AdministrativeUnit", "Accommodation", "ServicePoint", "TouristAttraction"], "is located in; is part of; level; service_type", "aggregation, service point"),
    ("CQ9", "Bold", "S2", "Which ger camps and resorts near Khuvsgul Lake are still open in September, and how many guests can they host?",
     ["Accommodation", "TouristAttraction", "GeographicFeature"], "name; accommodation_type; open_season; capacity; listed near; is situated at", "temporal"),
    ("CQ10", "Emma", "S7", "Which accommodations are open in winter, and which activities do they offer?",
     ["Accommodation", "ActivityOffer", "Activity"], "name; open_season; season; provides; is offered as", "temporal"),
    ("CQ11", "Naraa", "S8", "For each activity offered at Khuvsgul Lake, what are the lowest and the highest prices, and in which currency?",
     ["Activity", "ActivityOffer", "GeographicFeature"], "name; price; currency; takes place at", "price, aggregation"),
    ("CQ12", "Naraa", "S8", "Which activity offers in summer cost less than 10 USD, how long do they take and who offers them?",
     ["ActivityOffer", "Activity", "Accommodation"], "season; price; currency; duration_hours; provides", "temporal, price"),
    ("CQ13", "Emma", "S4", "Which restaurants and fuel stations in the soum of Terkhiin Tsagaan Lake are open after 20:00?",
     ["ServicePoint", "AdministrativeUnit", "GeographicFeature"], "name; service_type; opening_hours; is located in", "temporal, service point"),
    ("CQ14", "Khulan", "S9", "Which soums with a tourist attraction have no fuel station and no medical point?",
     ["AdministrativeUnit", "TouristAttraction", "ServicePoint"], "level; is located in; service_type", "negation, service point"),
]
ETYPES = [
    ("AdministrativeUnit", "Strong", "An aimag, soum or the capital city; soums are part of aimags."),
    ("TouristAttraction", "Strong", "A place that tourists visit (monument, monastery, national park, natural site)."),
    ("GeographicFeature", "Strong", "A natural feature such as a lake, mountain or river."),
    ("Accommodation", "Strong", "A ger camp, resort, hotel or guesthouse."),
    ("ServicePoint", "Strong", "A service useful for tourists: restaurant, fuel station, shop or medical point."),
    ("Activity", "Strong", "A type of tourist activity (horse riding, kayaking, hiking, etc.)."),
    ("ActivityOffer", "Weak", "An activity offered by one accommodation at one place in one season."),
    ("TourRoute", "Strong", "A multi-day itinerary offered by tour operators."),
    ("RouteStop", "Weak", "One stop of a tour route, with its order."),
]
# (EType, property, datatype, key, focus, note)
PROPS = [
    ("AdministrativeUnit", "unit_id", "string", "PK", "Common", ""),
    ("AdministrativeUnit", "name", "string", "", "Common", ""),
    ("AdministrativeUnit", "level", "string", "", "Common", "aimag / soum / capital / district"),
    ("AdministrativeUnit", "code", "string", "", "Common", ""),
    ("AdministrativeUnit", "area_km2", "decimal", "", "Common", ""),
    ("AdministrativeUnit", "part_of_unit_id", "string", "FK", "Common", "is part of"),
    ("TouristAttraction", "attraction_id", "string", "PK", "Core", ""),
    ("TouristAttraction", "name", "string", "", "Core", ""),
    ("TouristAttraction", "attraction_type", "string", "", "Core", ""),
    ("TouristAttraction", "description", "string", "", "Core", ""),
    ("TouristAttraction", "latitude, longitude", "decimal", "", "Common", ""),
    ("TouristAttraction", "entrance_fee", "decimal", "", "Contextual", "price"),
    ("TouristAttraction", "located_in_unit_id", "string", "FK", "Common", "is located in"),
    ("TouristAttraction", "situated_at_feature_id", "string", "FK", "Core", "is situated at"),
    ("GeographicFeature", "feature_id", "string", "PK", "Common", ""),
    ("GeographicFeature", "name", "string", "", "Common", ""),
    ("GeographicFeature", "feature_type", "string", "", "Common", ""),
    ("GeographicFeature", "latitude, longitude", "decimal", "", "Common", ""),
    ("GeographicFeature", "elevation_m", "decimal", "", "Common", ""),
    ("GeographicFeature", "located_in_unit_id", "string", "FK", "Common", "is located in"),
    ("Accommodation", "accommodation_id", "string", "PK", "Core", ""),
    ("Accommodation", "name", "string", "", "Core", ""),
    ("Accommodation", "accommodation_type", "string", "", "Core", ""),
    ("Accommodation", "capacity", "integer", "", "Core", ""),
    ("Accommodation", "latitude, longitude", "decimal", "", "Common", ""),
    ("Accommodation", "phone", "string", "", "Common", ""),
    ("Accommodation", "open_season", "string", "", "Contextual", "temporal: months open, e.g. 05-10"),
    ("Accommodation", "located_in_unit_id", "string", "FK", "Common", "is located in"),
    ("ServicePoint", "service_id", "string", "PK", "Contextual", ""),
    ("ServicePoint", "name", "string", "", "Contextual", ""),
    ("ServicePoint", "service_type", "string", "", "Contextual", "restaurant / fuel station / shop / medical point"),
    ("ServicePoint", "opening_hours", "string", "", "Contextual", "temporal: OSM opening_hours syntax"),
    ("ServicePoint", "latitude, longitude", "decimal", "", "Common", ""),
    ("ServicePoint", "phone", "string", "", "Common", ""),
    ("ServicePoint", "located_in_unit_id", "string", "FK", "Common", "is located in"),
    ("Activity", "activity_id", "string", "PK", "Core", ""),
    ("Activity", "name", "string", "", "Core", ""),
    ("Activity", "activity_category", "string", "", "Core", ""),
    ("ActivityOffer", "accommodation_id", "string", "PK, FK", "Contextual", "provides"),
    ("ActivityOffer", "activity_id", "string", "PK, FK", "Contextual", "is offered as"),
    ("ActivityOffer", "season", "string", "PK", "Contextual", "temporal: summer / winter"),
    ("ActivityOffer", "price", "decimal", "", "Contextual", "price"),
    ("ActivityOffer", "currency", "string", "", "Contextual", "price"),
    ("ActivityOffer", "duration_hours", "decimal", "", "Contextual", "temporal"),
    ("ActivityOffer", "feature_id", "string", "FK", "Contextual", "takes place at"),
    ("TourRoute", "route_id", "string", "PK", "Contextual", ""),
    ("TourRoute", "name", "string", "", "Contextual", ""),
    ("TourRoute", "duration_days", "integer", "", "Contextual", "temporal"),
    ("TourRoute", "start_unit_id", "string", "FK", "Contextual", "starts at"),
    ("TourRoute", "operator", "string", "", "Contextual", ""),
    ("RouteStop", "route_id", "string", "PK, FK", "Contextual", "consists of"),
    ("RouteStop", "stop_order", "integer", "PK", "Contextual", ""),
    ("RouteStop", "day_number", "integer", "", "Contextual", "temporal"),
    ("RouteStop", "attraction_id", "string", "FK", "Contextual", "is visited at"),
]
RELS = [
    ("AdministrativeUnit", "is part of", "AdministrativeUnit", "N:1", "Non-identifying"),
    ("TouristAttraction", "is located in", "AdministrativeUnit", "N:1", "Non-identifying"),
    ("GeographicFeature", "is located in", "AdministrativeUnit", "N:1", "Non-identifying"),
    ("Accommodation", "is located in", "AdministrativeUnit", "N:1", "Non-identifying"),
    ("ServicePoint", "is located in", "AdministrativeUnit", "N:1", "Non-identifying"),
    ("TouristAttraction", "is situated at", "GeographicFeature", "N:1", "Non-identifying"),
    ("Accommodation", "provides", "ActivityOffer", "1:N", "Identifying"),
    ("Activity", "is offered as", "ActivityOffer", "1:N", "Identifying"),
    ("TourRoute", "consists of", "RouteStop", "1:N", "Identifying"),
    ("TouristAttraction", "is visited at", "RouteStop", "1:N", "Non-identifying"),
    ("TourRoute", "starts at", "AdministrativeUnit", "N:1", "Non-identifying"),
    ("ActivityOffer", "takes place at", "GeographicFeature", "N:1", "Non-identifying"),
]

HEAD = PatternFill("solid", fgColor="1F3864")
thin = Side(style="thin", color="999999")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)


def sheet(wb, title, header, rows, widths, first=False):
    ws = wb.active if first else wb.create_sheet()
    ws.title = title
    ws.append(header)
    for c in ws[1]:
        c.font, c.fill = Font(bold=True, color="FFFFFF"), HEAD
        c.alignment = Alignment(vertical="center", wrap_text=True)
    for r in rows:
        ws.append(list(r))
    for row in ws.iter_rows():
        for c in row:
            c.border = BORDER
            if c.row > 1:
                c.alignment = Alignment(vertical="top", wrap_text=True)
    for i, w in enumerate(widths):
        ws.column_dimensions[chr(65 + i)].width = w
    ws.freeze_panes = "A2"
    return ws


def etype_cqs(e):
    return ", ".join(q[0] for q in CQS if e in q[4])


wb = Workbook()
ws = sheet(wb, "PFSheet", ["Persona", "Scenario", "Competency Question", "Entities", "Properties", "Focus"],
           [(p, f"{s} {next(x[2] for x in SCENARIOS if x[0] == s)}", f"{i}. {q}", "; ".join(es), props,
             "; ".join(f"{e} ({FOCUS[e]})" for e in es)) for i, p, s, q, es, props, _ in CQS],
           [10, 30, 60, 38, 46, 52], first=True)
sheet(wb, "Personas", ["Persona", "Profile", "Needs"], PERSONAS, [10, 36, 90])
sheet(wb, "Scenarios", ["ID", "Persona", "Scenario", "Description", "CQs"],
      [(s, p, t, d, ", ".join(q[0] for q in CQS if q[2] == s)) for s, p, t, d in SCENARIOS], [6, 10, 34, 80, 14])
sheet(wb, "CQs", ["ID", "Persona", "Scenario", "Competency question", "ETypes involved", "Type of question"],
      [(i, p, s, q, ", ".join(es), t) for i, p, s, q, es, _, t in CQS], [6, 10, 9, 70, 50, 24])
ws = sheet(wb, "ETypes", ["EType", "Focus", "Kind", "Description", "CQs"],
           [(e, FOCUS[e], k, d, etype_cqs(e)) for e, k, d in ETYPES], [20, 12, 8, 70, 40])
for r in range(2, ws.max_row + 1):
    ws.cell(r, 2).fill = PatternFill("solid", fgColor=FILL[ws.cell(r, 2).value])
ws = sheet(wb, "Properties", ["EType", "Property", "Datatype", "Key", "Focus", "Relationship / note"], PROPS,
           [20, 24, 10, 8, 12, 46])
for r in range(2, ws.max_row + 1):
    ws.cell(r, 5).fill = PatternFill("solid", fgColor=FILL[ws.cell(r, 5).value])
sheet(wb, "Relationships", ["From", "Relationship", "To", "Cardinality", "Type"], RELS, [20, 16, 20, 12, 16])
sheet(wb, "Changes", ["Date", "Change"], [
    ("2026-11-04", "Version 1 (Phase 1): 8 CQs, 9 ETypes."),
    ("2026-11-19", "Phase 2: TourRoute.start_point replaced by start_unit_id (starts at); ActivityOffer.feature_id added (takes place at)."),
    ("2026-12-09", "Revised after the Phase 1 feedback: sheet aligned with the report (Section 5); 6 CQs added (CQ9-CQ14) on time, price and service points; scenarios S8 and S9 added; sheets for personas, scenarios, ETypes, properties and relationships."),
], [12, 120])
out = Path(__file__).resolve().parent / "PFSheet.xlsx"
wb.save(out)
print(out, len(CQS), "CQs")
