#!/usr/bin/env bash
# Prepare an Odoo module packaging the `web/` static site.
set -euo pipefail
MODULE_NAME="odoo_static_module"
DIST_DIR="dist/${MODULE_NAME}"
STATIC_DIR="$DIST_DIR/static/src/dinorunner"

rm -rf "$DIST_DIR"
mkdir -p "$STATIC_DIR"

# Copy site files
cp -r web/* "$STATIC_DIR/"

# Minimal module files
cat > "$DIST_DIR/__manifest__.py" <<'PY'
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
PY

mkdir -p "$DIST_DIR/controllers"
cat > "$DIST_DIR/__init__.py" <<'PY'
# Minimal module init
PY
cat > "$DIST_DIR/controllers/__init__.py" <<'PY'
# controllers package
PY

echo "Created Odoo module at $DIST_DIR. Copy to your Odoo addons directory and install via Apps."
