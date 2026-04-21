"""Admin overview endpoints."""

import math
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Literal
from urllib.parse import urlencode

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db import get_db
from app.domain.tenant_health import TenantHealthRules, derive_tenant_sla, derive_tenant_status
from app.models import Order, User

router = APIRouter(prefix="/admin")


def build_admin_action_href(
    *,
    anchor: str,
    status: Literal["all", "active", "attention", "setup"],
    tenant: str,
    page_size: int,
    sort_by: Literal["name", "status", "gmv", "sla"],
    sort_dir: Literal["asc", "desc"],
    override_status: Literal["all", "active", "attention", "setup"] | None = None,
) -> str:
    """Build a deep-link to admin keeping current filters where applicable."""
    params: dict[str, str] = {
        "status": override_status or status,
        "page": "1",
        "page_size": str(page_size),
        "sort_by": sort_by,
        "sort_dir": sort_dir,
    }

    tenant_query = tenant.strip()
    if tenant_query:
        params["tenant"] = tenant_query

    return f"/admin?{urlencode(params)}{anchor}"


def get_mock_tenants():
    """Fallback tenant dataset used when database has no usable data."""
    return [
        {"name": "Escola Horizonte", "status": "Ativa", "gmv": "R$ 18.240", "sla": "99.2%"},
        {"name": "Colegio Binario", "status": "Atencao", "gmv": "R$ 9.870", "sla": "96.8%"},
        {"name": "Rede Campus Sul", "status": "Ativa", "gmv": "R$ 22.110", "sla": "99.6%"},
        {"name": "Vortex Edu Partner", "status": "Configuracao", "gmv": "R$ 4.540", "sla": "94.7%"},
        {"name": "Escola Aurora", "status": "Ativa", "gmv": "R$ 7.260", "sla": "98.2%"},
        {"name": "Colegio Delta", "status": "Atencao", "gmv": "R$ 6.980", "sla": "95.8%"},
        {"name": "Instituto Nova Era", "status": "Configuracao", "gmv": "R$ 3.140", "sla": "93.1%"},
        {"name": "Escola Mar Azul", "status": "Ativa", "gmv": "R$ 8.410", "sla": "97.6%"},
        {"name": "Colegio Sol Nascente", "status": "Atencao", "gmv": "R$ 5.780", "sla": "94.9%"},
        {"name": "Rede Estrela Guia", "status": "Ativa", "gmv": "R$ 11.390", "sla": "98.8%"},
        {"name": "Escola Horizonte Leste", "status": "Ativa", "gmv": "R$ 7.910", "sla": "97.2%"},
        {"name": "Colegio Ponte Alta", "status": "Configuracao", "gmv": "R$ 2.740", "sla": "92.4%"},
        {"name": "Instituto Saber Vivo", "status": "Ativa", "gmv": "R$ 10.520", "sla": "98.4%"},
        {"name": "Escola Vale Verde", "status": "Atencao", "gmv": "R$ 6.150", "sla": "95.1%"},
        {"name": "Colegio Integral Prime", "status": "Ativa", "gmv": "R$ 9.330", "sla": "97.9%"},
        {"name": "Rede Alfa Educacao", "status": "Configuracao", "gmv": "R$ 3.860", "sla": "93.9%"},
    ]


def format_brl(cents: int) -> str:
    """Convert integer cents to BRL currency string used by frontend."""
    amount = Decimal(cents) / Decimal(100)
    formatted = f"{amount:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {formatted}"


