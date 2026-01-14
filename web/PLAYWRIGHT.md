# Playwright smoke tests

Quick start:

1. From the `web/` folder start a simple static server:

   python -m http.server 8000

2. Install dev deps and run tests:

   npm install
   npm test

Notes:
- Tests expect the site to be served from http://localhost:8000. Set BASE_URL env var to change.
- Install Playwright browsers after install: `npx playwright install`.
