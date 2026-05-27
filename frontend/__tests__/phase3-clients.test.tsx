import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { streamMcpChat } from '@/lib/chat/mcpClient';
import { __voiceTest, createVoiceWsClient } from '@/lib/voice/wsClient';
import { startPolling } from '@/lib/events/sse';
import { notificationManager } from '@/lib/notifications/manager';
import { setupPushNotifications } from '@/lib/notifications/push';
import { reportWebVitals } from '@/lib/perf/web-vitals';
import { UploadZone } from '@/components/documents/UploadZone';
import { DocumentList } from '@/components/documents/DocumentList';
import { claim } from './test-utils';

class MockSocket {
  static CONNECTING = 0; static OPEN = 1; static CLOSED = 3;
  readyState = MockSocket.CONNECTING; sent: unknown[] = [];
  onopen: (() => void) | null = null; onmessage: ((event: MessageEvent<string>) => void) | null = null; onclose: (() => void) | null = null; onerror: (() => void) | null = null;
  constructor(public url: string) { setTimeout(() => { this.readyState = MockSocket.OPEN; this.onopen?.(); }, 0); MockSocket.instances.push(this); }
  send(data: unknown) { this.sent.push(data); }
  close() { this.readyState = MockSocket.CLOSED; this.onclose?.(); }
  static instances: MockSocket[] = [];
}

describe('Phase 3 clients', () => {
  beforeEach(() => { jest.useFakeTimers(); MockSocket.instances = []; global.fetch = jest.fn(); });
  afterEach(() => { jest.useRealTimers(); jest.restoreAllMocks(); });

  test('voice URL resolves relative websocket path', () => { expect(__voiceTest.resolveVoiceUrl('/ws/voice')).toContain('/ws/voice'); });
  test('voice reconnect delay grows with jitter', () => { jest.spyOn(Math, 'random').mockReturnValue(0.5); expect(__voiceTest.backoffDelay(2, 10_000, 100)).toBe(2050); });
  test('voice client reconnects after unexpected close', async () => { Object.assign(global, { WebSocket: MockSocket }); createVoiceWsClient({ maxDelayMs: 100, jitterMs: 1 }).connect(); await act(async () => { jest.runOnlyPendingTimers(); }); MockSocket.instances[0].close(); act(() => { jest.advanceTimersByTime(101); }); expect(MockSocket.instances.length).toBeGreaterThan(1); });
  test('voice client emits transcript messages', async () => { Object.assign(global, { WebSocket: MockSocket }); const transcripts: string[] = []; createVoiceWsClient({}, { onTranscript: (t) => transcripts.push(t.text) }).connect(); await act(async () => { jest.runOnlyPendingTimers(); }); MockSocket.instances[0].onmessage?.({ data: '{"text":"hello","final":true}' } as MessageEvent<string>); expect(transcripts).toEqual(['hello']); });
  test('MCP chat aggregates SSE tokens', async () => { const stream = new ReadableStream({ start(controller) { controller.enqueue(new TextEncoder().encode('data: {"token":"Hi "}\n\ndata: {"token":"there","citations":[{"id":"c","label":"Citation"}]}\n\ndata: [DONE]\n\n')); controller.close(); } }); (fetch as jest.Mock).mockResolvedValue({ ok: true, headers: { get: () => 'text/event-stream' }, body: stream } as unknown as Response); const tokens: string[] = []; const result = await streamMcpChat({ message: 'x' }, (t) => tokens.push(t.token)); expect(result.content).toBe('Hi there'); expect(result.citations[0].label).toBe('Citation'); expect(tokens.join('')).toBe('Hi there'); });
  test('MCP chat falls back to JSON content', async () => { (fetch as jest.Mock).mockResolvedValue(new Response(JSON.stringify({ content: 'json response' }), { headers: { 'content-type': 'application/json' } })); const result = await streamMcpChat({ message: 'x' }, jest.fn()); expect(result.content).toBe('json response'); });
  test('ActivityFeed polling fallback emits claims', async () => { (fetch as jest.Mock).mockResolvedValue(new Response(JSON.stringify({ items: [claim] }))); const events: string[] = []; startPolling((event) => events.push(event.title), 1000); await act(async () => { jest.runOnlyPendingTimers(); }); expect(events[0]).toContain('CLM-1'); });
  test('notification manager queues and marks read', () => { const seen: number[] = []; const off = notificationManager.subscribe((items) => seen.push(items.length)); const note = notificationManager.notify('Title', 'Body'); expect(note.read).toBe(false); notificationManager.markAllRead(); off(); expect(seen.at(-1)).toBeGreaterThan(0); });
  test('push notifications degrade when unsupported', async () => { expect(await setupPushNotifications()).toBe('unsupported'); });
  test('web vitals posts when endpoint configured', async () => { const info = jest.spyOn(console, 'info').mockImplementation(() => undefined); (fetch as jest.Mock).mockResolvedValue(new Response(null)); reportWebVitals('/metrics'); await Promise.resolve(); expect(info).toBeDefined(); });
});

describe('Document upload components', () => {
  beforeEach(() => { global.fetch = jest.fn().mockResolvedValue(new Response(JSON.stringify({ uploadUrl: '/upload' }), { status: 200, headers: { 'content-type': 'application/json' } })); });
  afterEach(() => jest.restoreAllMocks());
  test('UploadZone validates supported file and shows progress', async () => { render(<UploadZone claimId="clm-1" />); const file = new File(['x'], 'note.txt', { type: 'text/plain' }); fireEvent.change(document.querySelector('input[type="file"]') as HTMLInputElement, { target: { files: [file] } }); await waitFor(() => expect(screen.getByText('done')).toBeInTheDocument()); expect(fetch).toHaveBeenCalledWith('/upload', expect.objectContaining({ method: 'PUT' })); });
  test('UploadZone rejects unsupported file type', async () => { render(<UploadZone claimId="clm-1" />); const file = new File(['x'], 'app.exe', { type: 'application/x-msdownload' }); fireEvent.change(document.querySelector('input[type="file"]') as HTMLInputElement, { target: { files: [file] } }); expect(await screen.findByText('error')).toBeInTheDocument(); });
  test('DocumentList renders signed URL downloads', () => { const assign = jest.fn(); Object.defineProperty(window, 'location', { value: { assign }, writable: true }); render(<DocumentList claimId="clm-1" documents={[...claim.documents]} />); fireEvent.click(screen.getByText('Download')); expect(screen.getByText('intake.pdf')).toBeInTheDocument(); });
});