def load_tenants_from_db(db: Session) -> list[dict[str, str]]:
    """Aggregate tenants from orders and users tables."""
    tenant_name_rows = (
        db.query(User.tenant_id, func.max(User.full_name).label("tenant_name"))
        .group_by(User.tenant_id)
        .all()
    )
    tenant_name_map = {
        row.tenant_id: (row.tenant_name or "").strip() for row in tenant_name_rows if row.tenant_id
    }

    order_rows = db.query(Order.tenant_id, Order.total_amount_cents, Order.status, Order.created_at).all()

    if not order_rows:
        return []

    now = datetime.utcnow()
    recent_cutoff = now - timedelta(days=settings.SLA_RECENT_DAYS)
    stale_pending_cutoff = now - timedelta(hours=settings.SLA_STALE_HOURS)
    health_rules = TenantHealthRules(
        min_total_orders_for_active=settings.TENANT_MIN_TOTAL_ORDERS_FOR_ACTIVE,
        min_recent_orders_for_active=settings.TENANT_MIN_RECENT_ORDERS_FOR_ACTIVE,
        pending_ratio_attention_threshold=settings.TENANT_PENDING_RATIO_ATTENTION_THRESHOLD,
    )

    tenant_metrics_map: dict[str, dict[str, int]] = {}
    for row in order_rows:
        tenant_id = row.tenant_id or "unknown"
        stats = tenant_metrics_map.setdefault(
            tenant_id,
            {
                "gmv_cents": 0,
                "total_orders": 0,
                "recent_orders": 0,
                "pending_orders": 0,
                "stale_pending_orders": 0,
            },
        )

        order_amount = int(row.total_amount_cents or 0)
        order_status = (row.status or "").lower()
        created_at = row.created_at or now

        stats["gmv_cents"] += order_amount
        stats["total_orders"] += 1

        if created_at >= recent_cutoff:
            stats["recent_orders"] += 1

        if order_status == "pending":
            stats["pending_orders"] += 1
            if created_at <= stale_pending_cutoff:
                stats["stale_pending_orders"] += 1

    tenants: list[dict[str, str]] = []
    for tenant_id, stats in tenant_metrics_map.items():
        total_orders = stats["total_orders"]
        recent_orders = stats["recent_orders"]
        pending_orders = stats["pending_orders"]
        stale_pending_orders = stats["stale_pending_orders"]
        gmv_cents = stats["gmv_cents"]

        default_name = f"Tenant {tenant_id[:8]}" if tenant_id != "unknown" else "Tenant sem ID"
        tenant_name = tenant_name_map.get(tenant_id) or default_name

        tenants.append(
            {
                "name": tenant_name,
                "status": derive_tenant_status(
                    total_orders,
                    recent_orders,
                    pending_orders,
                    stale_pending_orders,
                    rules=health_rules,
                ),
                "gmv": format_brl(gmv_cents),
                "sla": derive_tenant_sla(
                    total_orders,
                    recent_orders,
                    pending_orders,
                    stale_pending_orders,
                    rules=health_rules,
                ),
            }
        )

    return tenants


