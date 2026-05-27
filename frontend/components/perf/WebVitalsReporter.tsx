'use client';
import { useEffect } from 'react';
import { reportWebVitals } from '@/lib/perf/web-vitals';
export function WebVitalsReporter() { useEffect(() => reportWebVitals(), []); return null; }
