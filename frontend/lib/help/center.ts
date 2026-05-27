export type HelpArticle = { slug: string; title: string; category: string; excerpt: string; keywords: string[] };
const rawArticles: [string, string, string, string, string[]][] = [
  ['getting-started','Getting started','Basics','Launch the platform, choose a persona, and open your first workspace.',['start','setup','workspace']],
  ['filing-claim','Filing a claim','Claims','Create a claim, upload documents, and monitor adjudication.',['claim','upload']],
  ['osfi-b20','OSFI B-20 guide','Compliance','Mortgage underwriting controls for Canadian regulated lenders.',['osfi','mortgage']],
  ['voice-agent','Voice agent usage','Automation','Use voice sessions for guided intake and summaries.',['voice','agent']],
  ['api-portal','API portal','Developers','Issue keys and monitor usage in the portal.',['api','keys']],
  ['billing','Billing summary','Admin','Understand plan, quota, and invoice stubs.',['billing','plan']],
  ['team-roles','Team roles','Admin','Grant admin, operator, or viewer access.',['roles','invite']],
  ['hipaa','HIPAA safeguards','Compliance','Handle health data with privacy-first controls.',['hipaa','health']],
  ['mortgage-workflow','Mortgage workflow','Mortgage','Run automated underwriting checks.',['mortgage','underwriting']],
  ['life-health','Life and health','LOB','Review eligibility, risk, and claim details.',['life','health']],
  ['auto-claims','Auto claims','Claims','Triage accident claims and payment status.',['auto','claims']],
  ['pc-claims','Property and casualty','Claims','Manage commercial and P&C claims.',['property','casualty']],
  ['keyboard','Keyboard shortcuts','Accessibility','Navigate with keyboard-first actions.',['keyboard','a11y']],
  ['themes','Themes','Accessibility','Switch light, dark, and high contrast modes.',['theme','contrast']],
  ['notifications','Notifications','System','Configure claims, payments, and system alerts.',['notifications','email']],
  ['support','Support tickets','Support','Open a ticket and track history.',['support','ticket']],
  ['security','Security overview','Security','Review encryption, audit, and SSO controls.',['security','audit']],
  ['data-export','Data export','Admin','Export operational summaries for compliance review.',['export','data']],
  ['release-notes','Release notes','Launch','Find v2.0 launch changes.',['release','changelog']],
  ['mobile','Mobile usage','Mobile','Use bottom navigation and touch-friendly forms.',['mobile','responsive']],
];
export const helpArticles: HelpArticle[] = rawArticles.map(([slug, title, category, excerpt, keywords]) => ({ slug, title, category, excerpt, keywords }));
export function searchHelp(query: string) { const q = query.trim().toLowerCase(); if (!q) return helpArticles; return helpArticles.map((article) => ({ article, score: [article.title, article.category, article.excerpt, ...article.keywords].join(' ').toLowerCase().includes(q) ? 2 : fuzzy(article.title.toLowerCase(), q) ? 1 : 0 })).filter((x) => x.score > 0).sort((a, b) => b.score - a.score).map((x) => x.article); }
function fuzzy(text: string, query: string) { let i = 0; for (const char of text) if (char === query[i]) i += 1; return i === query.length; }