@router.get("/overview")
async def admin_overview(
    status: Literal["all", "active", "attention", "setup"] = "all",
    tenant: str = "",
    page: int = 1,
    page_size: int = 10,
    sort_by: Literal["name", "status", "gmv", "sla"] = "name",
    sort_dir: Literal["asc", "desc"] = "asc",
    db: Session = Depends(get_db),
):
    """Return summary data for admin cockpit dashboard."""
    tenants = get_mock_tenants()
    try:
        db_tenants = load_tenants_from_db(db)
        if db_tenants:
            tenants = db_tenants
    except SQLAlchemyError:
        # Keep backward compatibility for local/dev scenarios without database.
        pass

    status_map = {
        "active": "Ativa",
        "attention": "Atencao",
        "setup": "Configuracao",
    }

    filtered_tenants = tenants
    if status != "all":
        filtered_tenants = [item for item in filtered_tenants if item["status"] == status_map[status]]

    tenant_query = tenant.strip().lower()
    if tenant_query:
        filtered_tenants = [item for item in filtered_tenants if tenant_query in item["name"].lower()]

    def parse_brl_to_float(value: str) -> float:
        normalized = value.replace("R$", "").replace(".", "").replace(",", ".").strip()
        return float(normalized)

    def parse_percent_to_float(value: str) -> float:
        return float(value.replace("%", "").strip())

    sort_key_map = {
        "name": lambda item: item["name"],
        "status": lambda item: item["status"],
        "gmv": lambda item: parse_brl_to_float(item["gmv"]),
        "sla": lambda item: parse_percent_to_float(item["sla"]),
    }

    filtered_tenants = sorted(
        filtered_tenants,
        key=sort_key_map[sort_by],
        reverse=sort_dir == "desc",
    )

    safe_page_size = min(max(page_size, 1), 50)
    total_items = len(filtered_tenants)
    total_pages = max(1, math.ceil(total_items / safe_page_size))
    safe_page = min(max(page, 1), total_pages)
    offset = (safe_page - 1) * safe_page_size
    paginated_tenants = filtered_tenants[offset : offset + safe_page_size]

    return {
        "highlights": [
            {"label": "Governanca", "value": "Multi-tenant"},
            {"label": "Operacao", "value": "Monitoramento central"},
            {"label": "Comissoes", "value": "Regras auditaveis"},
        ],
        "sidebar_items": [
            {"label": "Visao geral", "value": "12 KPIs", "href": "#visao-geral"},
            {"label": "Alertas", "value": "4 ativos", "href": "#alertas"},
            {"label": "Tenants", "value": "28 contas", "href": "#tenants"},
            {"label": "Filas e jobs", "value": "9 workers", "href": "#filas"},
            {"label": "Permissoes", "value": "6 perfis", "href": "#permissoes"},
        ],
        "quick_actions": [
            {
                "label": "Tenants em atencao",
                "detail": "Filtrar contas com risco operacional",
                "href": build_admin_action_href(
                    anchor="#tenants",
                    status=status,
                    tenant=tenant,
                    page_size=safe_page_size,
                    sort_by=sort_by,
                    sort_dir=sort_dir,
                    override_status="attention",
                ),
            },
            {
                "label": "Revisar onboarding",
                "detail": "Listar tenants em configuracao",
                "href": build_admin_action_href(
                    anchor="#tenants",
                    status=status,
                    tenant=tenant,
                    page_size=safe_page_size,
                    sort_by=sort_by,
                    sort_dir=sort_dir,
                    override_status="setup",
                ),
            },
            {
                "label": "Abrir alertas",
                "detail": "Ir para incidentes e prioridades",
                "href": build_admin_action_href(
                    anchor="#alertas",
                    status=status,
                    tenant=tenant,
                    page_size=safe_page_size,
                    sort_by=sort_by,
                    sort_dir=sort_dir,
                ),
            },
            {
                "label": "Auditar filas",
                "detail": "Checar webhooks e jobs pendentes",
                "href": build_admin_action_href(
                    anchor="#filas",
                    status=status,
                    tenant=tenant,
                    page_size=safe_page_size,
                    sort_by=sort_by,
                    sort_dir=sort_dir,
                ),
            },
        ],
        "metric_cards": [
            {
                "eyebrow": "GMV hoje",
                "title": "R$ 84.320",
                "description": "Volume processado nas ultimas 24 horas em todas as escolas e parceiros.",
            },
            {
                "eyebrow": "Pedidos em risco",
                "title": "17",
                "description": "Pedidos pendentes de conciliacao, webhook ou captura de pagamento.",
            },
            {
                "eyebrow": "Sellers ativos",
                "title": "28",
                "description": "Parceiros com operacao ativa, catalogo publicado e repasse habilitado.",
            },
            {
                "eyebrow": "SLA suporte",
                "title": "93%",
                "description": "Chamados criticos respondidos dentro da janela definida para operacao.",
            },
        ],
        "alerts": [
            {
                "title": "Webhook Pagar.me com latencia",
                "detail": "Fila de pagamentos acima de 3 min para 2 tenants.",
                "tone": "error",
                "action_label": "Abrir filas",
                "action_href": build_admin_action_href(
                    anchor="#filas",
                    status=status,
                    tenant=tenant,
                    page_size=safe_page_size,
                    sort_by=sort_by,
                    sort_dir=sort_dir,
                ),
                "runbook_key": "payments-latency",
            },
            {
                "title": "Repasse aguardando aprovacao",
                "detail": "5 escolas com repasse bloqueado por divergencia cadastral.",
                "tone": "accent",
                "action_label": "Ver tenants em atencao",
                "action_href": build_admin_action_href(
                    anchor="#tenants",
                    status=status,
                    tenant=tenant,
                    page_size=safe_page_size,
                    sort_by=sort_by,
                    sort_dir=sort_dir,
                    override_status="attention",
                ),
                "runbook_key": "payout-review",
            },
            {
                "title": "Tenant com onboarding incompleto",
                "detail": "3 sellers nao finalizaram configuracao fiscal e comissoes.",
                "tone": "neutral",
                "action_label": "Revisar onboarding",
                "action_href": build_admin_action_href(
                    anchor="#tenants",
                    status=status,
                    tenant=tenant,
                    page_size=safe_page_size,
                    sort_by=sort_by,
                    sort_dir=sort_dir,
                    override_status="setup",
                ),
                "runbook_key": "onboarding-incomplete",
            },
        ],
        "queues": [
            {"name": "payment_webhooks", "jobs": "27 jobs", "latency": "1.2 min"},
            {"name": "split_reconciliation", "jobs": "8 jobs", "latency": "2.8 min"},
            {"name": "seller_payouts", "jobs": "3 jobs", "latency": "0.6 min"},
        ],
        "tenants": paginated_tenants,
        "pagination": {
            "page": safe_page,
            "page_size": safe_page_size,
            "total_items": total_items,
            "total_pages": total_pages,
            "sort_by": sort_by,
            "sort_dir": sort_dir,
        },
    }
