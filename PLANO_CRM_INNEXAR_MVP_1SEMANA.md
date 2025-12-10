# 🚀 CRM INNEXAR - MVP 1 SEMANA
## Foco: Vendedores e Monitoramento

---

## 🎯 Objetivo

Criar um CRM funcional em **7 dias** focado em:
1. **Atender vendedores** - Ferramentas essenciais para vendas
2. **Monitoramento** - Dashboard para gestores acompanharem equipe

---

## 📋 Escopo Mínimo (MVP)

### ✅ O Que Vai Ter (Essencial)

#### Para Vendedores:
- ✅ **Contatos** - Cadastro de clientes/prospects
- ✅ **Oportunidades** - Pipeline simples de vendas
- ✅ **Atividades** - Tarefas, ligações, reuniões, notas
- ✅ **Dashboard pessoal** - Visão do próprio desempenho

#### Para Gestores/Admin:
- ✅ **Dashboard de monitoramento** - Visão geral da equipe
- ✅ **Relatórios básicos** - Vendas por vendedor, conversão
- ✅ **Gestão de usuários** - Adicionar/editar vendedores
- ✅ **Visualização de atividades** - Ver o que cada vendedor está fazendo

### ❌ O Que NÃO Vai Ter (Fase 2+)
- Marketing (campanhas, email marketing)
- Suporte (tickets)
- Automações complexas
- Relatórios avançados
- Integrações complexas (só básicas)

---

## 🏗️ Stack Simplificada (Desenvolvimento Rápido)

### Backend
- **Framework:** FastAPI (rápido de desenvolver)
- **ORM:** SQLAlchemy (async)
- **Banco:** PostgreSQL 15
- **Auth:** JWT simples
- **Cache:** Redis (opcional, só se necessário)

### Frontend
- **Framework:** Next.js 14 (App Router) - SSR rápido
- **UI:** Tailwind CSS + shadcn/ui (componentes prontos)
- **Forms:** React Hook Form + Zod
- **Tables:** TanStack Table
- **Charts:** Recharts (gráficos simples)

### Infraestrutura
- **Docker Compose** - Tudo containerizado
- **Traefik** - Já configurado (crm.innexar.app)
- **Mailcow** - Já configurado (emails)

---

## 📦 Módulos MVP (7 dias)

### Dia 1-2: Core + Auth
- [x] Setup projeto (backend + frontend)
- [x] Docker Compose
- [x] Banco de dados (PostgreSQL)
- [x] Autenticação (login/logout)
- [x] Gestão de usuários básica
- [x] Permissões (Admin, Vendedor)

### Dia 3-4: Contatos + Oportunidades
- [x] CRUD de Contatos
- [x] CRUD de Oportunidades
- [x] Pipeline simples (3-5 estágios)
- [x] Relacionamento Contato → Oportunidade
- [x] Listagens com filtros básicos

### Dia 5: Atividades
- [x] CRUD de Atividades (Tarefas, Ligações, Reuniões, Notas)
- [x] Relacionamento com Contatos/Oportunidades
- [x] Lembretes básicos
- [x] Histórico de atividades

### Dia 6: Dashboards
- [x] Dashboard Vendedor (próprias oportunidades, atividades pendentes)
- [x] Dashboard Admin (visão geral equipe, KPIs básicos)
- [x] Gráficos simples (vendas, conversão, atividades)

### Dia 7: Integrações + Polimento
- [x] Web-to-lead (formulários do site)
- [x] Email básico (Mailcow - envio)
- [x] Ajustes finais
- [x] Testes básicos
- [x] Deploy

---

## 🗄️ Estrutura de Banco (Simplificada)

```sql
-- Usuários
users
  - id, email, name, password_hash, role (admin/vendedor), created_at

-- Contatos
contacts
  - id, name, email, phone, company, status, owner_id (vendedor), created_at

-- Oportunidades
opportunities
  - id, name, contact_id, value, stage, probability, expected_close_date, owner_id, created_at

-- Atividades
activities
  - id, type (task/call/meeting/note), subject, description, due_date, contact_id, opportunity_id, owner_id, status, created_at
```

---

## 🎨 Interface (Design Minimalista)

### Cores Innexar
- Primary: #2563eb
- Success: #10b981
- Warning: #f59e0b
- Error: #ef4444
- Gray: #f9fafb, #e5e7eb, #111827

### Layout
- **Header:** Logo Innexar + Menu + Perfil
- **Sidebar:** Navegação (Dashboard, Contatos, Oportunidades, Atividades)
- **Content:** Área principal (tabelas, formulários, dashboards)

