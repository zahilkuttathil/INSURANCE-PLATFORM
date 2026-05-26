import { Card, CardBody, CardHeader, CardTitle } from '@/components/ui/Card';
import { Badge } from '@/components/ui/Badge';
import type { PersonaKey } from '@/lib/types';

export interface ClaimDetailProps {
  personaKey: PersonaKey;
}

export function ClaimDetail({ personaKey }: ClaimDetailProps) {
  return (
    <div className="mx-auto w-full max-w-4xl px-3 sm:px-4 md:px-6 py-3 sm:py-4 md:py-6 space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
        <div>
          <h1 className="text-xl sm:text-2xl md:text-3xl font-bold text-slate-900">
            Claim CLM-1001
          </h1>
          <p className="text-xs sm:text-sm text-slate-500">Persona: {personaKey}</p>
        </div>
        <Badge tone="info">In review</Badge>
      </div>

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 sm:gap-4">
        <Card>
          <CardHeader>
            <CardTitle>Claimant</CardTitle>
          </CardHeader>
          <CardBody>Alex Johnson — DOB 1985-04-12</CardBody>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>Risk score</CardTitle>
          </CardHeader>
          <CardBody>Medium (0.62)</CardBody>
        </Card>
        <Card className="sm:col-span-2">
          <CardHeader>
            <CardTitle>Summary</CardTitle>
          </CardHeader>
          <CardBody>
            Stub claim detail page — wired up in Phase 2 against backend Pydantic models.
          </CardBody>
        </Card>
      </div>
    </div>
  );
}
