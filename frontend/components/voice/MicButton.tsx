'use client';
import { useRef, useState } from 'react';
import { createVoiceWsClient, type VoiceState, type VoiceTranscript } from '@/lib/voice/wsClient';
import { cn } from '@/lib/cn';

export function MicButton({ mode = 'toggle', onTranscript }: { mode?: 'toggle' | 'push'; onTranscript?: (transcript: VoiceTranscript) => void }) {
  const [state, setState] = useState<VoiceState>('idle');
  const client = useRef<ReturnType<typeof createVoiceWsClient>>();
  const getClient = () => client.current ?? (client.current = createVoiceWsClient({}, { onState: setState, onTranscript }));
  const start = async () => { try { await getClient().startRecording(); } catch { setState('error'); } };
  const stop = () => getClient().stopRecording();
  const toggle = () => state === 'recording' ? stop() : void start();
  return <button type="button" aria-label={state === 'recording' ? 'Stop recording' : 'Start voice input'} aria-pressed={state === 'recording'} onClick={mode === 'toggle' ? toggle : undefined} onPointerDown={mode === 'push' ? () => void start() : undefined} onPointerUp={mode === 'push' ? stop : undefined} className={cn('grid h-[72px] w-[72px] place-items-center rounded-full text-3xl text-white shadow-lg transition focus:outline-none focus:ring-4 focus:ring-brand-300', state === 'recording' ? 'bg-red-600 animate-pulse' : state === 'processing' ? 'bg-amber-500' : state === 'error' ? 'bg-slate-500' : 'bg-brand-600 hover:bg-brand-700')}><span aria-hidden="true">{state === 'processing' ? '…' : '🎙️'}</span></button>;
}
