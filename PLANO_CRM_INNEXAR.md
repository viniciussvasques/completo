# 🎯 PLANO COMPLETO - CRM INNEXAR (USO INTERNO)

## 📋 Visão Geral

**Objetivo:** Criar um CRM customizado, modular, multilíngue e totalmente integrado ao modelo de negócio da Innexar para uso interno da empresa.

---

## 🏗️ Arquitetura do Sistema

### 1. Stack Tecnológica

#### Backend
- **Linguagem:** Python 3.11+
- **Framework:** FastAPI (API REST moderna e rápida)
- **ORM:** SQLAlchemy 2.0 (async)
- **Banco de Dados:** PostgreSQL 15+
- **Cache:** Redis (sessões, cache)
- **Fila de Tarefas:** Celery + Redis
- **Autenticação:** JWT + OAuth2
- **WebSockets:** Para notificações em tempo real

#### Frontend
- **Framework:** React 18+ ou Next.js 14+ (SSR)
- **UI Library:** Tailwind CSS + shadcn/ui (componentes modernos)
- **State Management:** Zustand ou Redux Toolkit
- **Formulários:** React Hook Form + Zod
- **Gráficos:** Recharts ou Chart.js
- **Tabelas:** TanStack Table (React Table)
- **i18n:** next-intl ou react-i18next

#### Infraestrutura
- **Containerização:** Docker + Docker Compose
- **Orquestração:** Kubernetes (futuro)
- **Reverse Proxy:** Traefik (já configurado)
- **SSL:** Let's Encrypt (via Traefik)
- **Email:** Mailcow (já configurado)
- **Monitoramento:** Prometheus + Grafana
- **Logs:** ELK Stack ou Loki

---

## 🎨 Design e UX

### Princípios de Design
1. **Minimalista e Limpo**
   - Espaço em branco adequado
   - Tipografia clara (Inter ou Poppins)
   - Cores suaves e profissionais

2. **Consistência**
   - Design system completo
   - Componentes reutilizáveis
   - Padrões de navegação claros

3. **Performance**
   - Carregamento rápido
   - Lazy loading
   - Otimização de imagens

4. **Responsividade**
   - Mobile-first
   - Tablet otimizado
   - Desktop completo

### Paleta de Cores Innexar
```css
--primary: #2563eb (Azul principal)
--primary-dark: #1e40af (Azul escuro)
--primary-light: #3b82f6 (Azul claro)
--success: #10b981 (Verde)
--warning: #f59e0b (Laranja)
--error: #ef4444 (Vermelho)
--gray-50: #f9fafb
--gray-100: #f3f4f6
--gray-200: #e5e7eb
--gray-900: #111827
```

---

## 🧩 Arquitetura Modular

### Módulos Principais

#### 1. **Core Module** (Base)
- Autenticação e autorização
- Gestão de usuários e permissões (equipe Innexar)
- Configurações gerais
- Logs e auditoria
- Ativação/desativação de módulos

#### 2. **Contacts Module** (Contatos)
- Pessoas físicas
- Empresas/Organizações
- Histórico de interações
- Tags e segmentação
- Importação/Exportação

#### 3. **Sales Module** (Vendas)
- Oportunidades
- Pipeline de vendas
- Cotações/Propostas
- Pedidos
- Faturamento
- Comissões

#### 4. **Marketing Module** (Marketing)
- Campanhas
- Email marketing
- Landing pages
- Formulários web-to-lead
- Automações
- Analytics

#### 5. **Support Module** (Suporte)
- Tickets
- Base de conhecimento
- SLA e prioridades
- Chat ao vivo
- Feedback de clientes

#### 6. **Activities Module** (Atividades)
- Tarefas
- Reuniões
- Ligações
- Emails
- Notas
- Lembretes

#### 7. **Reports & Analytics** (Relatórios)
- Dashboards customizáveis
- Relatórios pré-configurados
- Exportação (PDF, Excel, CSV)
- Gráficos interativos
- KPIs em tempo real

