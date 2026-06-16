# Demo Generation Workflow

This demo generates a polished one-page ArcGIS Experience Builder app by editing the real Experience Builder configuration resource:

```text
config/config.json
```

The final notebook is:

```text
notebooks/generate_native_experience_builder_dashboard.ipynb
```

## Generation Steps

1. Connect to ArcGIS Enterprise with `GIS('home')`.
2. Read the Experience Builder item.
3. Read the real app configuration from `resources/config/config.json`.
4. Save a timestamped backup.
5. Remove previously generated `widget_ai_*` test widgets.
6. Generate a new native dashboard layout with:
   - Row and column layout widgets.
   - Text widgets for title, KPIs, chart, table, and method note.
   - The existing map widget.
7. Register the demo Feature Layer data sources.
8. Write the patched JSON back to `config/config.json`.

## Final Demo Page

- English title and public tutorial copy.
- Three KPI cards.
- Chart-style municipality service summary.
- Municipality summary table.
- Existing map widget connected to the Web Map.
- Short note explaining the JSON workflow.

## Production Lesson

AI can help generate Experience Builder apps, but the reliable workflow is to patch a valid Experience Builder JSON document instead of inventing unsupported widget internals from scratch.

The pattern is:

```text
valid app config -> AI-generated JSON patch -> updated Experience Builder app
```
