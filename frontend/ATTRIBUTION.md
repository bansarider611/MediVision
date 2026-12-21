# Asset attribution and licences

## Imagery

**No third-party radiographs or medical images are used anywhere in this project.**
No authentic, appropriately licensed, de-identified radiograph with a verifiable source was available, so none was included.

- The V4 hero (`public/images/medivision-anatomy.webp`, responsive small variant) was created with AI image generation specifically for MediVision and approved by the project owner. It is a synthetic sculptural chest anatomy illustration, not an anatomically verified 3D reconstruction, clinical radiograph or model output. The dashboard and demo gateway also use this visual.
- The landing-page comparison retains the separate earlier synthetic X-ray-inspired artwork (`public/images/medivision-hero.webp`) and a decorative CSS colour overlay. Both sides and the demonstration are explicitly labelled; no genuine Grad-CAM is claimed.
- The workspace preview is a code-built mock of the interface in its empty state ("No prediction available.").
- The logo, favicon and all icons-by-hand (`src/components/brand/Logo.tsx`, `public/favicon.svg`) are original.

If you later add a real radiograph, record its source, licence, de-identification statement and required credit in this file before publishing, and add visible attribution in the footer.

## Typefaces (self-hosted via Fontsource)

| Family | Package | Licence |
|--------|---------|---------|
| Manrope (variable) | `@fontsource-variable/manrope` | SIL Open Font License 1.1 |
| Inter (variable) | `@fontsource-variable/inter` | SIL Open Font License 1.1 |
| Instrument Serif | `@fontsource/instrument-serif` | SIL Open Font License 1.1 |

## Libraries

| Library | Licence |
|---------|---------|
| React, React DOM | MIT |
| React Router | MIT |
| Vite, `@vitejs/plugin-react` | MIT |
| Tailwind CSS, `@tailwindcss/vite` | MIT |
| Lucide React (icons) | ISC |
| Motion | MIT |
| GSAP, `@gsap/react` | GSAP Standard "No Charge" licence — see https://gsap.com/standard-license |
| clsx, tailwind-merge | MIT |

Licences above reflect each project's published terms at the time of writing; verify them against the installed package versions before commercial use.
