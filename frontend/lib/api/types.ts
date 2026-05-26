export type ClaimDomain =
  | 'life_health_underwriting'
  | 'medical_professional'
  | 'automotive'
  | 'property_casualty'
  | 'mortgage_underwriting';

export type ClaimStatus = 'new' | 'triaged' | 'in_review' | 'pending_info' | 'approved' | 'denied' | 'closed';
export type Decision = 'approve' | 'deny' | 'pend';
export type RiskTier = 'low' | 'medium' | 'high';

export interface Customer { id: string; name: string; email: string; date_of_birth?: string; phone?: string; }
export interface Policy { id: string; policy_number: string; customer_id: string; line_of_business: ClaimDomain; status: 'active' | 'lapsed' | 'cancelled'; effective_date: string; expiration_date: string; coverage_limit: number; deductible: number; }
export interface ClaimLineItem { id: string; code: string; description: string; billed_amount: number; allowed_amount: number; status: ClaimStatus; }
export interface ClaimDocument { id: string; name: string; type: string; url: string; uploaded_at: string; }
export interface RuleExecution { id: string; rule_name: string; passed: boolean; severity: 'info' | 'warning' | 'critical'; message: string; executed_at: string; }
export interface Payment { id: string; claim_id: string; amount: number; currency: string; status: 'pending' | 'approved' | 'paid' | 'failed'; issued_at?: string; }
export interface Claim { id: string; claim_number: string; domain: ClaimDomain; status: ClaimStatus; claimant: Customer; policy: Policy; amount: number; currency: string; confidence: number; risk_tier: RiskTier; submitted_at: string; updated_at: string; summary: string; line_items: ClaimLineItem[]; documents: ClaimDocument[]; rule_executions: RuleExecution[]; payment_history: Payment[]; }
export interface PaginatedResponse<T> { items: T[]; total: number; page: number; page_size: number; }
export interface ListClaimsParams { domain?: ClaimDomain; status?: ClaimStatus; page?: number; page_size?: number; }
export interface ClaimCreateInput { domain: ClaimDomain; policy_id: string; claimant_name: string; claimant_email: string; amount: number; summary: string; service_date: string; }
export interface AdjudicationRequest { decision?: Decision; notes?: string; }
export interface AdjudicationResult { claim: Claim; decision: Decision; message: string; }
export interface PolicyValidationResult { valid: boolean; policy_id: string; messages: string[]; rule_executions: RuleExecution[]; }
export interface LoginRequest { email: string; password: string; }
export interface LoginResponse { access_token: string; token_type: 'bearer'; user: User; }
export interface User { id: string; email: string; display_name: string; roles: string[]; }
export interface DashboardKpis { open_claims: number; pending_payments: number; approval_rate_7d: number; avg_adjudication_hours: number; trend: Array<{ day: string; claims: number; approvals: number }>; }
export interface MortgageApplicationInput { applicant_name: string; annual_income: number; monthly_debt: number; property_value: number; mortgage_amount: number; monthly_payment: number; heating_cost: number; property_tax: number; condo_fees?: number; }
export interface ReferenceData { domains: ClaimDomain[]; statuses: ClaimStatus[]; }
export interface ChatRequest { claim_id?: string; message: string; persona?: string; }
export interface ChatResponse { id: string; content: string; created_at: string; }
