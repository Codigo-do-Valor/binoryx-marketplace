import { Suspense } from "react";

async function AdminPage(props: { searchParams: Promise<Record<string, string | string[]>> }) {
  const searchParams = await props.searchParams;

  const status = (searchParams.status as string) || "all";
  const tenant = (searchParams.tenant as string) || "";
  const page = parseInt((searchParams.page as string) || "1", 10);
  const page_size = Math.min(Math.max(parseInt((searchParams.page_size as string) || "10", 10), 1), 50);
  const sort_by = (searchParams.sort_by as string) || "name";
  const sort_dir = (searchParams.sort_dir as string) || "asc";

  const apiUrl = new URL("/api/v1/admin/overview", process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000");
  apiUrl.searchParams.set("status", status);
  if (tenant) apiUrl.searchParams.set("tenant", tenant);
  apiUrl.searchParams.set("page", String(page));
  apiUrl.searchParams.set("page_size", String(page_size));
  apiUrl.searchParams.set("sort_by", sort_by);
  apiUrl.searchParams.set("sort_dir", sort_dir);

  let overview = null;
  let apiError = false;

  try {
    const res = await fetch(apiUrl.toString(), {
      next: { revalidate: 30 },
    });
    if (res.ok) {
      overview = await res.json();
    } else {
      apiError = true;
    }
  } catch {
    apiError = true;
  }

  const apiOffline = apiError || !overview;

  return (
    <main className="admin-main">
      {/* Connectivity Panel */}
      <section
        className={`journey-panel admin-connectivity-panel ${apiOffline ? "is-offline" : "is-online"}`}
      >
        <div className="admin-connectivity-content">
          <div className="admin-connectivity-dot" />
          <div>
            <p className="admin-connectivity-status">
              {apiOffline ? "API indisponível" : "Sistema operacional"}
            </p>
            <p className="admin-connectivity-detail">
              {apiOffline ? "Dados não podem ser carregados no momento" : "Monitoramento ativo"}
            </p>
          </div>
        </div>
      </section>

      {/* highlights */}
      {!apiOffline && overview?.highlights && (
        <section className="journey-panel admin-highlights-section">
          <h3>Pilares de Operacao</h3>
          <div className="highlights-grid">
            {overview.highlights.map((item: { label: string; value: string }) => (
              <div key={item.label} className="highlight-card">
                <p className="highlight-label">{item.label}</p>
                <p className="highlight-value">{item.value}</p>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Sidebar + Main Metrics */}
      {!apiOffline && overview?.sidebar_items && (
        <section className="journey-panel admin-sidebar-section">
          <aside className="admin-sidebar">
            <h3>Navegacao Rapida</h3>
            <ul>
              {overview.sidebar_items.map((item: { label: string; value: string; href: string }) => (
                <li key={item.label}>
                  <a href={item.href}>
                    <strong>{item.label}</strong>
                    <span>{item.value}</span>
                  </a>
                </li>
              ))}
            </ul>
          </aside>

          <div className="admin-metrics-container">
            {overview.metric_cards?.map((card: { eyebrow: string; title: string; description: string }) => (
              <div key={card.title} className="metric-card">
                <p className="metric-eyebrow">{card.eyebrow}</p>
                <p className="metric-title">{card.title}</p>
                <p className="metric-description">{card.description}</p>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Quick Actions */}
      {!apiOffline && overview?.quick_actions ? (
        overview.quick_actions.length > 0 ? (
          <section id="acoes-rapidas" className="journey-panel admin-quick-actions-section">
            <h3>Acoes Rapidas</h3>
            <div className="quick-actions-grid">
              {overview.quick_actions.map((action: { label: string; detail: string; href: string }) => (
                <a key={action.label} href={action.href} className="quick-action-card">
                  <h4>{action.label}</h4>
                  <p>{action.detail}</p>
                  <strong>Ir →</strong>
                </a>
              ))}
            </div>
          </section>
        ) : (
          <section className="journey-panel">
            <p className="empty-state">Nenhuma acao rapida disponivel.</p>
          </section>
        )
      ) : null}

      {/* Alert Center */}
      {!apiOffline && overview?.alerts ? (
        <section id="alertas" className="journey-panel admin-alerts-section">
          <h3>Centro de Alertas</h3>
          <AdminAlertCenter alerts={overview.alerts} />
        </section>
      ) : null}

      {/* Queues */}
      {!apiOffline && overview?.queues && (
        <section id="filas" className="journey-panel admin-queues-section">
          <h3>Filas e Jobs</h3>
          <div className="queues-grid">
            {overview.queues.map((q: { name: string; jobs: string; latency: string }) => (
              <div key={q.name} className="queue-card">
                <p className="queue-name">{q.name}</p>
                <p className="queue-jobs">{q.jobs}</p>
                <p className="queue-latency">{q.latency}</p>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Tenants Table */}
      {!apiOffline && overview?.tenants ? (
        <section id="tenants" className="journey-panel admin-tenants-section">
          <h3>Tenants</h3>
          {overview.tenants.length > 0 ? (
            <div className="table-container">
              <table>
                <thead>
                  <tr>
                    <th>Nome</th>
                    <th>Status</th>
                    <th>GMV</th>
                    <th>SLA</th>
                  </tr>
                </thead>
                <tbody>
                  {overview.tenants.map((tenant: { name: string; status: string; gmv: string; sla: string }) => (
                    <tr key={tenant.name}>
                      <td>{tenant.name}</td>
                      <td>{tenant.status}</td>
                      <td>{tenant.gmv}</td>
                      <td>{tenant.sla}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <p className="empty-state">Nenhum tenant encontrado.</p>
          )}
          {overview.pagination && (
            <div className="pagination-info">
              <p>
                Pagina {overview.pagination.page} de {overview.pagination.total_pages} ({overview.pagination.total_items} registros)
              </p>
            </div>
          )}
        </section>
      ) : null}
    </main>
  );
}

// Alert Center Component (defined locally for demo purposes)
function AdminAlertCenter({ alerts }: { alerts: Array<{ title: string; detail: string; tone: string; action_label: string; action_href: string; runbook_key: string }> }) {
  return (
    <div className="alert-center">
      {alerts.length > 0 ? (
        alerts.map((alert) => (
          <div key={alert.runbook_key} className={`alert-item alert-${alert.tone}`}>
            <div className="alert-content">
              <h4>{alert.title}</h4>
              <p>{alert.detail}</p>
            </div>
            <a href={alert.action_href} className="alert-action">
              {alert.action_label}
            </a>
          </div>
        ))
      ) : (
        <p className="empty-state">Nenhum alerta ativo no momento.</p>
      )}
    </div>
  );
}

export default AdminPage;
