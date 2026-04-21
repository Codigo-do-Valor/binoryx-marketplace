import { useState } from "react";
import "./admin-alert-center.css";

export interface AdminAlert {
  title: string;
  detail: string;
  tone: "error" | "accent" | "neutral";
  action_label: string;
  action_href: string;
  runbook_key: string;
}

interface AdminAlertCenterProps {
  alerts: AdminAlert[];
}

export function AdminAlertCenter({ alerts }: AdminAlertCenterProps) {
  const [expandedRunbook, setExpandedRunbook] = useState<string | null>(null);

  if (!alerts || alerts.length === 0) {
    return (
      <div className="alert-center-empty">
        <p>Nenhum alerta ativo no momento.</p>
      </div>
    );
  }

  return (
    <div className="alert-center">
      {alerts.map((alert) => (
        <div
          key={alert.runbook_key}
          className={`alert-item alert-${alert.tone}`}
          onClick={() =>
            setExpandedRunbook(
              expandedRunbook === alert.runbook_key ? null : alert.runbook_key
            )
          }
        >
          <div className="alert-header">
            <div className="alert-content">
              <h4>{alert.title}</h4>
              <p>{alert.detail}</p>
            </div>
            <a
              href={alert.action_href}
              className="alert-action"
              onClick={(e) => e.stopPropagation()}
            >
              {alert.action_label}
            </a>
          </div>
          {expandedRunbook === alert.runbook_key && (
            <div className="alert-runbook">
              <p>
                <strong>Runbook:</strong> {alert.runbook_key}
              </p>
            </div>
          )}
        </div>
      ))}
    </div>
  );
}