#### 8. **Integrations Module** (Integrações)
- APIs REST
- Webhooks
- Integração com email (Mailcow - IMAP/SMTP)
- Integração com WhatsApp Business API
- Integração com Innexar ERP
- Integração com StructurOne
- Integração com formulários do site (web-to-lead)

---

## 🌍 Multilíngue

### Idiomas Suportados
1. **Português (pt-BR)** - Principal
2. **Inglês (en-US)** - Internacional
3. **Espanhol (es-ES)** - América Latina

### Implementação
- Arquivos de tradução JSON
- Detecção automática de idioma
- Seletor de idioma no perfil
- Tradução de conteúdo dinâmico
- Formatação de datas/números por locale

---

## 🏢 Arquitetura Interna

### Acesso
- **Subdomínio:** `crm.innexar.app` ou `sales.innexar.app`
- **SSL:** Let's Encrypt via Traefik (já configurado)
- **Acesso:** Apenas usuários internos da Innexar
- **VPN/Whitelist:** Opcional para acesso externo seguro

### Módulos Ativáveis
- Módulos podem ser ativados/desativados conforme necessidade
- Configuração por perfil de usuário
- Sem limites de usuários ou contatos (uso interno)

### Segurança
- Autenticação obrigatória
- RBAC (Role-Based Access Control)
- Logs de auditoria completos
- Backup automático diário
- Compliance (LGPD, GDPR)

---

## 🔌 Integrações

### 1. **Innexar ERP** (Integração Interna)
- Sincronização bidirecional de clientes
- Sincronização de pedidos e vendas
- Sincronização de produtos/serviços
- API REST para comunicação
- Webhooks para eventos em tempo real

### 2. **StructurOne** (Integração Interna)
- Sincronização de projetos imobiliários
- Sincronização de investidores
- Sincronização financeira
- Dados de empreendimentos

### 3. **Email (Mailcow)** - Já Configurado
- Envio de emails transacionais (crm@innexar.app)
- Envio de emails comerciais (comercial@innexar.app)
- Recebimento de emails via IMAP
- Templates HTML personalizados
- Tracking de abertura/cliques
- Histórico completo de comunicação

### 4. **WhatsApp Business API** (Opcional)
- Envio de mensagens para clientes
- Recebimento de mensagens
- Chat integrado no CRM
- Notificações automáticas

### 5. **Formulários do Site Innexar**
- Web-to-lead (captura automática de leads)
- Web-to-contact (criação de contatos)
- Validação e deduplicação automática
- Atribuição automática a vendedores
- Notificações em tempo real

---

## 🗄️ Estrutura de Banco de Dados

### Schema Único
```sql
-- Tabelas principais
- users (equipe Innexar)
- contacts (pessoas/empresas - clientes e prospects)
- opportunities (oportunidades de negócio)
- activities (tasks, meetings, calls, emails)
- campaigns (campanhas de marketing)
- tickets (suporte a clientes)
- documents (documentos relacionados)
- notes (anotações)
- emails (histórico de emails)
- settings (configurações gerais)
- integrations (configurações de integrações)
```

### Relacionamentos Principais
- Contact → Opportunities (1:N)
- Contact → Activities (1:N)
- Opportunity → Activities (1:N)
- User → Activities (1:N)
- Campaign → Contacts (N:M)

---

## 🎯 Funcionalidades Principais

### Dashboard
- Visão geral de KPIs
- Gráficos de vendas
- Atividades recentes
- Oportunidades em destaque
- Tarefas pendentes
- Widgets customizáveis

### Gestão de Contatos
- CRUD completo
- Histórico de interações
- Segmentação avançada
- Importação em massa
- Deduplicação automática
- Tags e categorias

### Pipeline de Vendas
- Fases customizáveis
- Probabilidade de fechamento
- Valor estimado
- Data prevista
- Histórico de mudanças
- Relatórios de conversão

