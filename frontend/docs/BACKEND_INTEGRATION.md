# Backend integration guide

The frontend talks to the existing FastAPI service through **one file**: `src/services/api.ts`.
All contract-dependent values live in `src/lib/config.ts` and `.env`. Nothing in the UI hard-codes the backend contract, and no backend or ML code is included in this repository.

## Status: contract NOT yet confirmed

The values below are **placeholders**. Confirm each one against the FastAPI service before relying on results.

| # | Item | Placeholder used | Where to change |
|---|------|------------------|-----------------|
| 1 | Base URL | `VITE_API_BASE_URL` (empty = no backend) | `.env` |
| 2 | Prediction path | `/predict` | `VITE_API_PREDICT_PATH` |
| 3 | HTTP method | `POST` | `predict()` in `src/services/api.ts` |
| 4 | Multipart field name | `file` | `VITE_API_FILE_FIELD` |
| 5 | Health-check path | none (checks disabled) | `VITE_API_HEALTH_PATH` |
| 6 | Response key: class label | first of `prediction`, `predicted_class`, `label`, `class` | `responseKeys.label` in `src/lib/config.ts` |
| 7 | Response key: confidence | first of `confidence`, `probability`, `score` | `responseKeys.confidence` |
| 8 | Response key: Grad-CAM image | first of `gradcam`, `grad_cam`, `heatmap`, `gradcam_image` | `responseKeys.gradcam` |
| 9 | Confidence scale | unset = hidden; confirm fraction (0–1) or percent (0–100) | `VITE_API_CONFIDENCE_SCALE` |
| 10 | Grad-CAM encoding | PNG/JPEG/WebP data URL, same-backend-origin HTTPS URL (local HTTP allowed), server-relative path, or bare base64 PNG | `toImageUrl()` |
| 11 | Heatmap semantics | assumed to be an image the same aspect ratio as the original | `GradcamPage.tsx` |
| 12 | Error body | FastAPI `{"detail": "..."}` | `readErrorDetail()` |
| 13 | CORS | backend must allow the frontend origin | FastAPI `CORSMiddleware` |
| 14 | History endpoint | none — history is session memory only | `AnalysisProvider.tsx` |

## Behaviour guarantees

- **No fabricated results.** A response without a recognized Normal/Pneumonia label is rejected with an `invalid-response` error. Missing confidence shows "Not provided"; a missing heatmap shows "No Grad-CAM image was returned".
- **Backend unavailable.** Leave `VITE_API_BASE_URL` empty (or point it at a stopped server). Every page still renders; the Analyse button is disabled (or reports a network error) with a clear message.
- **Cancellation & timeout.** Uploads use `AbortController`; the Cancel button aborts the request, and `VITE_API_TIMEOUT_MS` (default 60 000) bounds it.
- **Privacy.** Uploaded images and results are held in React state only. No image, result or credentials are written to `localStorage`, `sessionStorage` or cookies. A non-sensitive sessionStorage flag records whether the decorative opening has played.

## Expected request

```
POST {VITE_API_BASE_URL}{VITE_API_PREDICT_PATH}
Content-Type: multipart/form-data
<VITE_API_FILE_FIELD>: <image file: PNG | JPG | JPEG, ≤ 5 MB>
```

## Example response the adapter accepts (illustrative shape only)

```json
{ "prediction": "<class label>", "confidence": 0.0, "gradcam": "<data URL | URL | base64 PNG>" }
```

Replace this with the confirmed schema, then simplify `parsePrediction()` to match it exactly.

## Connecting, step by step

1. Run the FastAPI server and note its URL.
2. `cp .env.example .env` and set `VITE_API_BASE_URL`.
3. Confirm items 2–11 above and update `.env` / `config.ts`.
4. Add the frontend origin (e.g. `http://localhost:5173`) to FastAPI's CORS allow-list.
5. Upload an image on `/app/analyze` and verify the result, confidence and heatmap render correctly.
6. If a health endpoint exists, set `VITE_API_HEALTH_PATH` to enable the live status chip.
