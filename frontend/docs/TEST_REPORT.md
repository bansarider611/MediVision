# V4 artwork & motion verification — 0.4.0

- Final TypeScript/Vite production build and ESLint passed; no chunk-size warning and no new dependencies.
- Desktop (1366×768) and mobile (390px) hero visually inspected in headless Chromium. Pointer tilt, flat/tilt view controls and scan replay passed; the desktop CTA remains visible without scrolling (bottom around 619px).
- Landing responsive width checks at 360, 390, 768, 1024, 1366 and 1440 CSS pixels passed without horizontal document overflow.
- Workflow tabs, keyboard comparison, reset, workspace and new-analysis navigation passed, with no browser page errors. Reduced motion disables opening, scanning and perspective rotation.
- Final scroll effect checked separately: computed decorative glass transform changed on scroll, and reduced-motion fallback was checked. The previous CSS timeline approach did not animate the nested layer in Chromium and was replaced by a scoped, passive, frame-throttled scroll listener.
- Hero artwork is a synthetic 3D-style image (77 KB desktop, 29 KB mobile). The perspective, light and decorative glass movement are CSS effects; anatomy is not a rotatable or clinically verified 3D model. Older separate artwork remains in the illustrative comparison.
- The earlier V3 package is unchanged. No backend, real patient data or predictions are bundled. Production deployment, actual FastAPI integration, Lighthouse, full accessibility review and authentic model output verification remain pending.

---

# V3 motion verification — 0.3.0

- Final V3 TypeScript / Vite production build and ESLint passed. No chunk-size warning.
- Headless Chromium: branded opening present on fresh session, pointer-driven matrix3d transform changes, front/angled view toggles, scan replay animation, workflow and keyboard comparison navigation, workspace and upload navigation passed.
- Responsive landing width checks: 360, 390, 768, 1024, 1366 and 1440 CSS pixels, no document horizontal overflow. Hero CTA within 768px at desktop. Desktop and mobile hero screenshots visually inspected.
- Reduced motion simulation disabled the decorative opening, scan animation, tilt and replay control; content remained available.
- No page errors in V3 interaction run.
- Largest JS chunk remains 263.16 KB. Landing chunk 33.17 KB (9.55 KB gzip). No new runtime dependencies.
- The layered effect is CSS perspective and separate graphic planes, not real 3D anatomy or a clinical reconstruction.
- Live backend, authentic model output, production hosting, Lighthouse, full WCAG and cross-device verification remain outstanding. V2 mock API and security audit results below are historical; API code and dependencies were not changed in V3.

---

# V2 verification report

## Passed in the development workspace

- Installed npm dependencies and generated a package-lock.json.
- `npm run lint` passed; `npm run build` passed (TypeScript and Vite 6.4.6). No chunk-size warning on the build. Existing ESLint 9 version emitted a deprecation/support warning at install; review dev tooling before future upgrades.
- Production dependency audit (`npm audit --omit=dev`) reported 0 known vulnerabilities at test time. This is not a security certification and does not cover the backend or dev dependencies.
- Headless Chromium opened the built output with a local SPA fallback. No JS page errors or console errors in the offline smoke run.
- Loaded landing, About, Model, Privacy, login gateway, registration redirect, dashboard, upload, history, missing-result, missing-Grad-CAM and 404 routes.
- Tested 360, 390, 768, 1024, 1366 and 1440 CSS-pixel widths: landing, dashboard, upload, history and model had no document-level horizontal overflow. At desktop 1366×768 the hero's primary CTA ended around y=605, visible without scrolling. Visual inspection included desktop landing, full landing, mobile landing and desktop/mobile dashboard. Other widths were programmatically checked, not exhaustively visually reviewed.
- Workflow tabs selected; comparison slider keyboard arrows, reset and loupe toggle worked. Mobile drawer opened and escaped. Hero animation was disabled by reduced-motion emulation.
- Invalid file format rejected; valid PNG file preview rendered; analysis disabled without backend; remove cleared preview.
- Separate transient test build with intercepted HTTP fixture responses: service health, multipart submission, result score rendering, Grad-CAM detailed viewer overlay opacity, zoom, reset, history navigation and clearing on reload passed. Fixtures were test-only, not packaged and not real predictions. Zero JS page errors in that fixture run.
- Major JS chunks: React core 263.16 KB / 83.49 KB gzip; interface motion 128.98 KB / 42.40 KB gzip; scroll motion 116.47 KB / 46.19 KB gzip; entry about 55 KB / 17.4 KB gzip. Original recorded single largest chunk was 609.80 KB / 201.76 KB gzip. Chunk splitting does not imply an equivalent total-byte reduction.
- Hero WebP: ~76 KB desktop and ~22 KB mobile; original AI-generated image not bundled. Both use the synthetic visual, never a medical result.
- Representative contrast pairs calculated: dark plum on warm ivory ~11.57:1, muted dark rose on vanilla ~6.51:1, light text on rose taupe ~4.77:1, vanilla on rose taupe ~3.98:1 (large display text only). Contrast checks are not a WCAG compliance audit.

## Still required

- Real FastAPI contract, checkpoint, sample radiograph attribution and genuine Grad-CAM validation.
- Actual production hosting, CORS, backend data handling, rate limits, upload security and public error-path testing.
- Lighthouse on the deployed URL, full accessibility audit (screen reader, touch, zoom, visual contrast across all states), additional browser/device testing and performance testing on slower networks.
- Verify the selected hosting provider's SPA routing rewrite and configure production canonical/social image URLs.
- Recheck the lockfile in the user's Windows Node 22 environment before integration.

The interface is a portfolio demo, not a clinical device. No actual prediction, confidence or model metrics are supplied in the source. Missing confidence is not guessed. No real patient images or credentials are included.
