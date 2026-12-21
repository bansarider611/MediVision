import { AuthShell } from '@/features/auth/AuthShell'
import { ButtonLink } from '@/components/ui/Button'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'

export default function LoginPage() {
  useDocumentTitle('Explore demo')
  return <AuthShell title="Explore MediVision" intro="Try the educational workspace without an account." footer="No email or password is needed.">
    <ButtonLink to="/app/dashboard" size="lg" arrow className="w-full">Open demo workspace</ButtonLink>
    <ButtonLink to="/" variant="secondary" className="mt-3 w-full">Return to website</ButtonLink>
  </AuthShell>
}
