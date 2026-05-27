'use client';

import { useCallback, useEffect, useMemo, useState } from 'react';
import { Highlighter } from '@/components/demo/Highlighter';
import { Narrator } from '@/components/demo/Narrator';
import { TheaterControls } from '@/components/demo/TheaterControls';
import { Badge } from '@/components/ui/Badge';
import { Card, CardBody, CardHeader, CardTitle } from '@/components/ui/Card';
import { demoScenarios } from '@/lib/demo/scenarios';
import { trackAction, trackPageView } from '@/lib/analytics/client';

export default function DemoPage() {
  const [scenarioIndex, setScenarioIndex] = useState(0);
  const [stepIndex, setStepIndex] = useState(0);
  const [playing, setPlaying] = useState(false);
  const scenario = demoScenarios[scenarioIndex];
  const step = scenario.steps[stepIndex];
  const flatScenes = useMemo(() => demoScenarios.flatMap((s, sIndex) => s.steps.map((_, pIndex) => ({ sIndex, pIndex }))), []);
  const currentFlatIndex = flatScenes.findIndex((scene) => scene.sIndex === scenarioIndex && scene.pIndex === stepIndex);

  const goToFlat = useCallback((index: number) => {
    const next = flatScenes[(index + flatScenes.length) % flatScenes.length];
    setScenarioIndex(next.sIndex);
    setStepIndex(next.pIndex);
  }, [flatScenes]);

  useEffect(() => { trackPageView('/demo'); }, []);
  useEffect(() => {
    if (!playing) return;
    const timer = window.setTimeout(() => goToFlat(currentFlatIndex + 1), step.durationMs);
    return () => window.clearTimeout(timer);
  }, [currentFlatIndex, goToFlat, playing, step.durationMs]);

  return (
    <div className="h-full overflow-y-auto bg-gradient-to-br from-slate-950 via-slate-900 to-brand-950 text-white">
      <div className="mx-auto flex min-h-full max-w-7xl flex-col gap-6 px-4 py-6 sm:px-6 lg:px-8">
        <section className="rounded-3xl border border-white/10 bg-white/10 p-6 shadow-2xl backdrop-blur">
          <Badge tone="info">Phase 4 Quality & Demo</Badge>
          <h1 className="mt-4 max-w-4xl text-3xl font-bold tracking-tight sm:text-5xl">Executive demo theater for the Insurance FSI Platform</h1>
          <p className="mt-4 max-w-3xl text-base text-slate-200 sm:text-lg">A guided, pauseable story that moves from business value to explainable AI decisions, compliance evidence, and actuarial risk insight.</p>
        </section>

        <div className="grid gap-6 lg:grid-cols-[1fr_24rem]">
          <main className="space-y-6">
            <Narrator title={step.title} text={step.narration} />
            <section className="relative overflow-hidden rounded-3xl border border-white/10 bg-white p-4 text-slate-950 shadow-2xl dark:bg-slate-900 dark:text-white">
              <div className="grid gap-4 md:grid-cols-3">
                <Card className="md:col-span-2">
                  <CardHeader><CardTitle>{scenario.title}</CardTitle></CardHeader>
                  <CardBody>
                    <div className="rounded-2xl border border-slate-200 bg-slate-50 p-5 dark:border-slate-700 dark:bg-slate-800">
                      <Highlighter label={step.highlight} />
                      <div className="mt-6 grid gap-3 sm:grid-cols-3">
                        {scenario.steps.map((item, index) => (
                          <div key={item.id} className={`rounded-xl border p-3 ${index === stepIndex ? 'border-brand-500 bg-brand-50 dark:bg-brand-950' : 'border-slate-200 dark:border-slate-700'}`}>
                            <p className="text-sm font-semibold">{item.title}</p>
                            <p className="mt-1 text-xs text-slate-600 dark:text-slate-300">{item.metric}</p>
                          </div>
                        ))}
                      </div>
                    </div>
                  </CardBody>
                </Card>
                <Card>
                  <CardHeader><CardTitle>Director notes</CardTitle></CardHeader>
                  <CardBody>
                    <dl className="space-y-3 text-sm">
                      <div><dt className="font-semibold">Audience</dt><dd>{scenario.audience}</dd></div>
                      <div><dt className="font-semibold">Outcome</dt><dd>{scenario.outcome}</dd></div>
                      <div><dt className="font-semibold">Current metric</dt><dd>{step.metric}</dd></div>
                    </dl>
                  </CardBody>
                </Card>
              </div>
            </section>
          </main>
          <aside className="space-y-4">
            <TheaterControls playing={playing} currentIndex={currentFlatIndex} total={flatScenes.length} onPlayPause={() => { setPlaying((v) => !v); trackAction('demo_play_pause'); }} onNext={() => goToFlat(currentFlatIndex + 1)} onRestart={() => { setScenarioIndex(0); setStepIndex(0); setPlaying(false); }} onSelect={goToFlat} />
            <section className="rounded-2xl border border-white/10 bg-white/10 p-4">
              <h2 className="font-semibold">Scripted scenarios</h2>
              <ol className="mt-3 space-y-2 text-sm text-slate-200">
                {demoScenarios.map((item, index) => <li key={item.id} className={index === scenarioIndex ? 'font-bold text-white' : ''}>{index + 1}. {item.title}</li>)}
              </ol>
            </section>
          </aside>
        </div>
      </div>
    </div>
  );
}
