export type NotificationTone = 'info' | 'success' | 'warning' | 'danger';
export type NotificationCategory = 'claims' | 'payments' | 'system';
export interface AppNotification { id: string; title: string; body: string; tone: NotificationTone; category: NotificationCategory; read: boolean; createdAt: string; }
export interface NotificationPreferences { emailDigest: boolean; channels: Record<NotificationCategory, { inApp: boolean; email: boolean; push: boolean }>; }
type Listener = (items: AppNotification[]) => void;
class NotificationManager {
  private items: AppNotification[] = [];
  private preferences: NotificationPreferences = { emailDigest: true, channels: { claims: { inApp: true, email: true, push: false }, payments: { inApp: true, email: true, push: false }, system: { inApp: true, email: true, push: true } } };
  private listeners = new Set<Listener>();
  subscribe(listener: Listener): () => void { this.listeners.add(listener); listener(this.items); return () => this.listeners.delete(listener); }
  notify(title: string, body: string, tone: NotificationTone = 'info', category: NotificationCategory = 'system'): AppNotification { const item = { id: `n-${Date.now()}-${Math.random().toString(16).slice(2)}`, title, body, tone, category, read: false, createdAt: new Date().toISOString() }; this.items = [item, ...this.items].slice(0, 50); this.emit(); return item; }
  getPreferences(): NotificationPreferences { return this.preferences; }
  updatePreferences(next: Partial<NotificationPreferences>): NotificationPreferences { this.preferences = { ...this.preferences, ...next }; return this.preferences; }
  markAllRead(): void { this.items = this.items.map((item) => ({ ...item, read: true })); this.emit(); }
  private emit(): void { this.listeners.forEach((listener) => listener(this.items)); }
}
export const notificationManager = new NotificationManager();
