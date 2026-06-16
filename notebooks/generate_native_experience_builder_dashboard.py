# Generate a native ArcGIS Experience Builder dashboard from JSON
#
# Run this script in ArcGIS Notebook or paste it into a notebook cell.
#
# It reads the real Experience Builder app resource `config/config.json`,
# generates a one-page dashboard using native Experience Builder widgets, and
# writes the patched JSON back through the ArcGIS API for Python.
#
# Native widgets used:
# - widgets/layout/column
# - widgets/layout/row
# - widgets/common/text
# - the existing widgets/arcgis/arcgis-map widget from your app
#
# No image upload, no SVG, no HTML resource, and no Embed widget are required.

from arcgis.gis import GIS
from datetime import datetime, timezone
from pathlib import Path
import copy
import json
import time


# ---------------------------------------------------------------------
# 1. Configure these values
# ---------------------------------------------------------------------

# Use GIS("home") when running inside ArcGIS Notebook.
USE_GIS_HOME = True

# Used only when USE_GIS_HOME = False.
PORTAL_URL = "https://www.arcgis.com"
USERNAME = "your_username"

# Required items from your own ArcGIS Online or ArcGIS Enterprise portal.
EXB_ITEM_ID = "PASTE_EXPERIENCE_BUILDER_ITEM_ID"
WEBMAP_ITEM_ID = "PASTE_WEB_MAP_ITEM_ID"

MUNICIPALITIES_FEATURE_LAYER_ITEM_ID = "PASTE_MUNICIPALITIES_FEATURE_LAYER_ITEM_ID"
MUNICIPALITIES_FEATURE_SERVICE_URL = "PASTE_MUNICIPALITIES_FEATURE_SERVICE_URL_LAYER_0"

FACILITIES_FEATURE_LAYER_ITEM_ID = "PASTE_FACILITIES_FEATURE_LAYER_ITEM_ID"
FACILITIES_FEATURE_SERVICE_URL = "PASTE_FACILITIES_FEATURE_SERVICE_URL_LAYER_0"

# Optional. Leave as None to detect the first ArcGIS Map widget in the app.
MAP_WIDGET_ID = None

# Safety switch. Keep False to generate backup and preview only.
# Set True only after reviewing the preview JSON path printed by the notebook.
APPLY_CHANGES = False

RESOURCE_NAME = "config/config.json"
ROOT = Path.cwd()
LOG_DIR = ROOT / "experience-builder-ai-logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_TS = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


# ---------------------------------------------------------------------
# 2. Validate configuration and connect
# ---------------------------------------------------------------------

def require_config(name, value):
    if not value or value.startswith("PASTE_"):
        raise ValueError(f"Configure {name} before running this notebook.")


for config_name, config_value in {
    "EXB_ITEM_ID": EXB_ITEM_ID,
    "WEBMAP_ITEM_ID": WEBMAP_ITEM_ID,
    "MUNICIPALITIES_FEATURE_LAYER_ITEM_ID": MUNICIPALITIES_FEATURE_LAYER_ITEM_ID,
    "MUNICIPALITIES_FEATURE_SERVICE_URL": MUNICIPALITIES_FEATURE_SERVICE_URL,
    "FACILITIES_FEATURE_LAYER_ITEM_ID": FACILITIES_FEATURE_LAYER_ITEM_ID,
    "FACILITIES_FEATURE_SERVICE_URL": FACILITIES_FEATURE_SERVICE_URL,
}.items():
    require_config(config_name, config_value)

if USE_GIS_HOME:
    gis = GIS("home")
else:
    gis = GIS(PORTAL_URL, USERNAME)

print("Connected to:", getattr(gis, "url", PORTAL_URL))

items_to_check = {
    "Experience Builder": EXB_ITEM_ID,
    "Web Map": WEBMAP_ITEM_ID,
    "Municipalities Feature Layer": MUNICIPALITIES_FEATURE_LAYER_ITEM_ID,
    "Public Facilities Feature Layer": FACILITIES_FEATURE_LAYER_ITEM_ID,
}

