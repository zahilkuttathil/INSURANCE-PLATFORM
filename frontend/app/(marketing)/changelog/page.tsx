import { promises as fs } from 'fs';
import path from 'path';
export default async function ChangelogPage() { let notes = 'Release notes are being prepared.'; try { notes = await fs.readFile(path.join(process.cwd(), 'RELEASE_NOTES_v2.0.md'), 'utf8'); } catch {} return <main className="min-h-full overflow-y-auto bg-white p-4 md:p-10"><article className="prose mx-auto max-w-4xl"><h1>Public changelog</h1><pre className="whitespace-pre-wrap rounded-lg bg-slate-50 p-4 text-sm">{notes}</pre></article></main>; }
