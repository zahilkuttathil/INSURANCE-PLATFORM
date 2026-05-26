'use client';
import { FormEvent, useState } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { Button } from '@/components/ui/Button';
import { Input } from '@/components/ui/Input';
import { useAuth } from '@/lib/auth/context';
export function LoginForm() { const auth = useAuth(); const router = useRouter(); const params = useSearchParams(); const [email, setEmail] = useState('adjuster@example.com'); const [password, setPassword] = useState('demo-password'); const [error, setError] = useState<string | null>(null); const submit = async (event: FormEvent) => { event.preventDefault(); setError(null); try { await auth.login(email, password); router.replace(params.get('next') ?? '/dashboard'); } catch (e) { setError(auth.phase3Message ?? (e instanceof Error ? e.message : 'Unable to sign in')); } }; return <section className="mx-auto max-w-md p-4 sm:p-6"><h1 className="mb-4 text-2xl font-bold">Sign in</h1><form onSubmit={submit} className="space-y-3 rounded-lg border bg-white p-4"><Input label="Email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} /><Input label="Password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} /><Button type="submit" fullWidth>Login</Button>{error && <p role="alert" className="text-sm text-red-700">{error}</p>}</form></section>; }
