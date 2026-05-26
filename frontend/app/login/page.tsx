import { Suspense } from 'react';
import { LoginForm } from './LoginForm';
export default function LoginPage() { return <Suspense fallback={<p className="p-4">Loading sign in…</p>}><LoginForm /></Suspense>; }
