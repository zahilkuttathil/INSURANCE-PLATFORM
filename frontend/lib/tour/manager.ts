export type Persona = 'life-health' | 'mortgage' | 'auto' | 'property-casualty';
export type TourStepDef = { id: string; title: string; body: string; target: string };
const base = (persona: Persona): TourStepDef[] => ['dashboard','lob','claims','assistant','notifications','support'].map((id, index) => ({ id: `${persona}-${id}`, title: `${persona} step ${index + 1}`, body: `Learn the ${id} capability for ${persona} users.`, target: `[data-tour="${id}"]` }));
export const personaTours: Record<Persona, TourStepDef[]> = { 'life-health': base('life-health'), mortgage: base('mortgage'), auto: base('auto'), 'property-casualty': base('property-casualty') };
export type TourState = { persona: Persona; index: number; completed: boolean };
export function createTour(persona: Persona): TourState { return { persona, index: 0, completed: false }; }
export function currentStep(state: TourState) { return personaTours[state.persona][state.index] ?? null; }
export function nextStep(state: TourState): TourState { const last = state.index >= personaTours[state.persona].length - 1; return last ? { ...state, completed: true } : { ...state, index: state.index + 1 }; }
export function previousStep(state: TourState): TourState { return { ...state, index: Math.max(0, state.index - 1), completed: false }; }
export function shouldStartTour(lastSeen?: string | null) { return !lastSeen; }
