export function FieldHelp({ id, text }: { id: string; text: string }) {
  return <span id={id} role="tooltip" className="ms-1 inline-flex h-5 w-5 items-center justify-center rounded-full bg-slate-200 text-xs font-bold text-slate-700" title={text}>?</span>;
}
