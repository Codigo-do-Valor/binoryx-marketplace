# 🛍️ binoryx-marketplace

**B2B2C Marketplace Platform** - Plataforma de marketplace com suporte a múltiplos vendedores (escolas), compradores (responsáveis), e split de pagamentos automatizado.

## 📊 Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| **Backend** | FastAPI | 0.115.0 |
| **Frontend** | Next.js + React | 15 + 19 |
| **Database** | PostgreSQL | 15 |
| **Cache/Queue** | Redis + Celery | 7 + 5.3.6 |
| **CI/CD** | GitHub Actions | - |
| **Infra** | Docker Compose | 3.8 |

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.11+
- Node.js 18+
- Make

### Setup (2 minutos)

```bash
# Clone e entre no diretório
cd binoryx-marketplace

# Setup local (instala deps + configs)
make setup

# Inicia serviços
make up

# (Em outro terminal) Execute migrações
make migrate
```

**Resultado:**
- ✅ API: http://localhost:8000
- ✅ Docs: http://localhost:8000/docs (Swagger)
- ✅ Web: http://localhost:3000
- ✅ DB: PostgreSQL @ localhost:5432
- ✅ Cache: Redis @ localhost:6379

## 📂 Project Structure

```
binoryx-marketplace/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app
│   │   ├── core/
│   │   │   ├── config.py        # Settings
│   │   │   ├── security.py      # JWT, auth
│   │   │   └── exceptions.py    # Error handling
│   │   ├── api/
│   │   │   ├── v1/
│   │   │   │   ├── auth.py      # Login, refresh
│   │   │   │   ├── users.py     # User management
│   │   │   │   ├── products.py  # Catalog
│   │   │   │   ├── orders.py    # Orders
│   │   │   │   └── payments.py  # Payouts
│   │   ├── models/
│   │   │   ├── user.py          # User model
│   │   │   ├── product.py       # Product/catalog
│   │   │   ├── order.py         # Order + items
│   │   │   └── payment.py       # Payment + split
│   │   ├── schemas/
│   │   │   ├── user.py
│   │   │   ├── product.py
│   │   │   └── order.py
│   │   ├── services/
│   │   │   ├── auth_service.py
│   │   │   ├── order_service.py
│   │   │   └── payment_service.py
│   │   ├── integrations/
│   │   │   └── payments/
│   │   │       ├── adapter.py   # Payment gateway interface
│   │   │       ├── pagarme.py   # Pagar.me implementation
│   │   │       └── stub.py      # Stub (testing)
│   │   ├── workers/
│   │   │   └── tasks.py         # Celery tasks
│   │   └── db/
│   │       └── database.py      # SQLAlchemy setup
│   ├── alembic/
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/            # Migrations
│   ├── tests/
│   │   ├── test_auth.py
│   │   ├── test_orders.py
│   │   └── conftest.py
│   ├── Dockerfile
│   ├── requirements.txt
│   └── .dockerignore
├── frontend/
│   ├── src/
│   │   ├── app/                 # Next.js app router
│   │   ├── components/          # React components
│   │   ├── lib/                 # Utils, API client
│   │   └── styles/              # Tailwind CSS
│   ├── package.json
│   ├── next.config.js
│   ├── Dockerfile
│   └── .dockerignore
├── infra/
│   ├── k8s/                     # Kubernetes manifests (Phase 2)
│   └── terraform/               # IaC scripts (Phase 2)
├── .github/
│   ├── workflows/
│   │   ├── ci.yml               # Tests + lint
│   │   └── deploy.yml           # Deploy to prod
│   ├── CODEOWNERS
│   └── pull_request_template.md
├── docker-compose.yml
├── Makefile
├── .env.example
├── .gitignore
└── README.md
```

## 🛠️ Development

### Backend

```bash
# Start API server (with hot reload)
make api-dev

# Run tests
make test

# Check code quality
make lint

# Format code
make format

# Database migrations
make migrate
```

### Frontend

```bash
# Start Next.js dev server
make web-dev

# Build for production
cd frontend && npm run build

# Static export
cd frontend && npm run export
```

## 🔑 Key Features

### MVP (Ready to implement)
- ✅ **Multi-tenant Isolation** - By school_id
- ✅ **Authentication** - JWT with refresh token
- ✅ **Product Catalog** - Browse and search
- ✅ **Shopping Cart** - Add/remove items
- ✅ **Checkout** - Order creation
- ✅ **Payment Gateway** - Pagar.me integration + split
- ✅ **Order Management** - Create, update, cancel
- ✅ **Webhooks** - Payment status callbacks
- ✅ **API Documentation** - Auto-generated (Swagger)

### Phase 2+ (Planned)
- 🔄 Supplier Portal (commission tracking)
- 🔄 Subscriptions (recurring billing)
- 🔄 Performance Dashboards
- 🔄 Kubernetes deployment
- 🔄 Advanced analytics

## 📚 API Documentation

Once running, open: **http://localhost:8000/docs**

Interactive Swagger UI with full endpoint documentation, request/response examples, and try-it-out functionality.

## 🔐 Security

- JWT authentication with RS256 (production)
- Rate limiting on auth endpoints
- CORS configured (see `.env.example`)
- SQL injection prevention (SQLAlchemy parameterization)
- Secrets management via environment variables
- Password hashing with bcrypt

## 🐳 Docker

```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down

# Remove data
docker-compose down -v
```

## 📊 Database

**PostgreSQL 15** with Alembic migrations.

```bash
# Create migration
cd backend && alembic revision --autogenerate -m "Add new table"

# Apply migrations
make migrate

# Rollback
cd backend && alembic downgrade -1
```

## ✅ Testing

```bash
cd backend && pytest tests/ -v --cov=app
```

Generates HTML coverage report: `htmlcov/index.html`

## 🚀 Deployment

### Local (Docker Compose)
```bash
make up
```

### Production (Phase 2)
- Kubernetes manifests in `infra/k8s/`
- Terraform configuration in `infra/terraform/`
- GitHub Actions workflows in `.github/workflows/`

See `DEPLOYMENT.md` (roadmap docs) for details.

## 🤝 Contributing

1. Create feature branch: `git checkout -b feat/my-feature`
2. Format code: `make format`
3. Run tests: `make test`
4. Submit PR (see `.github/pull_request_template.md`)

## 📝 License

Proprietary - Código do Valor / BINORYX

## 👥 Team

- **Backend Lead:** TBD
- **Frontend Lead:** TBD
- **DevOps Lead:** TBD
- **Product Owner:** TBD

## 📞 Support

- Docs: See `/docs/marketplace/` in binoryx-portal
- Issues: GitHub Issues
- Slack: #marketplace-dev

---

**Ready to build?** 🚀

```bash
make setup && make up
```
