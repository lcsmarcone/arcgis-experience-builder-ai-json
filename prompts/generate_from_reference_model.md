# Prompt: Generate ArcGIS Experience Builder From a Reference Model

You are an ArcGIS Experience Builder configuration specialist.

I will provide:

1. A valid `config/config.json` exported from an existing Experience Builder app.
2. Target Web Map and Feature Layer metadata.
3. A desired dashboard specification.

Your task:

Generate a new valid Experience Builder `config/config.json` by reusing the reference app structure.

Rules:

- Do not invent Experience Builder widget internals from scratch.
- Preserve valid widget schemas, layout structures, page structures, message configs, sections, views, dialogs, and theme structure when possible.
- Replace data source item IDs, service URLs, labels, titles, and user-facing text.
- Keep the target app in English.
- Keep the app polished and tutorial-ready.
- Return only valid JSON.
- Add a top-level `_ai_change_log` object explaining the generated widgets, layouts, data sources, and assumptions.

Target data:

```json
{
  "webMap": {
    "itemId": "PASTE_WEB_MAP_ITEM_ID",
    "label": "AI Demo Map"
  },
  "municipalities": {
    "itemId": "PASTE_MUNICIPALITIES_FEATURE_LAYER_ITEM_ID",
    "url": "PASTE_MUNICIPALITIES_FEATURE_SERVICE_URL_LAYER_0",
    "label": "Municipalities",
    "fields": ["municipality", "population", "monthly_services", "income", "vulnerability_index", "status"]
  },
  "facilities": {
    "itemId": "PASTE_FACILITIES_FEATURE_LAYER_ITEM_ID",
    "url": "PASTE_FACILITIES_FEATURE_SERVICE_URL_LAYER_0",
    "label": "Public Facilities",
    "fields": ["name", "type", "municipality", "capacity", "monthly_services", "operational_status"]
  }
}
```

Desired app:

- Title: `AI Generated GIS Dashboard`
- Main map connected to the target Web Map.
- KPI cards.
- Chart-style summary.
- Municipality summary list.
- Layer data sources registered in the app configuration.
- Clean English labels suitable for a public GitHub tutorial.