### Componentes Principais
- Cards simples e limpos
- Tabelas responsivas
- Formulários inline
- Modais para ações rápidas
- Gráficos de linha/barra simples

---

## 📊 Funcionalidades Detalhadas

### 1. Contatos
- Lista com busca/filtro
- Formulário de criação/edição
- Visualização detalhada
- Histórico de interações
- Relacionamento com oportunidades

### 2. Oportunidades
- Pipeline visual (drag & drop simples)
- Formulário completo
- Valor, probabilidade, data prevista
- Atribuição a vendedor
- Histórico de mudanças

### 3. Atividades
- Criar tarefa/ligação/reunião/nota
- Associar a contato/oportunidade
- Data/hora
- Status (pendente/concluída)
- Lista de atividades pendentes

### 4. Dashboard Vendedor
- Minhas oportunidades (por estágio)
- Atividades pendentes hoje
- Próximas atividades
- Gráfico de vendas (últimos 30 dias)
- Total de contatos

### 5. Dashboard Admin
- Total de oportunidades (por estágio)
- Vendas por vendedor (gráfico)
- Atividades da equipe (últimas 24h)
- Conversão geral
- Top vendedores
- Oportunidades em destaque

---

## 🔌 Integrações Básicas

### 1. Web-to-Lead (Formulários do Site)
- Endpoint POST `/api/webhooks/lead`
- Recebe dados do formulário
- Cria contato automaticamente
- Atribui a vendedor (rotação ou aleatório)
- Envia notificação

### 2. Email (Mailcow)
- Envio de emails transacionais
- Templates básicos
- Histórico de emails enviados

---

## 🚀 Estrutura do Projeto

```
innexar-crm/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app
│   │   ├── core/
│   │   │   ├── auth.py          # JWT, login
│   │   │   ├── database.py      # DB connection
│   │   │   └── config.py        # Configurações
│   │   ├── models/              # SQLAlchemy models
│   │   ├── schemas/             # Pydantic schemas
│   │   ├── api/
│   │   │   ├── auth.py          # /api/auth/*
│   │   │   ├── contacts.py      # /api/contacts/*
│   │   │   ├── opportunities.py # /api/opportunities/*
│   │   │   ├── activities.py    # /api/activities/*
│   │   │   ├── dashboard.py     # /api/dashboard/*
│   │   │   └── webhooks.py      # /api/webhooks/*
│   │   └── utils/
│   ├── alembic/                 # Migrations
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── app/                 # Next.js App Router
│   │   │   ├── (auth)/
│   │   │   │   └── login/
│   │   │   ├── (dashboard)/
│   │   │   │   ├── dashboard/
│   │   │   │   ├── contacts/
│   │   │   │   ├── opportunities/
│   │   │   │   └── activities/
│   │   │   └── layout.tsx
│   │   ├── components/         # Componentes React
│   │   ├── lib/                # Utilitários
│   │   └── hooks/              # Custom hooks
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## 📅 Cronograma Detalhado (7 dias)

### **Dia 1: Setup + Auth**
**Manhã:**
- [ ] Criar estrutura do projeto
- [ ] Setup Docker Compose (PostgreSQL, Redis, Backend, Frontend)
- [ ] Configurar Traefik (crm.innexar.app)
- [ ] Setup banco de dados

**Tarde:**
- [ ] Modelos: User, Contact, Opportunity, Activity
- [ ] Migrations Alembic
- [ ] API Auth (login, register, JWT)
- [ ] Frontend: Página de login

### **Dia 2: Core + Usuários**
**Manhã:**
- [ ] Sistema de permissões (Admin/Vendedor)
- [ ] API de usuários (CRUD)
- [ ] Frontend: Gestão de usuários (admin)

**Tarde:**
- [ ] Layout principal (Header, Sidebar)
- [ ] Navegação
- [ ] Proteção de rotas
- [ ] Perfil do usuário

### **Dia 3: Contatos**
**Manhã:**
- [ ] API Contatos (CRUD completo)
- [ ] Busca e filtros
- [ ] Validações

**Tarde:**
- [ ] Frontend: Lista de contatos
- [ ] Frontend: Formulário criar/editar
- [ ] Frontend: Visualização detalhada
- [ ] Testes básicos

### **Dia 4: Oportunidades**
**Manhã:**
- [ ] API Oportunidades (CRUD completo)
- [ ] Pipeline (estágios)
- [ ] Relacionamento com contatos

**Tarde:**
- [ ] Frontend: Lista de oportunidades
- [ ] Frontend: Pipeline visual (drag & drop simples)
- [ ] Frontend: Formulário criar/editar
- [ ] Filtros por vendedor/estágio

### **Dia 5: Atividades**
**Manhã:**
- [ ] API Atividades (CRUD completo)
- [ ] Tipos: Tarefa, Ligação, Reunião, Nota
- [ ] Relacionamentos

**Tarde:**
- [ ] Frontend: Lista de atividades
- [ ] Frontend: Formulário criar/editar
- [ ] Frontend: Atividades pendentes
- [ ] Calendário básico (opcional)

### **Dia 6: Dashboards**
**Manhã:**
- [ ] API Dashboard Vendedor (KPIs, dados)
- [ ] API Dashboard Admin (equipe, estatísticas)

**Tarde:**
- [ ] Frontend: Dashboard Vendedor
- [ ] Frontend: Dashboard Admin
- [ ] Gráficos (Recharts)
- [ ] Cards de resumo

### **Dia 7: Integrações + Deploy**
**Manhã:**
- [ ] Webhook web-to-lead
- [ ] Integração email (Mailcow) básica
- [ ] Testes finais

**Tarde:**
- [ ] Ajustes de UI/UX
- [ ] Correções de bugs
- [ ] Deploy produção
- [ ] Documentação básica

---

## 🎯 KPIs de Monitoramento (Dashboard Admin)

### Métricas Principais
1. **Total de Oportunidades** (por estágio)
2. **Valor Total em Pipeline**
3. **Conversão** (oportunidades fechadas / total)
4. **Atividades por Vendedor** (últimos 7 dias)
5. **Top Vendedores** (por valor/vendas)
6. **Oportunidades em Risco** (sem atividade há X dias)

### Gráficos
- Vendas por vendedor (barra)
- Pipeline por estágio (pie/barra)
- Atividades ao longo do tempo (linha)
- Conversão por vendedor (barra)

---

## 🔐 Permissões

### Admin
- Ver tudo (todos os vendedores)
- Criar/editar/remover usuários
- Ver dashboard completo
- Acessar relatórios
- Configurações gerais

### Vendedor
- Ver apenas próprios contatos/oportunidades
- Criar/editar próprios registros
- Ver próprio dashboard
- Não acessa gestão de usuários

---

## 📱 Responsividade Básica

- Desktop: Layout completo
- Tablet: Sidebar colapsável
- Mobile: Menu hamburger, cards empilhados

---

## 🚀 Deploy

### Docker Compose
```yaml
services:
  postgres:
    image: postgres:15
  redis:
    image: redis:7
  backend:
    build: ./backend
  frontend:
    build: ./frontend