for label, item_id in items_to_check.items():
    item = gis.content.get(item_id)
    if item is None:
        raise ValueError(f"{label} not found: {item_id}")
    print(f"OK: {label} | {item.title} | {item.type}")


# ---------------------------------------------------------------------
# 3. Read and back up the real Experience Builder resource
# ---------------------------------------------------------------------

exb_item = gis.content.get(EXB_ITEM_ID)
current_config = exb_item.resources.get(RESOURCE_NAME, try_json=True)

if not isinstance(current_config, dict):
    raise TypeError(f"Expected dict from {RESOURCE_NAME}, got {type(current_config).__name__}")

backup_path = LOG_DIR / f"before-dashboard-{EXB_ITEM_ID}-{LOG_TS}.json"
backup_path.write_text(json.dumps(current_config, indent=2, ensure_ascii=False), encoding="utf-8")
print("Backup:", backup_path)

patched = copy.deepcopy(current_config)
exb_version = patched.get("exbVersion", "1.17.0")
portal_url = patched.get("attributes", {}).get("portalUrl", getattr(gis, "url", PORTAL_URL))

widgets = patched.setdefault("widgets", {})
layouts = patched.setdefault("layouts", {})
layout_0 = layouts.setdefault("layout_0", {"type": "FIXED", "content": {}, "order": []})


# ---------------------------------------------------------------------
# 4. Helper functions
# ---------------------------------------------------------------------

def find_map_widget_id():
    if MAP_WIDGET_ID:
        return MAP_WIDGET_ID

    for widget_id, widget in widgets.items():
        if widget.get("uri") == "widgets/arcgis/arcgis-map/":
            return widget_id

    for widget_id, widget in widgets.items():
        if "arcgis-map" in widget.get("uri", ""):
            return widget_id

    raise ValueError("No ArcGIS Map widget found. Add a Map widget in Experience Builder first.")


def text_widget(widget_id, label, html):
    return {
        "uri": "widgets/common/text/",
        "version": exb_version,
        "label": label,
        "config": {
            "text": html,
            "style": {"verticalAlign": "start", "wrap": True},
            "placeholder": "Double click to edit text",
        },
        "id": widget_id,
    }


def column_widget(widget_id, layout_id, label, background, border, padding=16, radius=8):
    return {
        "uri": "widgets/layout/column/",
        "version": exb_version,
        "label": label,
        "config": {
            "space": {"distance": 8, "unit": "px"},
            "style": {
                "padding": {"number": [padding, padding, padding, padding], "unit": "px"},
                "justifyContent": "flex-start",
                "alignItems": "stretch",
            },
        },
        "id": widget_id,
        "layouts": {"DEFAULT": {"LARGE": layout_id}},
        "style": {
            "background": {"color": background, "fillType": "fill", "image": {"url": ""}},
            "border": {"type": "solid", "color": border, "width": "1px"},
            "borderRadius": {"number": [radius, radius, radius, radius], "unit": "px"},
        },
    }


def row_widget(widget_id, layout_id, label, background="rgba(0,0,0,0)", padding=0):
    return {
        "uri": "widgets/layout/row/",
        "version": exb_version,
        "label": label,
        "config": {
            "space": 14,
            "style": {
                "padding": {"number": [padding, padding, padding, padding], "unit": "px"},
                "justifyContent": "flex-start",
                "alignItems": "stretch",
            },
        },
        "id": widget_id,
        "layouts": {"DEFAULT": {"LARGE": layout_id}},
        "style": {
            "background": {"color": background, "fillType": "fill", "image": {"url": ""}},
        },
    }


def add_layout(layout_id, layout_type, content, order, padding=0, space=10):
    layouts[layout_id] = {
        "content": content,
        "type": layout_type,
        "label": "Default",
        "order": order,
        "setting": {
            "space": space,
            "padding": {"number": [padding, padding, padding, padding], "unit": "px"},
        },
    }