### Automações
- Workflows visuais
- Triggers e ações
- Condições e filtros
- Notificações automáticas
- Email marketing automatizado

### Relatórios
- Dashboard executivo
- Relatório de vendas
- Relatório de atividades
- Relatório de conversão
- Relatório de performance
- Exportação personalizada

---

## 🔐 Segurança

### Autenticação
- Login com email/senha
- 2FA (TOTP)
- SSO (futuro)
- OAuth2 para APIs

### Autorização
- RBAC (Role-Based Access Control)
- Permissões granulares
- Hierarquia de usuários
- Compartilhamento controlado

### Dados
- Criptografia em trânsito (HTTPS)
- Criptografia em repouso
- Backup automático
- Logs de auditoria
- LGPD/GDPR compliance

---

## 📱 Responsividade

### Breakpoints
- **Mobile:** < 768px
- **Tablet:** 768px - 1024px
- **Desktop:** > 1024px

### Adaptações
- Menu hamburger no mobile
- Tabelas com scroll horizontal
- Cards empilhados
- Formulários otimizados
- Touch-friendly

---

## 🚀 Performance

### Otimizações
- Lazy loading de módulos
- Code splitting
- Cache de API (Redis)
- CDN para assets estáticos
- Compressão gzip/brotli
- Otimização de imagens
- Paginação eficiente
- Índices de banco otimizados

### Métricas Alvo
- First Contentful Paint: < 1.5s
- Time to Interactive: < 3s
- API Response Time: < 200ms
- Uptime: 99.9%

---

## 📦 Estrutura do Projeto

```
innexar-crm/
├── backend/
│   ├── app/
│   │   ├── core/          # Módulo base
│   │   ├── contacts/      # Módulo contatos
│   │   ├── sales/         # Módulo vendas
│   │   ├── marketing/     # Módulo marketing
│   │   ├── support/      # Módulo suporte
│   │   ├── activities/    # Módulo atividades
│   │   ├── reports/       # Módulo relatórios
│   │   └── integrations/ # Módulo integrações
│   ├── alembic/           # Migrations
│   ├── tests/             # Testes
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/           # Next.js app router
│   │   ├── components/    # Componentes React
│   │   ├── lib/           # Utilitários
│   │   ├── hooks/         # Custom hooks
│   │   ├── store/         # State management
│   │   └── locales/       # Traduções
│   └── package.json
├── docker/
│   ├── Dockerfile.backend
│   ├── Dockerfile.frontend
│   └── docker-compose.yml
├── nginx/                 # Configuração Nginx (se necessário)
├── scripts/               # Scripts de deploy
└── docs/                  # Documentação
```

---

## 🔄 Fluxos Principais

### 1. Onboarding de Novo Usuário (Equipe)
1. Admin cria usuário no sistema
2. Define permissões e módulos acessíveis
3. Envia credenciais por email (Mailcow)
4. Usuário faz primeiro login
5. Configura perfil e preferências

### 2. Captura de Lead
1. Lead preenche formulário no site
2. Sistema valida e deduplica
3. Cria contato automaticamente
4. Atribui ao vendedor responsável
5. Envia notificação
6. Inicia automação de follow-up

### 3. Conversão de Lead
1. Vendedor qualifica lead
2. Cria oportunidade
3. Adiciona ao pipeline
4. Registra atividades
5. Envia propostas
6. Fecha negócio
7. Gera pedido/fatura

---

## 📈 Roadmap de Desenvolvimento

### Fase 1: MVP (2-3 meses)
- ✅ Core module (auth, users, permissões)
- ✅ Contacts module
- ✅ Activities module (básico)
- ✅ Dashboard básico
- ✅ Frontend básico
- ✅ Integração básica com Mailcow

### Fase 2: Vendas (1-2 meses)
- ✅ Sales module completo
- ✅ Pipeline de vendas
- ✅ Relatórios de vendas
- ✅ Integração completa com email (Mailcow)
- ✅ Integração com formulários do site

