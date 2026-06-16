# ArcGIS Experience Builder AI JSON

![ArcGIS Experience Builder logo](assets/logos/experience-builder-logo.png)

Generate a native ArcGIS Experience Builder dashboard by editing the real app JSON configuration with a notebook-driven workflow.

This repository demonstrates a practical idea:

```text
prompt -> JSON patch -> Experience Builder app
```

Experience Builder apps are structured documents. In ArcGIS Enterprise and ArcGIS Online, the visual app configuration is stored as an item resource, usually:

```text
config/config.json
```

The notebook in this project reads that real configuration, creates a native one-page dashboard, saves a backup and preview, and can write the updated JSON back through the ArcGIS API for Python.

![Generated dashboard](assets/screenshots/dashboard-experience-builder.png)

## What This Builds

- A one-page ArcGIS Experience Builder dashboard.
- KPI cards.
- A chart-style summary.
- A municipality summary panel.
- A method note explaining the JSON workflow.
- The existing Map widget from your Experience Builder app.
- Feature Layer data sources registered in the app config.

The generated app uses only native Experience Builder widgets:

- `widgets/layout/column`
- `widgets/layout/row`
- `widgets/common/text`
- `widgets/arcgis/arcgis-map`

No custom widget, HTML upload, SVG upload, PNG panel, or Embed widget is required.

## Repository Structure

```text
.
├── assets/
│   ├── logos/
│   └── screenshots/
├── data/
│   ├── municipalities_demo.geojson
│   ├── public_facilities.geojson
│   └── municipality_indicators.csv
├── docs/
├── notebooks/
│   ├── generate_native_experience_builder_dashboard.ipynb
│   └── generate_native_experience_builder_dashboard.py
└── prompts/
```

## Requirements

- ArcGIS Online or ArcGIS Enterprise.
- An Experience Builder app with at least one Map widget.
- A Web Map item.
- Two hosted Feature Layers, or your own equivalent layers.
- ArcGIS Notebook, or a Python environment with `arcgis` installed.

ArcGIS Notebook normally already includes the ArcGIS API for Python.

## Quick Start

1. Publish the sample files in `data/` as hosted Feature Layers, or use your own layers.
2. Create a Web Map with those layers.
3. Create a blank Experience Builder app and add a Map widget connected to your Web Map.
4. Open `notebooks/generate_native_experience_builder_dashboard.ipynb`.
5. Replace the placeholder IDs and URLs in the configuration section:

```python
EXB_ITEM_ID = "PASTE_EXPERIENCE_BUILDER_ITEM_ID"
WEBMAP_ITEM_ID = "PASTE_WEB_MAP_ITEM_ID"
MUNICIPALITIES_FEATURE_LAYER_ITEM_ID = "PASTE_MUNICIPALITIES_FEATURE_LAYER_ITEM_ID"
MUNICIPALITIES_FEATURE_SERVICE_URL = "PASTE_MUNICIPALITIES_FEATURE_SERVICE_URL_LAYER_0"
FACILITIES_FEATURE_LAYER_ITEM_ID = "PASTE_FACILITIES_FEATURE_LAYER_ITEM_ID"
FACILITIES_FEATURE_SERVICE_URL = "PASTE_FACILITIES_FEATURE_SERVICE_URL_LAYER_0"
```

6. Run once with:

```python
APPLY_CHANGES = False
```

7. Review the backup and preview paths printed by the notebook.
8. Set:

```python
APPLY_CHANGES = True
```

9. Run again and refresh Experience Builder.

## Important Safety Notes

The notebook edits the real Experience Builder resource:

```text
config/config.json
```

It creates timestamped backups and previews under:

```text
experience-builder-ai-logs/
```

Keep `APPLY_CHANGES = False` until you have reviewed the preview JSON.

## Why This Approach Works

The reliable pattern is not to invent private Experience Builder internals from scratch. The reliable pattern is to:

1. Start from a valid Experience Builder app.
2. Read the real `config/config.json`.
3. Let AI generate or patch native JSON structures.
4. Write the result back through the ArcGIS API for Python.

That is still AI-generated GIS application development, but grounded in a valid app model.

## Documentation

- [Project idea](docs/project-idea.md)
- [Recommended workflow](docs/recommended-workflow.md)
- [Demo generation workflow](docs/demo-generation-workflow.md)
- [Screenshot checklist](docs/screenshot-checklist.md)

## Contributing

Pull requests are welcome. Useful improvements include:

- More Experience Builder widget templates.
- Safer schema validation.
- Better support for ArcGIS Online and Enterprise version differences.
- Additional dashboard layout examples.
- Automated config diff reports.

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT License. See [LICENSE](LICENSE).