def auto_height_item(widget_id, height):
    return {
        "type": "WIDGET",
        "widgetId": widget_id,
        "bbox": {"width": "100%", "height": height},
        "setting": {"autoProps": {"height": "AUTO"}},
    }


map_widget_id = find_map_widget_id()
print("Using map widget:", map_widget_id)


# ---------------------------------------------------------------------
# 5. Remove previous generated demo widgets
# ---------------------------------------------------------------------

for widget_id in list(widgets.keys()):
    if widget_id.startswith("widget_ai_") or widget_id.startswith("widget_card_"):
        widgets.pop(widget_id, None)

for layout_id in list(layouts.keys()):
    if layout_id.startswith("layout_ai_") or layout_id.startswith("layout_card_"):
        layouts.pop(layout_id, None)

for wrong_key in ["widget_ai_title", "widget_ai_chart", "widget_ai_table", "widget_ai_notes"]:
    patched.pop(wrong_key, None)


# ---------------------------------------------------------------------
# 6. Design tokens
# ---------------------------------------------------------------------

page_bg = "#eef4f7"
card_bg = "#ffffff"
line = "#d7e3ea"
ink = "#102a43"
muted = "#52616b"
teal = "#137c89"
blue = "#2f80ed"
orange = "#d96c2c"
soft_blue = "#e6f2f6"


# ---------------------------------------------------------------------
# 7. Generate text widgets
# ---------------------------------------------------------------------

widgets["widget_ai_header_title"] = text_widget(
    "widget_ai_header_title",
    "Dashboard Title",
    f'<p><strong style="font-size:30px;color:{ink};">AI Generated GIS Dashboard</strong></p>',
)
widgets["widget_ai_header_subtitle"] = text_widget(
    "widget_ai_header_subtitle",
    "Dashboard Subtitle",
    f'<p><span style="font-size:14px;color:{muted};">A one-page ArcGIS Experience Builder app generated by editing the real <strong>config/config.json</strong> resource.</span></p>',
)
widgets["widget_ai_header_tag"] = text_widget(
    "widget_ai_header_tag",
    "Dashboard Tag",
    f'<p><strong style="font-size:12px;color:{teal};">Notebook driven JSON workflow</strong></p>',
)

widgets["widget_ai_kpi_pop_label"] = text_widget("widget_ai_kpi_pop_label", "Population Label", f'<p><span style="font-size:12px;color:{muted};">Population</span></p>')
widgets["widget_ai_kpi_pop_value"] = text_widget("widget_ai_kpi_pop_value", "Population Value", f'<p><strong style="font-size:30px;color:{teal};">13.9M</strong></p>')
widgets["widget_ai_kpi_pop_note"] = text_widget("widget_ai_kpi_pop_note", "Population Note", f'<p><span style="font-size:11px;color:{muted};">total residents</span></p>')

widgets["widget_ai_kpi_srv_label"] = text_widget("widget_ai_kpi_srv_label", "Services Label", f'<p><span style="font-size:12px;color:{muted};">Monthly services</span></p>')
widgets["widget_ai_kpi_srv_value"] = text_widget("widget_ai_kpi_srv_value", "Services Value", f'<p><strong style="font-size:30px;color:{blue};">35,120</strong></p>')
widgets["widget_ai_kpi_srv_note"] = text_widget("widget_ai_kpi_srv_note", "Services Note", f'<p><span style="font-size:11px;color:{muted};">across monitored areas</span></p>')

widgets["widget_ai_kpi_mun_label"] = text_widget("widget_ai_kpi_mun_label", "Municipalities Label", f'<p><span style="font-size:12px;color:{muted};">Municipalities</span></p>')
widgets["widget_ai_kpi_mun_value"] = text_widget("widget_ai_kpi_mun_value", "Municipalities Value", f'<p><strong style="font-size:30px;color:{orange};">5</strong></p>')
widgets["widget_ai_kpi_mun_note"] = text_widget("widget_ai_kpi_mun_note", "Municipalities Note", f'<p><span style="font-size:11px;color:{muted};">demo layer features</span></p>')