### Fase 3: Marketing (1-2 meses)
- ✅ Marketing module
- ✅ Campanhas de email
- ✅ Web-to-lead
- ✅ Automações básicas

### Fase 4: Suporte (1 mês)
- ✅ Support module
- ✅ Tickets
- ✅ Base de conhecimento

### Fase 5: Avançado (2-3 meses)
- ✅ Relatórios avançados
- ✅ Automações complexas
- ✅ Integrações completas (ERP, StructurOne)
- ✅ Mobile app (opcional)
- ✅ WhatsApp Business API (opcional)

---

## 🧪 Testes

### Estratégia
- **Unit Tests:** Backend (pytest) e Frontend (Jest)
- **Integration Tests:** APIs e fluxos completos
- **E2E Tests:** Playwright ou Cypress
- **Performance Tests:** Load testing com Locust
- **Security Tests:** OWASP Top 10

### Cobertura Alvo
- Backend: > 80%
- Frontend: > 70%
- E2E: Fluxos críticos

---

## 📚 Documentação

### Tipos de Documentação
1. **API Documentation:** OpenAPI/Swagger
2. **User Guide:** Manual do usuário
3. **Developer Guide:** Guia para desenvolvedores
4. **Architecture Docs:** Documentação técnica
5. **Deployment Guide:** Guia de deploy

---

## 🎯 Diferenciais

### 1. **Totalmente Customizável**
- Branding por cliente
- Campos customizados
- Workflows personalizados
- Dashboards customizáveis

### 2. **Integração Nativa com Ecossistema Innexar**
- Innexar ERP (sincronização bidirecional)
- StructurOne (projetos e investidores)
- Email (Mailcow - já configurado)
- Formulários do site (web-to-lead automático)

### 3. **Arquitetura Escalável**
- Performance otimizada
- Cache distribuído (Redis)
- Preparado para crescimento

### 4. **Moderno e Rápido**
- Stack atual
- Performance otimizada
- UX excepcional

---

## 💼 Uso Interno

### Usuários
- Equipe de vendas
- Equipe de marketing
- Equipe de suporte
- Administradores
- Gestores

### Módulos por Necessidade
- Ativação/desativação conforme demanda
- Sem custos adicionais (uso interno)
- Customizações conforme necessário

---

## 🚦 Próximos Passos

### 1. Validação do Plano
- ✅ Revisar com stakeholders
- ✅ Ajustar conforme feedback
- ✅ Priorizar funcionalidades

### 2. Setup Inicial
- ✅ Criar estrutura do projeto
- ✅ Configurar ambiente de desenvolvimento
- ✅ Setup Docker
- ✅ Configurar Traefik (subdomínio crm.innexar.app)
- ✅ Configurar CI/CD

### 3. Desenvolvimento
- ✅ Começar pelo Core module
- ✅ Implementar autenticação e permissões
- ✅ Criar frontend base (design moderno e profissional)
- ✅ Desenvolver módulos progressivamente
- ✅ Integrar com Mailcow (email)
- ✅ Integrar com formulários do site

---

## ⚠️ Considerações Importantes

### Escalabilidade
- Arquitetura preparada para crescimento
- Cache distribuído
- Load balancing
- Database sharding (futuro)

### Manutenibilidade
- Código limpo e documentado
- Padrões consistentes
- Testes automatizados
- CI/CD completo

### Segurança
- Segurança desde o início
- Auditorias regulares
- Compliance automático
- Backup e disaster recovery

---

**Status:** 📋 PLANO COMPLETO - CRM INTERNO INNEXAR - Aguardando aprovação para iniciar desenvolvimento

**Última atualização:** 2025-12-08

**Nota:** Este CRM é para uso interno da Innexar, não será comercializado. Focado em integrar com o ecossistema Innexar (ERP, StructurOne, Mailcow, site).

