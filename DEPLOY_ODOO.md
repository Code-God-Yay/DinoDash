# Deploying the `web/` static site under Odoo

This document describes a simple way to host the game's static site inside an Odoo module so you can serve the game from an Odoo instance (self-hosted or Odoo.sh).

## Approach
- Package the `web/` folder into an Odoo module and place it under `static/src/dinorunner`.
- Odoo will serve static assets under `/web/static/<module>/src/dinorunner/...`.
- Optionally add a simple controller to serve `index.html` from `/dinorunner` or use Nginx to point a subpath to the Odoo static resource.

## Quick script (see `scripts/prepare_odoo_static.sh`)
1. Run: `scripts/prepare_odoo_static.sh` — this creates `dist/odoo_static_module` with a minimal module skeleton and copies the `web/` files into `static/src/dinorunner/`.
2. Install `dist/odoo_static_module` into your Odoo `addons` directory and update the app list.
3. Optionally create a controller or set a route in Odoo to serve `index.html` at `/dinorunner`.

## Example minimal `__manifest__.py`

```python
{
    'name': 'Dino Runner Static Site',
    'version': '2.0.0',
    'category': 'Website',
    'author': 'Dino Runner Team',
    'website': 'https://dinorunner.com',
    'depends': ['website'],
    'data': [],
    'assets': {
        'web.assets_frontend': [
            'odoo_static_module/static/src/dinorunner/css/style.css',
            'odoo_static_module/static/src/dinorunner/js/main.js',
        ],
    },
    'installable': True,
}
```

## Notes
- Keep paths relative inside `index.html` (they are already relative) so the files work when placed under `static/src/dinorunner/`.
- If you want friendly URLs, add a tiny controller in the module that reads and returns `index.html` for a mounted route.
- For service-workers and PWAs, ensure the service worker file is registered at the root of the served path (e.g., `/dinorunner/service-worker.js`).

## Security & Caching
- Use `rel="noopener noreferrer"` on external links (already applied).
- Configure caching headers in Odoo/Nginx for `static` files for performance.

If you'd like, I can extend the script to optionally package an Odoo controller and add a sample `__manifest__.py` and `__init__.py` for a drop-in module.