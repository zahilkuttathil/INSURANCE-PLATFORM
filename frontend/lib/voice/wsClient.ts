export type VoiceState = 'idle' | 'connecting' | 'open' | 'recording' | 'processing' | 'closed' | 'error';
export interface VoiceTranscript { text: string; final: boolean; confidence?: number; }
export interface VoiceClientOptions { url?: string; reconnect?: boolean; maxDelayMs?: number; jitterMs?: number; }
export interface VoiceClientEvents { onState?: (state: VoiceState) => void; onTranscript?: (transcript: VoiceTranscript) => void; onError?: (error: Error) => void; }

const DEFAULT_PATH = '/ws/voice';

function resolveVoiceUrl(path = DEFAULT_PATH): string {
  if (path.startsWith('ws')) return path;
  if (typeof window === 'undefined') return path;
  const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  return `${proto}//${window.location.host}${path}`;
}

function backoffDelay(attempt: number, maxDelayMs: number, jitterMs: number): number {
  const base = Math.min(maxDelayMs, 500 * 2 ** attempt);
  return base + Math.floor(Math.random() * jitterMs);
}

export class VoiceWsClient {
  private socket: WebSocket | null = null;
  private recorder: MediaRecorder | null = null;
  private stream: MediaStream | null = null;
  private reconnectTimer: ReturnType<typeof setTimeout> | null = null;
  private attempt = 0;
  private intentionalClose = false;
  private readonly url: string;
  private readonly reconnect: boolean;
  private readonly maxDelayMs: number;
  private readonly jitterMs: number;

  constructor(options: VoiceClientOptions = {}, private readonly events: VoiceClientEvents = {}) {
    this.url = resolveVoiceUrl(options.url);
    this.reconnect = options.reconnect ?? true;
    this.maxDelayMs = options.maxDelayMs ?? 10_000;
    this.jitterMs = options.jitterMs ?? 400;
  }

  connect(): void {
    if (typeof WebSocket === 'undefined') return this.events.onError?.(new Error('WebSocket unavailable'));
    if (this.socket && (this.socket.readyState === WebSocket.CONNECTING || this.socket.readyState === WebSocket.OPEN)) return;
    this.intentionalClose = false;
    this.events.onState?.('connecting');
    const socket = new WebSocket(this.url);
    socket.binaryType = 'arraybuffer';
    this.socket = socket;
    socket.onopen = () => { this.attempt = 0; this.events.onState?.('open'); };
    socket.onmessage = (event) => this.handleMessage(event.data);
    socket.onerror = () => this.events.onState?.('error');
    socket.onclose = () => {
      this.events.onState?.('closed');
      if (this.reconnect && !this.intentionalClose) this.scheduleReconnect();
    };
  }

  async startRecording(): Promise<void> {
    this.connect();
    if (typeof navigator === 'undefined' || !navigator.mediaDevices?.getUserMedia) throw new Error('Microphone unavailable');
    this.stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    const mimeType = MediaRecorder.isTypeSupported('audio/webm;codecs=opus') ? 'audio/webm;codecs=opus' : 'audio/webm';
    this.recorder = new MediaRecorder(this.stream, { mimeType });
    this.recorder.ondataavailable = (event) => {
      if (event.data.size > 0 && this.socket?.readyState === WebSocket.OPEN) this.socket.send(event.data);
    };
    this.recorder.onstop = () => {
      if (this.socket?.readyState === WebSocket.OPEN) this.socket.send(JSON.stringify({ type: 'audio_end' }));
      this.events.onState?.('processing');
    };
    this.recorder.start(500);
    this.events.onState?.('recording');
  }

  stopRecording(): void {
    if (this.recorder?.state === 'recording') this.recorder.stop();
    this.stream?.getTracks().forEach((track) => track.stop());
    this.stream = null;
  }

  sendJson(payload: object): void {
    if (this.socket?.readyState === WebSocket.OPEN) this.socket.send(JSON.stringify(payload));
  }

  close(): void {
    this.intentionalClose = true;
    if (this.reconnectTimer) clearTimeout(this.reconnectTimer);
    this.stopRecording();
    this.socket?.close();
    this.socket = null;
  }

  private scheduleReconnect(): void {
    const delay = backoffDelay(this.attempt++, this.maxDelayMs, this.jitterMs);
    this.reconnectTimer = setTimeout(() => this.connect(), delay);
  }

  private handleMessage(data: unknown): void {
    if (typeof data !== 'string') return;
    try {
      const parsed = JSON.parse(data) as Partial<VoiceTranscript> & { type?: string };
      if (parsed.text) this.events.onTranscript?.({ text: parsed.text, final: parsed.final ?? parsed.type === 'final', confidence: parsed.confidence });
    } catch (error) {
      this.events.onError?.(error instanceof Error ? error : new Error('Transcript parse failed'));
    }
  }
}

export function createVoiceWsClient(options?: VoiceClientOptions, events?: VoiceClientEvents): VoiceWsClient { return new VoiceWsClient(options, events); }
export const __voiceTest = { backoffDelay, resolveVoiceUrl };