widgets["widget_ai_chart_title"] = text_widget("widget_ai_chart_title", "Chart Title", f'<p><strong style="font-size:17px;color:{ink};">Monthly Services by Municipality</strong></p>')
widgets["widget_ai_chart_rows"] = text_widget(
    "widget_ai_chart_rows",
    "Chart Rows",
    f'<p><strong>Sao Paulo</strong> &nbsp; 18,450 &nbsp; <span style="color:{teal};">##################</span></p>'
    f'<p><strong>Osasco</strong> &nbsp; 7,380 &nbsp; <span style="color:{blue};">#######</span></p>'
    f'<p><strong>Carapicuiba</strong> &nbsp; 4,120 &nbsp; <span style="color:#60a5b3;">####</span></p>'
    f'<p><strong>Barueri</strong> &nbsp; 3,260 &nbsp; <span style="color:{orange};">###</span></p>'
    f'<p><strong>Santana de Parnaiba</strong> &nbsp; 1,910 &nbsp; <span style="color:#f0a35e;">##</span></p>',
)

widgets["widget_ai_table_title"] = text_widget("widget_ai_table_title", "Table Title", f'<p><strong style="font-size:17px;color:{ink};">Municipality Summary</strong></p>')
widgets["widget_ai_table_rows"] = text_widget(
    "widget_ai_table_rows",
    "Table Rows",
    f'<p><span style="font-size:11px;color:{muted};">Municipality | Services | Status</span></p>'
    "<p><strong>Sao Paulo</strong> | 18,450 | Medium priority</p>"
    "<p><strong>Osasco</strong> | 7,380 | Medium priority</p>"
    "<p><strong>Carapicuiba</strong> | 4,120 | High priority</p>"
    "<p><strong>Barueri</strong> | 3,260 | Monitoring</p>"
    "<p><strong>Santana de Parnaiba</strong> | 1,910 | Monitoring</p>",
)

widgets["widget_ai_method"] = text_widget(
    "widget_ai_method",
    "Method Note",
    f'<p><strong style="font-size:15px;color:{ink};">What this proves</strong></p>'
    f'<p><span style="font-size:12px;color:{muted};">The notebook reads a real Experience Builder JSON model, generates a native layout, and writes it back through the ArcGIS API for Python.</span></p>',
)


# ---------------------------------------------------------------------
# 8. Generate native container widgets
# ---------------------------------------------------------------------

widgets["widget_ai_page"] = column_widget("widget_ai_page", "layout_ai_page", "AI Dashboard Page", page_bg, page_bg, padding=22, radius=0)
widgets["widget_ai_header"] = column_widget("widget_ai_header", "layout_ai_header", "Header", card_bg, line, padding=20, radius=8)
widgets["widget_ai_body"] = row_widget("widget_ai_body", "layout_ai_body", "Dashboard Body")
widgets["widget_ai_left"] = column_widget("widget_ai_left", "layout_ai_left", "Left Dashboard Panel", "rgba(0,0,0,0)", "rgba(0,0,0,0)", padding=0, radius=0)
widgets["widget_ai_kpi_row"] = row_widget("widget_ai_kpi_row", "layout_ai_kpi_row", "KPI Row")
widgets["widget_ai_kpi_pop"] = column_widget("widget_ai_kpi_pop", "layout_ai_kpi_pop", "Population Card", card_bg, line, padding=14, radius=8)
widgets["widget_ai_kpi_srv"] = column_widget("widget_ai_kpi_srv", "layout_ai_kpi_srv", "Services Card", card_bg, line, padding=14, radius=8)
widgets["widget_ai_kpi_mun"] = column_widget("widget_ai_kpi_mun", "layout_ai_kpi_mun", "Municipalities Card", card_bg, line, padding=14, radius=8)
widgets["widget_ai_chart_card"] = column_widget("widget_ai_chart_card", "layout_ai_chart_card", "Chart Card", card_bg, line, padding=16, radius=8)
widgets["widget_ai_table_card"] = column_widget("widget_ai_table_card", "layout_ai_table_card", "Table Card", card_bg, line, padding=16, radius=8)
widgets["widget_ai_method_card"] = column_widget("widget_ai_method_card", "layout_ai_method_card", "Method Card", soft_blue, "#c9dde6", padding=14, radius=8)


