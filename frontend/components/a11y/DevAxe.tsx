'use client';
import { useEffect } from 'react';
export function DevAxe() { useEffect(() => { if (process.env.NODE_ENV !== 'development') return; void Promise.all([import('@axe-core/react'), import('react'), import('react-dom')]).then(([axe, React, ReactDOM]) => axe.default(React.default, ReactDOM, 1000)); }, []); return null; }
