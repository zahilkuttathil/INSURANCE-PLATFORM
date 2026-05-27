export type NotificationTone = 'info' | 'success' | 'warning' | 'danger';
export interface AppNotification { id: string; title: string; body: string; tone: NotificationTone; read: boolean; createdAt: string; }
type Listener = (items: AppNotification[]) => void;
class NotificationManager {
  private items: AppNotification[] = [];
  private listeners = new Set<Listener>();
  subscribe(listener: Listener): () => void { this.listeners.add(listener); listener(this.items); return () => this.listeners.delete(listener); }
  notify(title: string, body: string, tone: NotificationTone = 'info'): AppNotification { const item = { id: `n-${Date.now()}-${Math.random().toString(16).slice(2)}`, title, body, tone, read: false, createdAt: new Date().toISOString() }; this.items = [item, ...this.items].slice(0, 50); this.emit(); return item; }
  markAllRead(): void { this.items = this.items.map((item) => ({ ...item, read: true })); this.emit(); }
  private emit(): void { this.listeners.forEach((listener) => listener(this.items)); }
}
export const notificationManager = new NotificationManager();
