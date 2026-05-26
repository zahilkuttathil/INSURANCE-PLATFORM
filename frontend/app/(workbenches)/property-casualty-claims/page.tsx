import { ClaimList } from '@/components/workbench/ClaimList';
import { ClaimDetail } from '@/components/workbench/ClaimDetail';
import { ChatPanel } from '@/components/workbench/ChatPanel';

export default function PropertyCasualtyClaimsPage() {
  return (
    <div
      className="
        flex flex-col
        md:flex-row
        h-full w-full
      "
    >
      <aside className="w-full md:w-80 lg:w-96 md:border-r md:border-slate-200 md:overflow-y-auto">
        <ClaimList title="P&C — Claims Queue" personaKey="property-casualty-claims" />
      </aside>
      <main className="flex-1 min-w-0 overflow-y-auto">
        <ClaimDetail personaKey="property-casualty-claims" />
      </main>
      <aside className="hidden lg:block w-96 border-l border-slate-200 overflow-y-auto">
        <ChatPanel personaKey="property-casualty-claims" />
      </aside>
    </div>
  );
}