# ---------------------------------------------------------------------
# 9. Generate native layouts
# ---------------------------------------------------------------------

add_layout("layout_ai_header", "COLUMN", {
    "0": auto_height_item("widget_ai_header_tag", "24px"),
    "1": auto_height_item("widget_ai_header_title", "42px"),
    "2": auto_height_item("widget_ai_header_subtitle", "34px"),
}, ["0", "1", "2"], padding=0, space=2)

for key in ["pop", "srv", "mun"]:
    add_layout(f"layout_ai_kpi_{key}", "COLUMN", {
        "0": auto_height_item(f"widget_ai_kpi_{key}_label", "22px"),
        "1": auto_height_item(f"widget_ai_kpi_{key}_value", "42px"),
        "2": auto_height_item(f"widget_ai_kpi_{key}_note", "22px"),
    }, ["0", "1", "2"], padding=0, space=0)

add_layout("layout_ai_kpi_row", "ROW", {
    "0": {"type": "WIDGET", "widgetId": "widget_ai_kpi_pop", "bbox": {"left": 0, "width": 4, "height": "104px"}, "setting": {"autoProps": {"height": "STRETCH"}}},
    "1": {"type": "WIDGET", "widgetId": "widget_ai_kpi_srv", "bbox": {"left": 4, "width": 4, "height": "104px"}, "setting": {"autoProps": {"height": "STRETCH"}}},
    "2": {"type": "WIDGET", "widgetId": "widget_ai_kpi_mun", "bbox": {"left": 8, "width": 4, "height": "104px"}, "setting": {"autoProps": {"height": "STRETCH"}}},
}, ["0", "1", "2"], padding=0, space=12)

add_layout("layout_ai_chart_card", "COLUMN", {
    "0": auto_height_item("widget_ai_chart_title", "32px"),
    "1": auto_height_item("widget_ai_chart_rows", "144px"),
}, ["0", "1"], padding=0, space=4)

add_layout("layout_ai_table_card", "COLUMN", {
    "0": auto_height_item("widget_ai_table_title", "32px"),
    "1": auto_height_item("widget_ai_table_rows", "150px"),
}, ["0", "1"], padding=0, space=4)

add_layout("layout_ai_method_card", "COLUMN", {
    "0": auto_height_item("widget_ai_method", "76px"),
}, ["0"], padding=0, space=0)

add_layout("layout_ai_left", "COLUMN", {
    "0": {"type": "WIDGET", "widgetId": "widget_ai_kpi_row", "bbox": {"width": "100%", "height": "118px"}, "setting": {"autoProps": {"height": "AUTO"}}},
    "1": {"type": "WIDGET", "widgetId": "widget_ai_chart_card", "bbox": {"width": "100%", "height": "206px"}, "setting": {"autoProps": {"height": "AUTO"}}},
    "2": {"type": "WIDGET", "widgetId": "widget_ai_table_card", "bbox": {"width": "100%", "height": "212px"}, "setting": {"autoProps": {"height": "AUTO"}}},
    "3": {"type": "WIDGET", "widgetId": "widget_ai_method_card", "bbox": {"width": "100%", "height": "96px"}, "setting": {"autoProps": {"height": "AUTO"}}},
}, ["0", "1", "2", "3"], padding=0, space=14)

