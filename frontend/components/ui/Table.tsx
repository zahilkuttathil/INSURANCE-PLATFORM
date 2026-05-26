import { Fragment } from 'react';
import { cn } from '@/lib/cn';

export interface TableColumn<T> {
  key: keyof T & string;
  header: string;
  /** Optional cell renderer */
  render?: (row: T) => React.ReactNode;
  className?: string;
}

export interface TableProps<T> {
  columns: TableColumn<T>[];
  rows: T[];
  /** Unique id selector */
  getRowId: (row: T) => string;
  emptyMessage?: string;
}

/**
 * Responsive table:
 *  - Below md: stacks as a vertical card list.
 *  - At md and above: renders a proper HTML table.
 */
export function Table<T>({
  columns,
  rows,
  getRowId,
  emptyMessage = 'No results.',
}: TableProps<T>) {
  if (rows.length === 0) {
    return <div className="p-4 text-sm text-slate-500">{emptyMessage}</div>;
  }

  return (
    <Fragment>
      {/* Mobile card view */}
      <ul className="md:hidden space-y-2">
        {rows.map((row) => (
          <li
            key={getRowId(row)}
            className="rounded-md border border-slate-200 bg-white p-3 space-y-1"
          >
            {columns.map((col) => (
              <div key={col.key} className="flex justify-between gap-3 text-sm">
                <span className="font-medium text-slate-600">{col.header}</span>
                <span className="text-right text-slate-900">
                  {col.render ? col.render(row) : String(row[col.key] ?? '')}
                </span>
              </div>
            ))}
          </li>
        ))}
      </ul>

      {/* Desktop table */}
      <div className="hidden md:block overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-slate-200 bg-slate-50">
              {columns.map((col) => (
                <th
                  key={col.key}
                  className={cn('px-4 py-2 text-left font-semibold text-slate-700', col.className)}
                >
                  {col.header}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={getRowId(row)} className="border-b border-slate-100">
                {columns.map((col) => (
                  <td key={col.key} className={cn('px-4 py-2 text-slate-900', col.className)}>
                    {col.render ? col.render(row) : String(row[col.key] ?? '')}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Fragment>
  );
}
