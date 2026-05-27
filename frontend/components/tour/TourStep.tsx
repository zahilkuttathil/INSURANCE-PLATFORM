'use client';
import { Highlighter } from '@/components/demo/Highlighter';
import { Button } from '@/components/ui/Button';
import type { TourStepDef } from '@/lib/tour/manager';
export function TourStep({ step, onNext, onSkip }: { step: TourStepDef; onNext: () => void; onSkip: () => void }) { return <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/40 p-4"><div className="max-w-md rounded-xl bg-white p-4 shadow-2xl"><Highlighter label={step.title} className="mb-4" /><h2 className="text-xl font-semibold">{step.title}</h2><p className="mt-2 text-slate-600">{step.body}</p><div className="mt-4 flex gap-2"><Button onClick={onNext}>Next</Button><Button variant="ghost" onClick={onSkip}>Skip tour</Button></div></div></div>; }
