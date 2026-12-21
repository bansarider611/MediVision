# MediVision — Frontend V4

A premium educational chest X-ray classification and explainability interface, artwork and motion refinement of V3. Vanilla & Rose Taupe design system with AI-generated, X-ray-inspired branding artwork.

**Educational and research use only. Not a medical device. Not for clinical diagnosis.**

## Run locally (Windows)
Extract to a separate folder, then open it in VS Code. In PowerShell:
```powershell
npm ci
npm run dev
```
Open the URL Vite prints. Node.js 22 LTS recommended.

```powershell
npm run lint
npm run build
npm run preview
```

The shipped lockfile pins the resolved dependencies. No node_modules, backend code, real patient data, credentials, or fake prediction data is included.

## Pages
- Landing, About, Model & limitations, Privacy & credits, branded 404.
- Public demo gateway (/login; /register redirects to demo gateway).
- Workspace dashboard, upload, session history, result and Grad-CAM viewer.
- Without a configured backend, upload preview is usable and analysis is disabled. The static illustrative comparison is never a real model result.
- All completed analyses remain in browser memory only and clear on reload.

## API integration
Leave the API URL empty for exploration. Follow [BACKEND_INTEGRATION.md](docs/BACKEND_INTEGRATION.md) and confirm the actual FastAPI contract before connecting. The confidence display remains unavailable until the scale is confirmed. No real model predictions/metrics are bundled.

## Deployment
Read [DEPLOYMENT.md](docs/DEPLOYMENT.md) before hosting. The app supports root-domain static routing. Public inference and backend privacy/security still need review; local frontend tests are not clinical validation.

## Design and maintenance
V4 uses the approved warm, sculptural anatomy illustration in a CSS perspective exhibit (not a medical 3D reconstruction). A finite cinematic float, pointer tilt, flat/tilt view controls, a replayable golden scan and scroll-driven decorative glass movements bring the hero to life. The artwork itself is a raster illustration: its anatomical layers are not individually rotatable. The scroll movement is frame-throttled and disabled under reduced motion. No 3D dependency was added. Opening and section transitions respect the OS reduced-motion preference. If movement is absent, check your device motion settings; the site offers a static view intentionally.

Design tokens: src/styles/index.css. Original architecture is retained. Motion is scoped and respects reduced-motion preference. Hero asset is in public/images.
See [CHANGELOG.md](CHANGELOG.md), [ATTRIBUTION.md](ATTRIBUTION.md), and [TEST_REPORT.md](docs/TEST_REPORT.md).
