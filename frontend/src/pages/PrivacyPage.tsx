import { ButtonLink } from '@/components/ui/Button'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'

export default function PrivacyPage() {
  useDocumentTitle('Privacy & credits')
  return <article className="shell max-w-4xl py-14 lg:py-20">
    <h1 className="font-display text-h2 font-semibold text-abyss">Privacy & <span className="font-serif font-normal italic text-teal-ink">credits.</span></h1>
    <p className="mt-5 max-w-2xl text-lead text-ink-soft">MediVision is a research and educational portfolio demo. Please do not upload personal or identifiable patient information.</p>
    <div className="mt-10 space-y-8">
      <section className="border-t border-abyss/15 pt-6"><h2 className="font-display text-2xl font-semibold text-abyss">Your images and session</h2><p className="mt-3 leading-relaxed text-ink-soft">Selected images are previewed in your browser. When you request analysis, the file is sent to a separately configured analysis service. The frontend holds session history in memory, not persistent browser storage; reloading clears it. Backend retention and hosting logs must be documented by the operator before public uploads are enabled. Do not include names, identifiers or private clinical records.</p></section>
      <section className="border-t border-abyss/15 pt-6"><h2 className="font-display text-2xl font-semibold text-abyss">Accounts and tracking</h2><p className="mt-3 leading-relaxed text-ink-soft">This demo does not require an account and does not contain third-party analytics scripts. Hosting services may process ordinary request logs; the operator must confirm the deployed service’s practices.</p></section>
      <section className="border-t border-abyss/15 pt-6"><h2 className="font-display text-2xl font-semibold text-abyss">Visual credits</h2><p className="mt-3 leading-relaxed text-ink-soft">The sculptural chest anatomy hero artwork was generated for MediVision using AI. The illustrative comparison uses a separate synthetic X-ray-inspired image with a decorative colour overlay. Neither is a clinical radiograph or a genuine Grad-CAM output. Icons use Lucide; type uses Manrope, Inter and Instrument Serif.</p></section>
    </div>
    <ButtonLink to="/" variant="secondary" className="mt-10">Return to MediVision</ButtonLink>
  </article>
}
