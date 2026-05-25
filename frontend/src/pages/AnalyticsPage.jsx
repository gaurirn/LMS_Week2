/**
 * Analytics Dashboard – Phase 2
 * Displays ETL-generated analytics: summary KPIs, most borrowed books,
 * category stats, monthly trends, overdue transactions, and ETL run history.
 */

import "../styles/analytics.css";
import {
  useAnalyticsSummary,
  useCategoryStats,
  useEtlHistory,
  useMostBorrowed,
  useMonthlyTrends,
  useOverdue,
} from "../hooks/useAnalytics";
import Loader from "../components/Loader";
import Alert from "../components/Alert";

// ── helpers ──────────────────────────────────────────────────────────────────

function fmt(dt) {
  if (!dt) return "—";
  return new Date(dt).toLocaleDateString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
}

function fmtDatetime(dt) {
  if (!dt) return "—";
  return new Date(dt).toLocaleString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

// ── KPI summary tiles ─────────────────────────────────────────────────────────

function SummaryTiles({ data }) {
  const tiles = [
    { label: "Total Books", value: data.total_books, icon: "📚", mod: "info" },
    { label: "Borrowers", value: data.total_borrowers, icon: "👥", mod: "info" },
    { label: "Total Transactions", value: data.total_transactions, icon: "🔁", mod: "info" },
    { label: "Active Loans", value: data.active_loans, icon: "📖", mod: "info" },
    { label: "Overdue Loans", value: data.overdue_loans, icon: "⚠", mod: "warn" },
    {
      label: "Top Category",
      value: data.most_borrowed_category,
      icon: "🏆",
      mod: "info",
      isText: true,
    },
  ];

  return (
    <div className="analytics-grid">
      {tiles.map((t) => (
        <div key={t.label} className={`kpi-tile kpi-tile--${t.mod}`}>
          <span className="kpi-tile__icon">{t.icon}</span>
          <span className="kpi-tile__label">{t.label}</span>
          <span className={t.isText ? "kpi-tile__sub" : "kpi-tile__value"} style={t.isText ? { fontSize: "0.95rem", fontWeight: 700, color: "var(--color-text)" } : {}}>
            {t.value}
          </span>
        </div>
      ))}
      <div className="kpi-tile kpi-tile--info">
        <span className="kpi-tile__icon">🔄</span>
        <span className="kpi-tile__label">Last ETL Run</span>
        <span className="kpi-tile__sub">{fmtDatetime(data.last_etl_run)}</span>
        {data.last_etl_status && (
          <span className={`kpi-tile__sub etl-status--${data.last_etl_status}`}>
            {data.last_etl_status}
          </span>
        )}
      </div>
    </div>
  );
}

// ── Most-borrowed bar chart ───────────────────────────────────────────────────

function MostBorrowedSection() {
  const { data, loading, error } = useMostBorrowed(10);

  return (
    <div className="analytics-section">
      <div className="analytics-section__header">
        <h2 className="analytics-section__title">Most Borrowed Books</h2>
        {data && (
          <span className="analytics-section__badge">Top {data.items.length}</span>
        )}
      </div>

      {loading && <Loader label="Loading..." />}
      {error && <Alert type="danger">{error}</Alert>}
      {data && data.items.length === 0 && (
        <p className="no-data">No borrow data yet. Run the ETL pipeline first.</p>
      )}
      {data && data.items.length > 0 && (() => {
        const max = Math.max(...data.items.map((b) => b.borrow_count), 1);
        return (
          <div className="bar-chart">
            {data.items.map((book) => (
              <div key={book.id} className="bar-row">
                <span className="bar-row__label" title={book.title}>
                  {book.title}
                </span>
                <div className="bar-row__track">
                  <div
                    className="bar-row__fill"
                    style={{ width: `${(book.borrow_count / max) * 100}%` }}
                  />
                </div>
                <span className="bar-row__count">{book.borrow_count}</span>
              </div>
            ))}
          </div>
        );
      })()}
    </div>
  );
}

// ── Category-wise borrowing ───────────────────────────────────────────────────

function CategorySection() {
  const { data, loading, error } = useCategoryStats();

  return (
    <div className="analytics-section">
      <div className="analytics-section__header">
        <h2 className="analytics-section__title">Category-wise Borrowing</h2>
        {data && (
          <span className="analytics-section__badge">{data.total} categories</span>
        )}
      </div>

      {loading && <Loader label="Loading..." />}
      {error && <Alert type="danger">{error}</Alert>}
      {data && data.items.length === 0 && (
        <p className="no-data">No category data yet. Run the ETL pipeline first.</p>
      )}
      {data && data.items.length > 0 && (() => {
        const maxBorrows = Math.max(...data.items.map((c) => c.total_borrows), 1);
        return (
          <div className="category-grid">
            {data.items.map((cat) => (
              <div key={cat.id} className="cat-card">
                <span className="cat-card__name">{cat.category}</span>
                <div className="cat-card__row">
                  <span>Total borrows</span>
                  <strong>{cat.total_borrows}</strong>
                </div>
                <div className="cat-card__row">
                  <span>Unique books</span>
                  <strong>{cat.unique_books_borrowed}</strong>
                </div>
                <div className="cat-card__row">
                  <span>Active loans</span>
                  <strong>{cat.active_borrows}</strong>
                </div>
                <div className="cat-card__row">
                  <span>Avg duration</span>
                  <strong>{cat.avg_borrow_duration_days}d</strong>
                </div>
                <div className="cat-card__bar-wrap">
                  <div
                    className="cat-card__bar"
                    style={{ width: `${(cat.total_borrows / maxBorrows) * 100}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        );
      })()}
    </div>
  );
}

// ── SVG Pie chart primitive ───────────────────────────────────────────────────

const PIE_COLORS = [
  "#0f766e", "#f59e0b", "#6366f1", "#10b981",
  "#ef4444", "#f97316", "#8b5cf6", "#06b6d4",
  "#ec4899", "#84cc16",
];

function PieChart({ slices, size = 180 }) {
  const r = size / 2 - 10;
  const cx = size / 2;
  const cy = size / 2;
  const total = slices.reduce((s, sl) => s + sl.value, 0);
  if (total === 0) return <p className="no-data">No data.</p>;

  let angle = -Math.PI / 2; // start at top
  const paths = slices.map((sl, i) => {
    const sweep = (sl.value / total) * 2 * Math.PI;
    const x1 = cx + r * Math.cos(angle);
    const y1 = cy + r * Math.sin(angle);
    angle += sweep;
    const x2 = cx + r * Math.cos(angle);
    const y2 = cy + r * Math.sin(angle);
    const large = sweep > Math.PI ? 1 : 0;
    return (
      <path
        key={i}
        d={`M${cx},${cy} L${x1},${y1} A${r},${r} 0 ${large},1 ${x2},${y2} Z`}
        fill={PIE_COLORS[i % PIE_COLORS.length]}
        stroke="#fff"
        strokeWidth="2"
      >
        <title>{sl.label}: {sl.value} ({((sl.value / total) * 100).toFixed(1)}%)</title>
      </path>
    );
  });

  return (
    <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} aria-label="Pie chart">
      {paths}
    </svg>
  );
}

function PieLegend({ slices, total }) {
  return (
    <ul className="pie-legend">
      {slices.map((sl, i) => (
        <li key={i} className="pie-legend__item">
          <span className="pie-legend__dot" style={{ background: PIE_COLORS[i % PIE_COLORS.length] }} />
          <span className="pie-legend__label">{sl.label}</span>
          <span className="pie-legend__pct">
            {total > 0 ? ((sl.value / total) * 100).toFixed(1) : 0}%
          </span>
          <span className="pie-legend__val">({sl.value})</span>
        </li>
      ))}
    </ul>
  );
}

// ── Category share pie ────────────────────────────────────────────────────────

function CategoryPieSection() {
  const { data, loading, error } = useCategoryStats();

  return (
    <div className="analytics-section">
      <div className="analytics-section__header">
        <h2 className="analytics-section__title">Borrows by Category</h2>
        {data && <span className="analytics-section__badge">{data.total} categories</span>}
      </div>
      {loading && <Loader label="Loading..." />}
      {error && <Alert type="danger">{error}</Alert>}
      {data && data.items.length > 0 && (() => {
        const slices = data.items
          .filter((c) => c.total_borrows > 0)
          .sort((a, b) => b.total_borrows - a.total_borrows)
          .map((c) => ({ label: c.category, value: c.total_borrows }));
        const total = slices.reduce((s, sl) => s + sl.value, 0);
        return (
          <div className="pie-wrap">
            <PieChart slices={slices} size={200} />
            <PieLegend slices={slices} total={total} />
          </div>
        );
      })()}
    </div>
  );
}

// ── Loan status pie ───────────────────────────────────────────────────────────

function LoanStatusPieSection() {
  const { data: summary, loading, error } = useAnalyticsSummary();

  return (
    <div className="analytics-section">
      <div className="analytics-section__header">
        <h2 className="analytics-section__title">Loan Status Breakdown</h2>
      </div>
      {loading && <Loader label="Loading..." />}
      {error && <Alert type="danger">{error}</Alert>}
      {summary && (() => {
        const returned = summary.total_transactions - summary.active_loans;
        const slices = [
          { label: "Returned", value: Math.max(returned, 0) },
          { label: "Active Loans", value: summary.active_loans },
          { label: "Overdue", value: summary.overdue_loans },
        ].filter((s) => s.value > 0);
        const total = slices.reduce((s, sl) => s + sl.value, 0);
        return (
          <div className="pie-wrap">
            <PieChart slices={slices} size={200} />
            <PieLegend slices={slices} total={total} />
          </div>
        );
      })()}
    </div>
  );
}

// ── Monthly trends chart ──────────────────────────────────────────────────────

function MonthlyTrendsSection() {
  const { data, loading, error } = useMonthlyTrends(12);

  return (
    <div className="analytics-section">
      <div className="analytics-section__header">
        <h2 className="analytics-section__title">Monthly Borrowing Trends</h2>
        {data && (
          <span className="analytics-section__badge">Last {data.items.length} months</span>
        )}
      </div>

      {loading && <Loader label="Loading..." />}
      {error && <Alert type="danger">{error}</Alert>}
      {data && data.items.length === 0 && (
        <p className="no-data">No trend data yet. Run the ETL pipeline first.</p>
      )}
      {data && data.items.length > 0 && (() => {
        const maxVal = Math.max(...data.items.flatMap((m) => [m.new_borrows, m.returns]), 1);
        const chartHeight = 120;

        return (
          <>
            <div style={{ overflowX: "auto" }}>
              <div
                style={{
                  display: "flex",
                  alignItems: "flex-end",
                  gap: "8px",
                  height: `${chartHeight + 28}px`,
                  minWidth: `${data.items.length * 54}px`,
                  paddingBottom: "28px",
                  position: "relative",
                  borderBottom: "1px solid var(--color-border)",
                }}
              >
                {data.items.map((m) => (
                  <div
                    key={m.id}
                    style={{
                      display: "flex",
                      flexDirection: "column",
                      alignItems: "center",
                      flex: "1",
                      minWidth: "44px",
                    }}
                  >
                    <div
                      style={{
                        display: "flex",
                        alignItems: "flex-end",
                        gap: "2px",
                        height: `${chartHeight}px`,
                        width: "100%",
                        justifyContent: "center",
                      }}
                    >
                      <div
                        title={`Borrows: ${m.new_borrows}`}
                        style={{
                          flex: 1,
                          maxWidth: "18px",
                          height: `${Math.max((m.new_borrows / maxVal) * chartHeight, 2)}px`,
                          background: "var(--color-primary)",
                          borderRadius: "3px 3px 0 0",
                        }}
                      />
                      <div
                        title={`Returns: ${m.returns}`}
                        style={{
                          flex: 1,
                          maxWidth: "18px",
                          height: `${Math.max((m.returns / maxVal) * chartHeight, 2)}px`,
                          background: "var(--color-success)",
                          borderRadius: "3px 3px 0 0",
                          opacity: 0.85,
                        }}
                      />
                    </div>
                    <span
                      style={{
                        fontSize: "0.62rem",
                        color: "var(--color-text-muted)",
                        textAlign: "center",
                        whiteSpace: "nowrap",
                        position: "absolute",
                        bottom: "2px",
                      }}
                    >
                      {m.month_label}
                    </span>
                  </div>
                ))}
              </div>
            </div>
            <div className="chart-legend">
              <span className="chart-legend__item">
                <span
                  className="chart-legend__dot"
                  style={{ background: "var(--color-primary)" }}
                />
                Borrows
              </span>
              <span className="chart-legend__item">
                <span
                  className="chart-legend__dot"
                  style={{ background: "var(--color-success)" }}
                />
                Returns
              </span>
            </div>
          </>
        );
      })()}
    </div>
  );
}

// ── Overdue transactions ──────────────────────────────────────────────────────

function OverdueSection() {
  const { data, loading, error } = useOverdue();

  return (
    <div className="analytics-section">
      <div className="analytics-section__header">
        <h2 className="analytics-section__title">Overdue Transactions</h2>
        {data && (
          <span className="analytics-section__badge" style={{ background: data.total > 0 ? "#fee2e2" : undefined, color: data.total > 0 ? "#991b1b" : undefined }}>
            {data.total} overdue ({data.overdue_threshold_days}+ days)
          </span>
        )}
      </div>

      {loading && <Loader label="Loading..." />}
      {error && <Alert type="danger">{error}</Alert>}
      {data && data.items.length === 0 && (
        <p className="no-data" style={{ color: "var(--color-success)" }}>
          No overdue transactions. All borrowers are on time!
        </p>
      )}
      {data && data.items.length > 0 && (
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>Book</th>
                <th>Borrower</th>
                <th>Borrowed On</th>
                <th>Days Overdue</th>
              </tr>
            </thead>
            <tbody>
              {data.items.map((row) => (
                <tr key={row.id} className="etl-log-row">
                  <td>
                    <div style={{ fontWeight: 600 }}>{row.book_title}</div>
                    <div style={{ fontSize: "0.78rem", color: "var(--color-text-muted)" }}>
                      {row.book_isbn}
                    </div>
                  </td>
                  <td>
                    <div>{row.borrower_name}</div>
                    <div style={{ fontSize: "0.78rem", color: "var(--color-text-muted)" }}>
                      {row.borrower_email}
                    </div>
                  </td>
                  <td>{fmt(row.borrow_date)}</td>
                  <td>
                    <span className="overdue-badge">{row.days_overdue}d</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

// ── ETL run history ───────────────────────────────────────────────────────────

function EtlHistorySection() {
  const { data, loading, error } = useEtlHistory();

  return (
    <div className="analytics-section">
      <div className="analytics-section__header">
        <h2 className="analytics-section__title">ETL Run History</h2>
        {data && (
          <span className="analytics-section__badge">Last {data.items.length} runs</span>
        )}
      </div>

      {loading && <Loader label="Loading..." />}
      {error && <Alert type="danger">{error}</Alert>}
      {data && data.items.length === 0 && (
        <p className="no-data">No ETL runs recorded yet.</p>
      )}
      {data && data.items.length > 0 && (
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>Run At</th>
                <th>Status</th>
                <th>Extracted</th>
                <th>Loaded</th>
                <th>Duration</th>
              </tr>
            </thead>
            <tbody>
              {data.items.map((run) => (
                <tr key={run.id} className="etl-log-row">
                  <td>{fmtDatetime(run.run_at)}</td>
                  <td>
                    <span className={`etl-status--${run.status}`}>{run.status}</span>
                  </td>
                  <td>{run.records_extracted}</td>
                  <td>{run.records_loaded}</td>
                  <td>{run.duration_seconds}s</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

// ── Page root ────────────────────────────────────────────────────────────────

export default function AnalyticsPage() {
  const { data: summary, loading, error } = useAnalyticsSummary();

  return (
    <div className="container">
      <div className="page-header">
        <div>
          <h1 className="page-header__title">Analytics Dashboard</h1>
          <p className="page-header__subtitle">
            ETL-generated insights on borrowing patterns, trends, and overdue activity.
          </p>
        </div>
      </div>

      {loading && <Loader label="Loading analytics..." />}
      {error && (
        <Alert type="info">
          Analytics data is unavailable. Please run the ETL pipeline first:{" "}
          <code>cd backend &amp;&amp; python -m etl.etl_pipeline</code>
        </Alert>
      )}
      {summary && <SummaryTiles data={summary} />}

      <div className="grid grid--cols-2">
        <MostBorrowedSection />
        <CategorySection />
      </div>

      <div className="grid grid--cols-2">
        <CategoryPieSection />
        <LoanStatusPieSection />
      </div>

      <MonthlyTrendsSection />
      <OverdueSection />
      <EtlHistorySection />
    </div>
  );
}
