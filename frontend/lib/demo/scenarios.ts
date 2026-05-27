export type DemoStep = {
  id: string;
  title: string;
  narration: string;
  highlight: string;
  metric: string;
  durationMs: number;
};

export type DemoScenario = {
  id: string;
  title: string;
  audience: string;
  outcome: string;
  steps: DemoStep[];
};

export const demoScenarios: DemoScenario[] = [
  {
    id: 'medical-claim-adjudication',
    title: 'Medical claim adjudication with rules trace',
    audience: 'Claims operations leaders',
    outcome: 'APPROVE with $1,050 allowed amount and an audit-ready decision trail.',
    steps: [
      { id: 'intake', title: 'CMS-1500 intake', narration: 'A medical professional claim lands in the Life & Health queue with extracted ICD and CPT codes.', highlight: 'Claim inbox', metric: '0.97 extraction confidence', durationMs: 4200 },
      { id: 'context', title: 'Policy context', narration: 'RAG retrieves diabetes management and annual eye-exam coverage snippets with citations.', highlight: 'Policy panel', metric: '5 policy citations', durationMs: 4200 },
      { id: 'rules', title: 'Rules trace', narration: 'Eligibility, coding, fraud and utilization rules pass before the final payment amount is calculated.', highlight: 'Rule execution trace', metric: '8 rules evaluated', durationMs: 4200 },
      { id: 'decision', title: 'Decision', narration: 'The claim is approved and every step is available for compliance review.', highlight: 'Decision card', metric: '4.3 sec processing', durationMs: 4200 },
    ],
  },
  {
    id: 'mortgage-osfi-b20',
    title: 'Mortgage application with OSFI B-20 evaluation',
    audience: 'Mortgage underwriting executives',
    outcome: 'Conditional approval with clear GDS/TDS/LTV stress-test evidence.',
    steps: [
      { id: 'docs', title: 'Borrower documents', narration: 'T4, paystub and employment letter evidence is normalized into a borrower profile.', highlight: 'Document pack', metric: '3 docs reconciled', durationMs: 3800 },
      { id: 'ratios', title: 'Debt ratios', narration: 'The engine checks GDS ≤ 39%, TDS ≤ 44% and loan-to-value thresholds.', highlight: 'OSFI ratio grid', metric: 'GDS 32% • TDS 41%', durationMs: 4200 },
      { id: 'stress', title: 'Minimum qualifying rate', narration: 'The application is tested against the 5.25% MQR floor and contract-rate uplift.', highlight: 'Stress test card', metric: 'B-20 compliant', durationMs: 4200 },
    ],
  },
  {
    id: 'voice-claim-approval',
    title: 'Voice-driven claim approval',
    audience: 'Claims supervisors',
    outcome: 'Hands-free approval with transcript, confidence and haptic confirmation.',
    steps: [
      { id: 'listen', title: 'Supervisor command', narration: 'The supervisor says: approve the selected low-risk claim and add standard notes.', highlight: 'Voice transcript', metric: 'Live transcription', durationMs: 3600 },
      { id: 'confirm', title: 'Agent confirmation', narration: 'The voice agent summarizes the action and requests confirmation before mutating data.', highlight: 'Confirmation dialog', metric: 'No PII in analytics', durationMs: 4200 },
      { id: 'approve', title: 'Approval complete', narration: 'The claim status updates optimistically, then syncs with the API.', highlight: 'Status badge', metric: 'Vibration feedback', durationMs: 4000 },
    ],
  },
  {
    id: 'aca-sandbox-stress-test',
    title: 'ACA Sandbox stress test',
    audience: 'CFOs and actuaries',
    outcome: 'Reserve adequacy and solvency risks are visible before portfolio decisions.',
    steps: [
      { id: 'ibnr', title: 'IBNR reserve estimate', narration: 'The dashboard shows incurred-but-not-reported reserves with confidence bounds.', highlight: 'Development triangle', metric: '$12.5M ± $0.8M', durationMs: 4000 },
      { id: 'severity', title: 'Severity stress', narration: 'A 20% severity scenario drops reserve adequacy to 82% and flags mitigation.', highlight: 'Scenario table', metric: '82% adequacy', durationMs: 4200 },
      { id: 'solvency', title: 'Solvency guardrail', narration: 'Economic crisis assumptions highlight a 0.89x solvency ratio before action is taken.', highlight: 'Risk envelope', metric: '0.89x warning', durationMs: 4200 },
    ],
  },
  {
    id: 'fraud-score-breakdown',
    title: 'Fraud detection with score breakdown',
    audience: 'SIU and compliance teams',
    outcome: 'Suspicious provider patterns are routed to investigation with explainable factors.',
    steps: [
      { id: 'signal', title: 'Anomaly detected', narration: 'Provider behavior is compared with peer cohorts and recent claims history.', highlight: 'Fraud signal chart', metric: '3x routine charge', durationMs: 3800 },
      { id: 'score', title: 'Score breakdown', narration: 'The risk score separates billing, frequency, geography and document-quality factors.', highlight: 'Score waterfall', metric: '0.82 fraud score', durationMs: 4200 },
      { id: 'route', title: 'Investigation route', narration: 'The platform creates an SIU task while preserving the complete audit trail.', highlight: 'Investigation CTA', metric: 'Audit trail complete', durationMs: 4000 },
    ],
  },
];

export const demoScenarioCount = demoScenarios.length;
