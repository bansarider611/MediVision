# Deployment checklist — MediVision V2

This frontend is an educational portfolio demo. It is not a clinical service. Do not enable public uploads until the separately developed FastAPI service and its data handling are reviewed.

## Build
- Node 22 LTS recommended (the original Windows environment uses 22.20.0).
- From the source folder: `npm ci`, `npm run lint`, `npm run build`, `npm run preview`.
- Static host build command: `npm run build`; output: `dist`. The preview server is for local checking only.
- Root-domain hosting is assumed. Host must return index.html for application routes, while serving existing static assets normally. Included Netlify-style `public/_redirects` and Vercel `vercel.json` are starter configurations; test a direct refresh of /app/history, /model and /privacy on the chosen host.
- Use HTTPS. Leave the API base URL empty for a public, preview-only demo. Once the backend is ready, set the confirmed HTTPS URL in the build environment and rebuild. Keep credentials/API secrets on the server; VITE_ variables are browser-visible.
- Set the production canonical URL and absolute og:image URL after choosing a real domain. Page titles and basic social metadata are included. Do not add invented social or canonical URLs.

## Before enabling the prediction API
- Confirm endpoint, method, multipart name, field mapping, confidence scale, output image encoding, class mapping and health endpoint using real FastAPI responses.
- Add the exact production frontend origin to backend CORS. CORS is not authentication/rate limiting.
- Backend needs independent format, signature/content, file size, decoded dimensions, inference timeout, concurrency and request-rate controls. Client-side checks are usability measures.
- Do not accept identifiable patient data. Clarify actual backend retention, logs, access, deletion and hosting practices on the privacy page; frontend session history is browser memory only. Minimize storage and metadata and use properly licensed de-identified samples.
- Verify the model checkpoint and held-out evaluation, inspect leakage, and publish only verified metrics. No medical diagnosis claims. The hero is AI-generated, not a real radiograph; the illustrative comparison is not a model result. Replace it with a genuine licensed example and corresponding real Grad-CAM after verification.
- Test network failures, malformed responses, request cancellation, size limits, health check and genuine result/Grad-CAM navigation.

## Release verification
- Test 360/390/768/1024/1366/1440 CSS px and at 200% zoom, touch and keyboard navigation, visible focus, reduced motion, and a screen reader.
- Run Lighthouse on the deployed URL (target 90+ performance, WCAG 2.2 AA; targets are not certifications or tested guarantees).
- Review dependencies (including ESLint support status), npm audit, host headers and privacy practices before production. Configure sensible CSP/security headers for the final backend/image origins.
- Configure monitor/alert, service limits, rollback and privacy/credits contact information as appropriate.
