'use client';

import { Component, type ErrorInfo, type ReactNode } from 'react';
import { Button } from '@/components/ui/Button';
import { trackError } from '@/lib/analytics/client';

export class SectionErrorBoundary extends Component<{ children: ReactNode; label?: string }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  componentDidCatch(error: Error, info: ErrorInfo) { trackError(this.props.label ?? 'section_error', { message: error.message, componentStack: (info.componentStack ?? '').slice(0, 120) }); }
  render() {
    if (!this.state.failed) return this.props.children;
    return <div role="alert" className="rounded-xl border border-red-200 bg-red-50 p-4 text-red-900"><h2 className="font-semibold">This section could not load.</h2><p className="text-sm">Try again or continue with another workflow.</p><Button variant="secondary" onClick={() => this.setState({ failed: false })}>Retry</Button></div>;
  }
}