```

### Traefik
- Rota: `crm.innexar.app`
- SSL: Let's Encrypt automático

---

## ✅ Checklist Final (Dia 7)

### Funcionalidades
- [ ] Login/Logout funcionando
- [ ] Gestão de usuários (admin)
- [ ] CRUD Contatos
- [ ] CRUD Oportunidades
- [ ] Pipeline visual
- [ ] CRUD Atividades
- [ ] Dashboard Vendedor
- [ ] Dashboard Admin
- [ ] Web-to-lead funcionando
- [ ] Email básico funcionando

### Qualidade
- [ ] Sem erros críticos
- [ ] Interface responsiva
- [ ] Performance aceitável
- [ ] Deploy funcionando

---

## 🎨 Design System Mínimo

### Componentes Essenciais
- Button (primary, secondary, danger)
- Input (text, email, phone, date)
- Select/Dropdown
- Table (com paginação)
- Card
- Modal
- Badge (status)
- Chart (line, bar, pie)

### Cores
```css
--primary: #2563eb
--primary-dark: #1e40af
--success: #10b981
--warning: #f59e0b
--error: #ef4444
--gray-50: #f9fafb
--gray-200: #e5e7eb
--gray-900: #111827
```

---

## 📝 Notas Importantes

1. **Foco Total:** Vendedores e Monitoramento
2. **Simplicidade:** Funcionalidades essenciais apenas
3. **Velocidade:** Desenvolvimento rápido, otimizações depois
4. **Escalabilidade:** Código limpo, mas MVP primeiro

---

## 🚦 Próximos Passos (Após MVP)

### Fase 2 (Semana 2-3)
- Marketing (campanhas, email marketing)
- Relatórios avançados
- Automações básicas
- Integração completa com ERP

### Fase 3 (Mês 2)
- Suporte (tickets)
- Mobile app
- Integrações avançadas
- Automações complexas

---

**Status:** 🚀 PRONTO PARA DESENVOLVIMENTO - MVP 7 DIAS

**Foco:** Vendedores + Monitoramento

**Última atualização:** 2025-12-08

