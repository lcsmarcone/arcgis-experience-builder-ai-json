# Contributing

Thanks for considering a contribution.

This project is intentionally small and practical. It focuses on generating and patching ArcGIS Experience Builder configuration JSON in a way that can be reused by GIS teams.

## Good Pull Requests

Good pull requests usually do one of these things:

- Add a new native Experience Builder widget pattern.
- Improve safety checks before writing `config/config.json`.
- Add support notes for different Experience Builder versions.
- Improve documentation for ArcGIS Online or ArcGIS Enterprise users.
- Add validation, diff reports, or rollback helpers.

## Development Guidelines

- Keep the notebook usable inside ArcGIS Notebook.
- Avoid custom widgets unless the feature explicitly requires them.
- Prefer native Experience Builder JSON structures.
- Keep defaults safe. Write operations should be gated by an explicit flag.
- Do not commit private portal URLs, tokens, usernames, or internal item IDs.
- Keep examples generic and reusable.

## Testing

Before opening a pull request:

1. Run the Python script syntax check:

```bash
python -m py_compile notebooks/generate_native_experience_builder_dashboard.py
```

2. Confirm the notebook JSON is valid:

```bash
python -m json.tool notebooks/generate_native_experience_builder_dashboard.ipynb
```

3. If possible, test against a disposable Experience Builder app first.

