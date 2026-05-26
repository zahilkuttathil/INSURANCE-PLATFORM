import Link from 'next/link';

const personas = [
  {
    href: '/life-health-underwriting',
    title: 'Life & Health — Underwriting',
    description: 'Assess applications, medical history and risk scoring.',
  },
  {
    href: '/life-health-claims',
    title: 'Life & Health — Claims',
    description: 'Adjudicate medical and life claims with AI-assisted review.',
  },
  {
    href: '/automotive-claims',
    title: 'Automotive Claims',
    description: 'Triage FNOL, damage photos and repair estimates.',
  },
  {
    href: '/property-casualty-claims',
    title: 'Property & Casualty Claims',
    description: 'Home, fire, flood and liability investigations.',
  },
  {
    href: '/mortgage-underwriting',
    title: 'Mortgage Underwriting',
    description: 'Income, asset and property verification.',
  },
];

export default function HomePage() {
  return (
    <section
      className="
        mx-auto w-full max-w-6xl
        px-3 sm:px-4 md:px-6
        py-4 sm:py-6 md:py-8
      "
    >
      <header className="mb-4 sm:mb-6 md:mb-8">
        <h1 className="text-2xl sm:text-3xl md:text-4xl font-bold tracking-tight text-slate-900">
          Select a workbench
        </h1>
        <p className="mt-2 text-sm sm:text-base text-slate-600">
          Choose the persona that matches the work you are doing today.
        </p>
      </header>

      <ul
        className="
          grid
          grid-cols-1 gap-3
          sm:grid-cols-2 sm:gap-4
          lg:grid-cols-3 lg:gap-6
        "
      >
        {personas.map((p) => (
          <li key={p.href}>
            <Link
              href={p.href}
              className="
                group flex h-full min-h-tap flex-col
                rounded-lg border border-slate-200 bg-white
                p-4 sm:p-5
                shadow-sm transition
                hover:border-brand-400 hover:shadow-md
                focus:outline-none focus:ring-2 focus:ring-brand-500
              "
            >
              <span className="text-base sm:text-lg font-semibold text-slate-900 group-hover:text-brand-700">
                {p.title}
              </span>
              <span className="mt-1 text-sm text-slate-600">{p.description}</span>
            </Link>
          </li>
        ))}
      </ul>
    </section>
  );
}
