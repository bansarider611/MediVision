import { ButtonLink } from '@/components/ui/Button'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'

export default function PrivacyPage() {

  useDocumentTitle('Privacy & credits')

  return (
    <article className="shell max-w-4xl py-14 lg:py-20">

      <h1 className="font-display text-h2 font-semibold text-abyss">
        Privacy &{' '}
        <span className="font-serif font-normal italic text-teal-ink">
          credits.
        </span>
      </h1>

      <p className="mt-5 max-w-2xl text-lead text-ink-soft">
        MediVision is a research and educational portfolio
        demonstration. Do not upload personal, confidential
        or identifiable patient information.
      </p>

      <div className="mt-10 space-y-8">

        {/* Image processing */}

        <section className="border-t border-abyss/15 pt-6">

          <h2 className="font-display text-2xl font-semibold text-abyss">
            Image processing
          </h2>

          <p className="mt-3 leading-relaxed text-ink-soft">
            Selected images are previewed in your browser.
            When you request analysis, the image is sent
            to the configured MediVision analysis server
            for model inference and Grad-CAM generation.
          </p>

        </section>


        {/* Data storage */}

        <section className="border-t border-abyss/15 pt-6">

          <h2 className="font-display text-2xl font-semibold text-abyss">
            Analysis history and storage
          </h2>

          <p className="mt-3 leading-relaxed text-ink-soft">
            When persistent history is enabled, prediction
            results, confidence scores, analysis timestamps,
            image dimensions and related analysis metadata
            are recorded in the server database.
          </p>

          <p className="mt-3 leading-relaxed text-ink-soft">
            When image storage is also enabled, the original
            uploaded image, filename, thumbnail and available
            Grad-CAM visualizations are retained on the
            analysis server. This allows previously saved
            results to be reopened after refreshing
            or closing the browser.
          </p>

        </section>


        {/* Duplicate detection */}

        <section className="border-t border-abyss/15 pt-6">

          <h2 className="font-display text-2xl font-semibold text-abyss">
            Duplicate detection
          </h2>

          <p className="mt-3 leading-relaxed text-ink-soft">
            MediVision uses a SHA-256 image hash together
            with model version information to identify
            identical previously analyzed files. When a
            matching saved analysis is available, the
            existing result can be reused instead of
            generating another database record.
          </p>

        </section>


        {/* Data deletion */}

        <section className="border-t border-abyss/15 pt-6">

          <h2 className="font-display text-2xl font-semibold text-abyss">
            Deleting saved analyses
          </h2>

          <p className="mt-3 leading-relaxed text-ink-soft">
            Saved analyses can be deleted through the
            History workspace. A successful deletion removes
            the associated database record and stored
            analysis images. Separate backups and hosting
            logs, if present, are not managed by this action.
          </p>

        </section>


        {/* Accounts and access */}

        <section className="border-t border-abyss/15 pt-6">

          <h2 className="font-display text-2xl font-semibold text-abyss">
            Accounts and access
          </h2>

          <p className="mt-3 leading-relaxed text-ink-soft">
            The current research demonstration does not
            implement real user authentication or private
            per-user analysis storage. Saved analyses may
            be accessible to other users who can access
            the same backend.
          </p>

          <p className="mt-3 leading-relaxed text-ink-soft">
            Persistent history and image storage are intended
            for controlled local development using public,
            de-identified educational datasets. These
            features should not be exposed publicly without
            appropriate authentication, authorization and
            data protection controls.
          </p>

        </section>


        {/* Hosting */}

        <section className="border-t border-abyss/15 pt-6">

          <h2 className="font-display text-2xl font-semibold text-abyss">
            Hosting and retention
          </h2>

          <p className="mt-3 leading-relaxed text-ink-soft">
            Data retention depends on the configuration
            of the analysis server. Hosting providers may
            maintain ordinary request logs. Actual hosting,
            logging and retention practices must be verified
            before a public deployment.
          </p>

        </section>


        {/* Medical disclaimer */}

        <section className="border-t border-abyss/15 pt-6">

          <h2 className="font-display text-2xl font-semibold text-abyss">
            Educational use only
          </h2>

          <p className="mt-3 leading-relaxed text-ink-soft">
            MediVision is not a clinically validated
            diagnostic system. Predictions, confidence
            scores and Grad-CAM visualizations are intended
            for educational and research purposes and
            must not be used to make medical decisions.
          </p>

        </section>


        {/* Visual credits */}

        <section className="border-t border-abyss/15 pt-6">

          <h2 className="font-display text-2xl font-semibold text-abyss">
            Visual credits
          </h2>

          <p className="mt-3 leading-relaxed text-ink-soft">
            The sculptural chest anatomy hero artwork was
            generated for MediVision using AI. The
            illustrative comparison uses a separate
            synthetic X-ray-inspired image with a
            decorative colour overlay.
          </p>

          <p className="mt-3 leading-relaxed text-ink-soft">
            Neither illustration is a clinical radiograph
            or a genuine Grad-CAM output. Icons use Lucide;
            typography uses Manrope, Inter and Instrument
            Serif.
          </p>

        </section>

      </div>

      <ButtonLink
        to="/"
        variant="secondary"
        className="mt-10"
      >
        Return to MediVision
      </ButtonLink>

    </article>
  )
}