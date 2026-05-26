// Shared TypeScript types mirroring the backend Pydantic models.
// Keep field names/casing aligned with API responses (snake_case from Python).

export type PersonaKey =
  | 'life-health-underwriting'
  | 'life-health-claims'
  | 'automotive-claims'
  | 'property-casualty-claims'
  | 'mortgage-underwriting';

export type ClaimStatus =
  | 'new'
  | 'triaged'
  | 'in_review'
  | 'pending_info'
  | 'approved'
  | 'denied'
  | 'closed';

export type RiskTier = 'low' | 'medium' | 'high';

export interface Claim {
  id: string;
  reference: string;
  persona: PersonaKey;
  claimant_name: string;
  status: ClaimStatus;
  risk_tier: RiskTier;
  amount?: number;
  currency?: string;
  opened_at: string;
  updated_at: string;
  summary?: string;
}

export interface ChatMessage {
  id: string;
  claim_id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  created_at: string;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
}

export interface User {
  id: string;
  email: string;
  display_name: string;
  roles: string[];
}
