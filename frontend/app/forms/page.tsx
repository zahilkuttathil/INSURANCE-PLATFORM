import { ClaimCreateForm } from '@/components/forms/ClaimCreateForm';
import { MortgageApplicationForm } from '@/components/forms/MortgageApplicationForm';
import { PolicyValidateForm } from '@/components/forms/PolicyValidateForm';
export default function FormsDemoPage() { return <section className="h-full overflow-y-auto p-4 md:p-6"><h1 className="mb-4 text-2xl font-bold">Forms</h1><div className="space-y-8"><ClaimCreateForm /><MortgageApplicationForm /><PolicyValidateForm /></div></section>; }