add_layout("layout_ai_body", "ROW", {
    "0": {"type": "WIDGET", "widgetId": "widget_ai_left", "bbox": {"left": 0, "width": 4, "height": "100%"}, "setting": {"autoProps": {"height": "STRETCH"}}},
    "1": {"type": "WIDGET", "widgetId": map_widget_id, "bbox": {"left": 4, "width": 8, "height": "100%"}, "setting": {"autoProps": {"height": "STRETCH"}}},
}, ["0", "1"], padding=0, space=18)

add_layout("layout_ai_page", "COLUMN", {
    "0": {"type": "WIDGET", "widgetId": "widget_ai_header", "bbox": {"width": "100%", "height": "122px"}, "setting": {"autoProps": {"height": "AUTO"}}},
    "1": {"type": "WIDGET", "widgetId": "widget_ai_body", "bbox": {"width": "100%", "height": "640px"}, "setting": {"autoProps": {"height": "STRETCH"}}},
}, ["0", "1"], padding=0, space=18)


# ---------------------------------------------------------------------
# 10. Update root layout and data sources
# ---------------------------------------------------------------------

layout_0["content"] = {
    "0": {
        "type": "WIDGET",
        "widgetId": "widget_ai_page",
        "bbox": {
            "left": "2.5%",
            "right": "2.5%",
            "top": "3%",
            "bottom": "3%",
            "width": "95%",
            "height": "94%",
        },
        "setting": {
            "autoProps": {"left": False, "right": True, "top": False, "bottom": True},
        },
    },
}
layout_0["order"] = ["0"]

if "page_0" in patched.get("pages", {}):
    patched["pages"]["page_0"]["bodyBackgroundColor"] = page_bg

patched.setdefault("dataSources", {})
patched["dataSources"]["dataSource_municipalities_ai"] = {
    "id": "dataSource_municipalities_ai",
    "type": "FEATURE_LAYER",
    "sourceLabel": "Municipalities",
    "itemId": MUNICIPALITIES_FEATURE_LAYER_ITEM_ID,
    "url": MUNICIPALITIES_FEATURE_SERVICE_URL,
    "portalUrl": portal_url,
}
patched["dataSources"]["dataSource_facilities_ai"] = {
    "id": "dataSource_facilities_ai",
    "type": "FEATURE_LAYER",
    "sourceLabel": "Public Facilities",
    "itemId": FACILITIES_FEATURE_LAYER_ITEM_ID,
    "url": FACILITIES_FEATURE_SERVICE_URL,
    "portalUrl": portal_url,
}

patched["timestamp"] = int(time.time() * 1000)
patched.setdefault("attributes", {})
patched["attributes"]["portalUrl"] = portal_url
patched["attributes"]["aiGeneratedDashboardAtUtc"] = datetime.now(timezone.utc).isoformat()
patched["attributes"]["aiGeneratedDashboard"] = "Native Experience Builder dashboard generated from JSON."

preview_path = LOG_DIR / f"preview-dashboard-{EXB_ITEM_ID}-{LOG_TS}.json"
preview_path.write_text(json.dumps(patched, indent=2, ensure_ascii=False), encoding="utf-8")

print("Preview:", preview_path)
print("Root layout order:", patched["layouts"]["layout_0"]["order"])
print("Generated widgets:", [key for key in patched["widgets"].keys() if key.startswith("widget_ai_")])
print("APPLY_CHANGES:", APPLY_CHANGES)

if APPLY_CHANGES:
    result = exb_item.resources.update(
        folder_name="config",
        file_name="config.json",
        text=json.dumps(patched, ensure_ascii=False),
    )
    print("Dashboard applied:", result)
    reread = exb_item.resources.get(RESOURCE_NAME, try_json=True)
    if isinstance(reread, dict):
        print("Confirmed root layout order:", reread["layouts"]["layout_0"]["order"])
else:
    print("Nothing was written. Review the preview JSON, then set APPLY_CHANGES = True.")

