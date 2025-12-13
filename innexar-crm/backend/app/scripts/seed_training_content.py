"""
Script para popular o banco de dados com o conteúdo inicial do curso de capacitação.
Execute: python -m app.scripts.seed_training_content
"""
import asyncio
from sqlalchemy import select
from app.core.database import AsyncSessionLocal
from app.models.training_content import TrainingSection

# Conteúdo inicial das seções
TRAINING_SECTIONS = [
    {
        "title": "Visão Geral",
        "slug": "overview",
        "icon": "📊",
        "order": 1,
        "content": """<div class="prose max-w-none">
            <div class="bg-blue-50 border-l-4 border-blue-500 p-4 mb-6 rounded">
                <p class="text-lg font-semibold text-blue-900 mb-2">O que é a Innexar?</p>
                <p class="text-gray-700">
                    A Innexar é um <strong>estúdio digital full-stack</strong> que transforma operações 
                    complexas em produtos digitais que convertem. Criamos sites, aplicações web, sistemas 
                    corporativos e soluções personalizadas ponta a ponta com times seniores de estratégia, design, engenharia, QA e dados.
                </p>
            </div>

            <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
                <div class="bg-gradient-to-br from-blue-50 to-blue-100 p-6 rounded-lg">
                    <div class="text-3xl font-bold text-blue-600 mb-2">120+</div>
                    <div class="text-gray-700">Lançamentos Digitais</div>
                </div>
                <div class="bg-gradient-to-br from-green-50 to-green-100 p-6 rounded-lg">
                    <div class="text-3xl font-bold text-green-600 mb-2">45%</div>
                    <div class="text-gray-700">Aumento Médio de Conversão</div>
                </div>
                <div class="bg-gradient-to-br from-purple-50 to-purple-100 p-6 rounded-lg">
                    <div class="text-3xl font-bold text-purple-600 mb-2">6x</div>
                    <div class="text-gray-700">Mais Velocidade em Releases</div>
                </div>
            </div>

            <h3 class="text-2xl font-semibold mt-8 mb-4">Nossa Atuação</h3>
            <ul class="list-disc list-inside space-y-2 text-gray-700 mb-6">
                <li><strong>Brasil:</strong> Mercado principal com foco em PMEs e empresas médias</li>
                <li><strong>Estados Unidos:</strong> Expansão para mercado internacional</li>
                <li><strong>América Latina:</strong> Presença em países como México, Colômbia, Argentina</li>
            </ul>

            <h3 class="text-2xl font-semibold mt-8 mb-4">Nossa Diferenciação</h3>
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div class="border-l-4 border-blue-500 pl-4">
                    <h4 class="font-semibold text-gray-900">Time Sênior</h4>
                    <p class="text-gray-600">Equipes experientes em todas as áreas</p>
                </div>
                <div class="border-l-4 border-green-500 pl-4">
                    <h4 class="font-semibold text-gray-900">Entrega Rápida</h4>
                    <p class="text-gray-600">Releases incrementais a cada 2 semanas</p>
                </div>
                <div class="border-l-4 border-purple-500 pl-4">
                    <h4 class="font-semibold text-gray-900">Foco em Conversão</h4>
                    <p class="text-gray-600">Tudo pensado para gerar resultados</p>
                </div>
                <div class="border-l-4 border-orange-500 pl-4">
                    <h4 class="font-semibold text-gray-900">Suporte 24/7</h4>
                    <p class="text-gray-600">Suporte bilíngue com SLAs definidos</p>
                </div>
            </div>
        </div>""",
        "section_metadata": {
            "estimated_time_minutes": 15,
            "difficulty": "beginner"
        }
    },
    {
        "title": "Modelo de Negócio",
        "slug": "business-model",
        "icon": "💼",
        "order": 2,
        "content": """<div class="prose max-w-none">
            <div class="bg-gradient-to-r from-blue-50 to-purple-50 p-6 rounded-lg mb-6">
                <h3 class="text-xl font-semibold mb-4">Como Funcionamos</h3>
                <p class="text-gray-700 mb-4">
                    A Innexar opera como um <strong>estúdio digital full-stack</strong>, oferecendo 
                    desenvolvimento de soluções personalizadas sob medida para cada cliente.
                </p>
            </div>

            <div class="space-y-6">
                <div class="border-l-4 border-blue-500 pl-6">
                    <h3 class="text-xl font-semibold mb-3">1. Desenvolvimento Customizado</h3>
                    <p class="text-gray-700 mb-3">
                        Desenvolvemos produtos digitais totalmente personalizados para nossos clientes:
                    </p>
                    <ul class="list-disc list-inside space-y-2 text-gray-700">
                        <li><strong>Sites e Landing Pages:</strong> Focados em conversão e performance</li>
                        <li><strong>Aplicações Web:</strong> Sistemas corporativos, dashboards, plataformas</li>
                        <li><strong>Aplicativos Móveis:</strong> iOS, Android e PWA</li>
                        <li><strong>E-commerce:</strong> Plataformas completas de vendas online</li>
                        <li><strong>Automações:</strong> Integrações e sistemas que otimizam processos</li>
                        <li><strong>Valor:</strong> Variável conforme escopo (R$ 15k - R$ 500k+)</li>
                    </ul>
                </div>

                <div class="border-l-4 border-green-500 pl-6">
                    <h3 class="text-xl font-semibold mb-3">2. Modelo de Contratação</h3>
                    <ul class="list-disc list-inside space-y-2 text-gray-700">
                        <li><strong>Projeto único:</strong> Desenvolvimento completo com entrega final</li>
                        <li><strong>Retainer mensal:</strong> Suporte contínuo e evolução do produto</li>
                        <li><strong>Entrega incremental:</strong> Releases a cada 2 semanas</li>
                        <li><strong>Flexibilidade:</strong> Adaptamos o modelo ao que o cliente precisa</li>
                    </ul>
                </div>

                <div class="border-l-4 border-purple-500 pl-6">
                    <h3 class="text-xl font-semibold mb-3">3. Metodologia de Trabalho</h3>
                    <ul class="list-disc list-inside space-y-2 text-gray-700">
                        <li><strong>Squads dedicados:</strong> Time completo por projeto</li>
                        <li><strong>Co-criação:</strong> Trabalhamos junto com o cliente</li>
                        <li><strong>Agilidade:</strong> Metodologia ágil com entregas frequentes</li>
                        <li><strong>Qualidade:</strong> QA, segurança e documentação incluídos</li>
                        <li><strong>Suporte:</strong> Acompanhamento pós-entrega e evolução contínua</li>
                    </ul>
                </div>
            </div>

            <div class="mt-8 bg-yellow-50 border-l-4 border-yellow-400 p-4 rounded">
                <p class="text-yellow-800">
                    <strong>💡 Dica de Vendas:</strong> Destaque que cada solução é desenvolvida especificamente 
                    para as necessidades do cliente, garantindo que o produto final seja exatamente o que ele precisa, 
                    sem funcionalidades desnecessárias.
                </p>
            </div>
        </div>""",
        "section_metadata": {
            "estimated_time_minutes": 20,
            "difficulty": "beginner"
        }
    },
    {
        "title": "Possíveis Clientes",
        "slug": "clients",
        "icon": "👥",
        "order": 3,
        "content": """<div class="prose max-w-none">
            <div class="bg-blue-50 border-l-4 border-blue-500 p-4 mb-6 rounded">
                <p class="text-gray-700">
                    Identificar o perfil ideal de cliente é fundamental para o sucesso nas vendas. 
                    Abaixo estão os principais perfis que se beneficiam dos nossos serviços.
                </p>
            </div>

            <div class="space-y-6">
                <div class="bg-white border-2 border-blue-200 rounded-lg p-6">
                    <h3 class="text-xl font-semibold mb-3 flex items-center gap-2">
                        <span class="text-2xl">🏢</span>
                        Pequenas e Médias Empresas (PMEs)
                    </h3>
                    <ul class="list-disc list-inside space-y-2 text-gray-700 mb-4">
                        <li><strong>Perfil:</strong> Empresas com 10-200 funcionários</li>
                        <li><strong>Necessidade:</strong> Digitalização, automação de processos e sistemas customizados</li>
                        <li><strong>Produto ideal:</strong> Desenvolvimento de sistema corporativo ou plataforma web</li>
                        <li><strong>Orçamento:</strong> R$ 30k - R$ 200k</li>
                    </ul>
                    <div class="bg-blue-50 p-3 rounded">
                        <p class="text-sm text-blue-800">
                            <strong>Como abordar:</strong> Foque em economia de tempo, redução de erros, 
                            crescimento escalável e solução personalizada para suas necessidades específicas.
                        </p>
                    </div>
                </div>

                <div class="bg-white border-2 border-green-200 rounded-lg p-6">
                    <h3 class="text-xl font-semibold mb-3 flex items-center gap-2">
                        <span class="text-2xl">🏗️</span>
                        Construtoras e Incorporadoras
                    </h3>
                    <ul class="list-disc list-inside space-y-2 text-gray-700 mb-4">
                        <li><strong>Perfil:</strong> Empresas do setor imobiliário, construtoras e incorporadoras</li>
                        <li><strong>Necessidade:</strong> Sistema customizado para gestão de obras, vendas e investidores</li>
                        <li><strong>Produto ideal:</strong> Desenvolvimento de plataforma específica para o setor</li>
                        <li><strong>Orçamento:</strong> R$ 80k - R$ 300k</li>
                    </ul>
                    <div class="bg-green-50 p-3 rounded">
                        <p class="text-sm text-green-800">
                            <strong>Como abordar:</strong> Destaque que criaremos um sistema totalmente personalizado 
                            para gestão de múltiplos empreendimentos, controle de investidores e relatórios financeiros 
                            específicos do setor.
                        </p>
                    </div>
                </div>

                <div class="bg-white border-2 border-purple-200 rounded-lg p-6">
                    <h3 class="text-xl font-semibold mb-3 flex items-center gap-2">
                        <span class="text-2xl">🚀</span>
                        Startups e Empresas em Crescimento
                    </h3>
                    <ul class="list-disc list-inside space-y-2 text-gray-700 mb-4">
                        <li><strong>Perfil:</strong> Empresas em fase de expansão</li>
                        <li><strong>Necessidade:</strong> Plataforma digital customizada para escalar</li>
                        <li><strong>Produto ideal:</strong> Desenvolvimento de plataforma web ou app mobile</li>
                        <li><strong>Orçamento:</strong> R$ 50k - R$ 500k+</li>
                    </ul>
                    <div class="bg-purple-50 p-3 rounded">
                        <p class="text-sm text-purple-800">
                            <strong>Como abordar:</strong> Enfatize velocidade de entrega, escalabilidade 
                            e foco em conversão.
                        </p>
                    </div>
                </div>
            </div>

            <div class="mt-8 bg-green-50 border-l-4 border-green-400 p-4 rounded">
                <p class="text-green-800">
                    <strong>✅ Checklist de Qualificação:</strong>
                </p>
                <ul class="list-disc list-inside space-y-1 text-green-700 mt-2">
                    <li>Empresa tem orçamento definido para tecnologia?</li>
                    <li>Há necessidade real de digitalização/automação?</li>
                    <li>Decisor tem autoridade para aprovar investimento?</li>
                    <li>Empresa está em crescimento ou planejando crescer?</li>
                    <li>Há dor clara que podemos resolver?</li>
                </ul>
            </div>
        </div>""",
        "section_metadata": {
            "estimated_time_minutes": 25,
            "difficulty": "intermediate"
        }
    },
    {
        "title": "Tecnologias",
        "slug": "technologies",
        "icon": "⚙️",
        "order": 4,
        "content": """<div class="prose max-w-none">
            <div class="bg-blue-50 border-l-4 border-blue-500 p-4 mb-6 rounded">
                <p class="text-gray-700">
                    Conhecer as tecnologias que utilizamos ajuda a comunicar nossa capacidade técnica 
                    e diferenciação no mercado.
                </p>
            </div>

            <div class="space-y-6">
                <div>
                    <h3 class="text-xl font-semibold mb-4 flex items-center gap-2">
                        <span>💻</span> Frontend & Camada de Aplicação
                    </h3>
                    <p class="text-gray-600 mb-4 text-sm">
                        Experiências com foco em performance, acessibilidade e produtividade de desenvolvimento.
                    </p>
                    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Next.js 14 / React 18</h4>
                            <p class="text-sm text-gray-600">
                                Framework moderno para aplicações web rápidas e otimizadas com SSR
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">TypeScript</h4>
                            <p class="text-sm text-gray-600">
                                Tipagem estática para código mais seguro e manutenível
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Tailwind CSS</h4>
                            <p class="text-sm text-gray-600">
                                Framework CSS utilitário para designs modernos e responsivos
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Framer Motion</h4>
                            <p class="text-sm text-gray-600">
                                Biblioteca de animações fluidas e interativas
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Storybook</h4>
                            <p class="text-sm text-gray-600">
                                Ferramenta para desenvolvimento e documentação de componentes
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Vercel Edge</h4>
                            <p class="text-sm text-gray-600">
                                Edge computing para performance global otimizada
                            </p>
                        </div>
                    </div>
                </div>

                <div>
                    <h3 class="text-xl font-semibold mb-4 flex items-center gap-2">
                        <span>🔧</span> Backend & Banco de Dados
                    </h3>
                    <p class="text-gray-600 mb-4 text-sm">
                        Arquitetura robusta e escalável para APIs e sistemas complexos.
                    </p>
                    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Python 3.11+</h4>
                            <p class="text-sm text-gray-600">
                                Linguagem moderna e versátil para desenvolvimento backend
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">FastAPI</h4>
                            <p class="text-sm text-gray-600">
                                Framework moderno e rápido para APIs REST assíncronas
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Django</h4>
                            <p class="text-sm text-gray-600">
                                Framework completo para aplicações web complexas
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">SQLAlchemy 2.0</h4>
                            <p class="text-sm text-gray-600">
                                ORM assíncrono para Python com suporte completo
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">PostgreSQL 15+</h4>
                            <p class="text-sm text-gray-600">
                                Banco de dados relacional de alta performance e confiabilidade
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Redis</h4>
                            <p class="text-sm text-gray-600">
                                Cache em memória e gerenciamento de sessões
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Node.js</h4>
                            <p class="text-sm text-gray-600">
                                Runtime JavaScript para aplicações em tempo real
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Celery</h4>
                            <p class="text-sm text-gray-600">
                                Sistema de filas para processamento assíncrono de tarefas
                            </p>
                        </div>
                    </div>
                </div>

                <div>
                    <h3 class="text-xl font-semibold mb-4 flex items-center gap-2">
                        <span>☁️</span> Cloud & Infraestrutura
                    </h3>
                    <p class="text-gray-600 mb-4 text-sm">
                        Arquiteturas multi-cloud com deploy resiliente e observabilidade completa.
                    </p>
                    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Google Cloud Platform</h4>
                            <p class="text-sm text-gray-600">
                                Infraestrutura e serviços cloud do Google
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Amazon Web Services</h4>
                            <p class="text-sm text-gray-600">
                                Plataforma cloud líder de mercado
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Microsoft Azure</h4>
                            <p class="text-sm text-gray-600">
                                Cloud enterprise da Microsoft
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Kubernetes</h4>
                            <p class="text-sm text-gray-600">
                                Orquestração de containers para escalabilidade
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Docker</h4>
                            <p class="text-sm text-gray-600">
                                Containerização de aplicações
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Terraform</h4>
                            <p class="text-sm text-gray-600">
                                Infraestrutura como código (IaC)
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Traefik</h4>
                            <p class="text-sm text-gray-600">
                                Reverse proxy e load balancer moderno
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Let's Encrypt</h4>
                            <p class="text-sm text-gray-600">
                                Certificados SSL gratuitos e automáticos
                            </p>
                        </div>
                    </div>
                </div>

                <div>
                    <h3 class="text-xl font-semibold mb-4 flex items-center gap-2">
                        <span>🤖</span> IA & Dados
                    </h3>
                    <p class="text-gray-600 mb-4 text-sm">
                        Inteligência aplicada para experiências de produto, automações e analytics avançados.
                    </p>
                    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">OpenAI GPT-4 / GPT-4o</h4>
                            <p class="text-sm text-gray-600">
                                Modelos de linguagem de última geração
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Vertex AI</h4>
                            <p class="text-sm text-gray-600">
                                Plataforma de IA do Google Cloud
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">LangChain</h4>
                            <p class="text-sm text-gray-600">
                                Framework para aplicações com IA e LLMs
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">BigQuery</h4>
                            <p class="text-sm text-gray-600">
                                Data warehouse para análises em grande escala
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Pinecone</h4>
                            <p class="text-sm text-gray-600">
                                Banco de dados vetorial para busca semântica
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">dbt</h4>
                            <p class="text-sm text-gray-600">
                                Ferramenta para transformação de dados
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Groq</h4>
                            <p class="text-sm text-gray-600">
                                Provedor de IA com inferência ultra-rápida
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Anthropic Claude</h4>
                            <p class="text-sm text-gray-600">
                                Modelos de IA da Anthropic
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Ollama</h4>
                            <p class="text-sm text-gray-600">
                                Execução local de modelos de IA
                            </p>
                        </div>
                    </div>
                </div>

                <div>
                    <h3 class="text-xl font-semibold mb-4 flex items-center gap-2">
                        <span>🛠️</span> DevOps & Qualidade
                    </h3>
                    <p class="text-gray-600 mb-4 text-sm">
                        Pipelines automatizados com confiabilidade, segurança e monitoramento em tempo real.
                    </p>
                    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">GitHub Actions</h4>
                            <p class="text-sm text-gray-600">
                                CI/CD automatizado integrado ao GitHub
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Sentry</h4>
                            <p class="text-sm text-gray-600">
                                Monitoramento de erros e performance em tempo real
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Datadog</h4>
                            <p class="text-sm text-gray-600">
                                Observabilidade completa de aplicações e infraestrutura
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">SonarQube</h4>
                            <p class="text-sm text-gray-600">
                                Análise estática de código e qualidade
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Postman</h4>
                            <p class="text-sm text-gray-600">
                                Plataforma para desenvolvimento e testes de APIs
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Cypress</h4>
                            <p class="text-sm text-gray-600">
                                Framework de testes end-to-end para web
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Prometheus + Grafana</h4>
                            <p class="text-sm text-gray-600">
                                Monitoramento e visualização de métricas
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">ELK Stack / Loki</h4>
                            <p class="text-sm text-gray-600">
                                Agregação e análise de logs
                            </p>
                        </div>
                    </div>
                </div>

                <div>
                    <h3 class="text-xl font-semibold mb-4 flex items-center gap-2">
                        <span>📱</span> Mobile & Outras Tecnologias
                    </h3>
                    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">React Native</h4>
                            <p class="text-sm text-gray-600">
                                Desenvolvimento mobile multiplataforma (iOS/Android)
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">PWA (Progressive Web Apps)</h4>
                            <p class="text-sm text-gray-600">
                                Aplicações web com experiência nativa
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">WebSockets</h4>
                            <p class="text-sm text-gray-600">
                                Comunicação em tempo real bidirecional
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">JWT + OAuth2</h4>
                            <p class="text-sm text-gray-600">
                                Autenticação e autorização seguras
                            </p>
                        </div>
                        <div class="bg-gray-50 p-4 rounded-lg">
                            <h4 class="font-semibold mb-2">Mailcow</h4>
                            <p class="text-sm text-gray-600">
                                Servidor de email completo e moderno
                            </p>
                        </div>
                    </div>
                </div>
            </div>

            <div class="mt-8 bg-purple-50 border-l-4 border-purple-400 p-4 rounded">
                <p class="text-purple-800">
                    <strong>💡 Como usar nas vendas:</strong> Mencione que utilizamos tecnologias 
                    de ponta e que isso garante escalabilidade, segurança e performance.
                </p>
            </div>
        </div>""",
        "section_metadata": {
            "estimated_time_minutes": 30,
            "difficulty": "intermediate"
        }
    },
    {
        "title": "Integração com IA",
        "slug": "ai-integration",
        "icon": "🤖",
        "order": 5,
        "content": """<div class="prose max-w-none">
            <div class="bg-gradient-to-r from-purple-50 to-blue-50 p-6 rounded-lg mb-6">
                <h3 class="text-xl font-semibold mb-4">A IA na Innexar</h3>
                <p class="text-gray-700">
                    A Innexar está na vanguarda da integração de Inteligência Artificial em produtos 
                    digitais. Nossos sistemas utilizam IA para automatizar processos, melhorar a experiência 
                    do usuário e gerar insights valiosos.
                </p>
            </div>

            <div class="space-y-6">
                <div class="bg-white border-2 border-purple-200 rounded-lg p-6">
                    <h3 class="text-xl font-semibold mb-3 flex items-center gap-2">
                        <span class="text-2xl">💬</span>
                        Assistente Virtual Helena
                    </h3>
                    <p class="text-gray-700 mb-4">
                        Nossa assistente virtual integrada ao site e CRM que ajuda clientes e vendedores:
                    </p>
                    <ul class="list-disc list-inside space-y-2 text-gray-700">
                        <li>Responde perguntas sobre produtos e serviços automaticamente</li>
                        <li>Qualifica leads e fornece informações relevantes</li>
                        <li>Suporte multilíngue (PT, EN, ES)</li>
                        <li>Disponível 24/7 no site e no CRM</li>
                    </ul>
                </div>

                <div class="bg-white border-2 border-blue-200 rounded-lg p-6">
                    <h3 class="text-xl font-semibold mb-3 flex items-center gap-2">
                        <span class="text-2xl">📊</span>
                        Análise Automática de Leads
                    </h3>
                    <p class="text-gray-700 mb-4">
                        Sistema que analisa automaticamente cada novo lead:
                    </p>
                    <ul class="list-disc list-inside space-y-2 text-gray-700">
                        <li>Análise de empresa e mercado</li>
                        <li>Insights financeiros e score de oportunidade (0-100)</li>
                        <li>Avaliação de risco e recomendações personalizadas</li>
                        <li>Priorização automática de leads</li>
                    </ul>
                </div>

                <div class="bg-white border-2 border-green-200 rounded-lg p-6">
                    <h3 class="text-xl font-semibold mb-3 flex items-center gap-2">
                        <span class="text-2xl">📝</span>
                        Geração Automática de Propostas
                    </h3>
                    <p class="text-gray-700 mb-4">
                        IA gera propostas comerciais completas:
                    </p>
                    <ul class="list-disc list-inside space-y-2 text-gray-700">
                        <li>Baseada em dados da oportunidade e histórico do cliente</li>
                        <li>Personalizada com informações relevantes</li>
                        <li>Múltiplos templates disponíveis</li>
                        <li>Edição e customização pelo vendedor</li>
                    </ul>
                </div>
            </div>

            <div class="mt-8 bg-gradient-to-r from-purple-50 to-blue-50 border-l-4 border-purple-500 p-4 rounded">
                <p class="text-purple-900">
                    <strong>🚀 Diferencial Competitivo:</strong> A integração de IA não é apenas 
                    um recurso adicional - é parte fundamental da nossa proposta de valor.
                </p>
            </div>
        </div>""",
        "section_metadata": {
            "estimated_time_minutes": 25,
            "difficulty": "intermediate"
        }
    },
    {
        "title": "Produtos para Vender",
        "slug": "products",
        "icon": "📦",
        "order": 6,
        "content": """<div class="prose max-w-none">
            <div class="bg-blue-50 border-l-4 border-blue-500 p-4 mb-6 rounded">
                <p class="text-gray-700">
                    Conhecer detalhadamente nossos produtos é essencial para apresentar a melhor solução 
                    para cada cliente.
                </p>
            </div>

            <div class="bg-gradient-to-br from-blue-50 to-blue-100 rounded-lg p-8 mb-6">
                <h3 class="text-2xl font-bold text-gray-900 mb-2">Innexar ERP</h3>
                <p class="text-gray-700 text-lg mb-4">
                    ERP SaaS multi-tenant e rebrandable para pequenas e médias empresas
                </p>
                <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div>
                        <h4 class="font-semibold text-gray-900 mb-3">Características Principais</h4>
                        <ul class="list-disc list-inside space-y-2 text-gray-700">
                            <li>Plataforma 100% web, multiempresa e multiusuário</li>
                            <li>Subdomínios exclusivos por cliente</li>
                            <li>Módulos: estoque, vendas, financeiro, CRM</li>
                        </ul>
                    </div>
                    <div>
                        <h4 class="font-semibold text-gray-900 mb-3">Planos</h4>
                        <div class="space-y-2">
                            <div class="bg-white p-3 rounded-lg">
                                <span class="font-semibold">Inicial:</span> R$ 249/mês
                            </div>
                            <div class="bg-white p-3 rounded-lg">
                                <span class="font-semibold">Profissional:</span> R$ 499/mês
                            </div>
                            <div class="bg-white p-3 rounded-lg">
                                <span class="font-semibold">Empresarial:</span> R$ 999/mês
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <div class="bg-gradient-to-br from-green-50 to-green-100 rounded-lg p-8 mb-6">
                <h3 class="text-2xl font-bold text-gray-900 mb-2">StructurOne</h3>
                <p class="text-gray-700 text-lg mb-4">
                    SaaS especializado para construtoras e incorporadoras
                </p>
                <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div>
                        <h4 class="font-semibold text-gray-900 mb-3">Características Principais</h4>
                        <ul class="list-disc list-inside space-y-2 text-gray-700">
                            <li>Gestão completa de empreendimentos imobiliários</li>
                            <li>Controle de obras, vendas e investidores</li>
                            <li>Relatórios financeiros detalhados</li>
                        </ul>
                    </div>
                    <div>
                        <h4 class="font-semibold text-gray-900 mb-3">Planos</h4>
                        <div class="space-y-2">
                            <div class="bg-white p-3 rounded-lg">
                                <span class="font-semibold">Essencial:</span> R$ 197/mês
                            </div>
                            <div class="bg-white p-3 rounded-lg">
                                <span class="font-semibold">Profissional:</span> R$ 797/mês
                            </div>
                            <div class="bg-white p-3 rounded-lg">
                                <span class="font-semibold">Enterprise:</span> R$ 1.997/mês
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>""",
        "section_metadata": {
            "estimated_time_minutes": 30,
            "difficulty": "intermediate"
        }
    },
    {
        "title": "Processo de Vendas",
        "slug": "sales-process",
        "icon": "🎯",
        "order": 7,
        "content": """<div class="prose max-w-none">
            <div class="space-y-6">
                <div class="bg-blue-50 border-l-4 border-blue-500 p-6 rounded-lg">
                    <h3 class="text-xl font-semibold mb-4">1️⃣ Prospecção e Qualificação</h3>
                    <ul class="list-disc list-inside space-y-2 text-gray-700">
                        <li>Identifique empresas que se encaixam nos perfis de cliente ideal</li>
                        <li>Use o CRM para rastrear leads e oportunidades</li>
                        <li>Qualifique o lead: orçamento, autoridade, necessidade, timing (BANT)</li>
                    </ul>
                </div>

                <div class="bg-green-50 border-l-4 border-green-500 p-6 rounded-lg">
                    <h3 class="text-xl font-semibold mb-4">2️⃣ Primeiro Contato</h3>
                    <ul class="list-disc list-inside space-y-2 text-gray-700">
                        <li>Apresente a Innexar e nosso diferencial</li>
                        <li>Faça perguntas para entender a dor do cliente</li>
                        <li>Agende uma reunião de descoberta</li>
                    </ul>
                </div>

                <div class="bg-purple-50 border-l-4 border-purple-500 p-6 rounded-lg">
                    <h3 class="text-xl font-semibold mb-4">3️⃣ Descoberta e Diagnóstico</h3>
                    <ul class="list-disc list-inside space-y-2 text-gray-700">
                        <li>Entenda profundamente os desafios e necessidades</li>
                        <li>Identifique processos que podem ser automatizados</li>
                        <li>Documente tudo no CRM</li>
                    </ul>
                </div>

                <div class="bg-orange-50 border-l-4 border-orange-500 p-6 rounded-lg">
                    <h3 class="text-xl font-semibold mb-4">4️⃣ Apresentação da Solução</h3>
                    <ul class="list-disc list-inside space-y-2 text-gray-700">
                        <li>Apresente a solução que melhor se adequa</li>
                        <li>Demonstre o produto (demo ao vivo se possível)</li>
                        <li>Use a geração automática de propostas do CRM</li>
                    </ul>
                </div>

                <div class="bg-red-50 border-l-4 border-red-500 p-6 rounded-lg">
                    <h3 class="text-xl font-semibold mb-4">5️⃣ Proposta e Negociação</h3>
                    <ul class="list-disc list-inside space-y-2 text-gray-700">
                        <li>Envie proposta detalhada</li>
                        <li>Esteja preparado para negociar termos e valores</li>
                        <li>Destaque ROI e benefícios de longo prazo</li>
                    </ul>
                </div>

                <div class="bg-indigo-50 border-l-4 border-indigo-500 p-6 rounded-lg">
                    <h3 class="text-xl font-semibold mb-4">6️⃣ Fechamento e Onboarding</h3>
                    <ul class="list-disc list-inside space-y-2 text-gray-700">
                        <li>Feche o negócio e formalize o contrato</li>
                        <li>Inicie o processo de onboarding</li>
                        <li>Mantenha acompanhamento próximo nos primeiros meses</li>
                    </ul>
                </div>
            </div>
        </div>""",
        "section_metadata": {
            "estimated_time_minutes": 30,
            "difficulty": "intermediate"
        }
    },
    {
        "title": "Objeções Comuns",
        "slug": "objections",
        "icon": "💬",
        "order": 8,
        "content": """<div class="prose max-w-none">
            <div class="bg-blue-50 border-l-4 border-blue-500 p-4 mb-6 rounded">
                <p class="text-gray-700">
                    Saber lidar com objeções é fundamental. Abaixo estão as objeções mais comuns 
                    e como respondê-las de forma eficaz.
                </p>
            </div>

            <div class="space-y-6">
                <div class="bg-white border-2 border-gray-200 rounded-lg p-6">
                    <h3 class="text-lg font-semibold mb-3 text-red-600">
                        ❌ "Está muito caro"
                    </h3>
                    <div class="bg-red-50 p-4 rounded mb-3">
                        <p class="text-sm text-red-800 mb-2"><strong>Resposta:</strong></p>
                        <p class="text-gray-700 text-sm">
                            "Entendo sua preocupação. Vamos pensar no ROI: com automação, você economiza 
                            tempo, reduz erros e aumenta produtividade. Além disso, oferecemos teste 
                            gratuito de 14 dias para você validar o valor."
                        </p>
                    </div>
                </div>

                <div class="bg-white border-2 border-gray-200 rounded-lg p-6">
                    <h3 class="text-lg font-semibold mb-3 text-red-600">
                        ❌ "Já temos um sistema"
                    </h3>
                    <div class="bg-red-50 p-4 rounded mb-3">
                        <p class="text-sm text-red-800 mb-2"><strong>Resposta:</strong></p>
                        <p class="text-gray-700 text-sm">
                            "Ótimo! Isso significa que vocês já entendem o valor da tecnologia. Nossa 
                            solução pode complementar ou substituir, dependendo das limitações do sistema 
                            atual. Quais são os principais problemas que vocês enfrentam?"
                        </p>
                    </div>
                </div>

                <div class="bg-white border-2 border-gray-200 rounded-lg p-6">
                    <h3 class="text-lg font-semibold mb-3 text-red-600">
                        ❌ "Preciso pensar"
                    </h3>
                    <div class="bg-red-50 p-4 rounded mb-3">
                        <p class="text-sm text-red-800 mb-2"><strong>Resposta:</strong></p>
                        <p class="text-gray-700 text-sm">
                            "Claro, é uma decisão importante. Que tal fazermos um teste gratuito de 14 dias? 
                            Assim você pode experimentar sem compromisso. O que especificamente você precisa pensar?"
                        </p>
                    </div>
                </div>
            </div>

            <div class="mt-8 bg-gradient-to-r from-green-50 to-blue-50 p-6 rounded-lg">
                <h3 class="text-xl font-semibold mb-4">✅ Técnicas Gerais para Lidar com Objeções</h3>
                <ul class="list-disc list-inside space-y-2 text-gray-700">
                    <li><strong>Ouça completamente:</strong> Deixe o cliente terminar antes de responder</li>
                    <li><strong>Valide a preocupação:</strong> "Entendo sua preocupação..."</li>
                    <li><strong>Faça perguntas:</strong> Descubra a objeção real</li>
                    <li><strong>Apresente soluções:</strong> Não apenas responda, ofereça alternativas</li>
                </ul>
            </div>
        </div>""",
        "section_metadata": {
            "estimated_time_minutes": 25,
            "difficulty": "intermediate"
        }
    }
]

async def seed_training_content():
    """Popula o banco com o conteúdo inicial do curso"""
    from app.core.database import AsyncSessionLocal
    async with AsyncSessionLocal() as session:
        try:
            # Verificar se já existe conteúdo
            result = await session.execute(select(TrainingSection))
            existing = result.scalars().first()
            
            if existing:
                print("⚠️  Conteúdo de treinamento já existe no banco. Pulando seed.")
                return
            
            # Criar seções
            for section_data in TRAINING_SECTIONS:
                section = TrainingSection(**section_data)
                session.add(section)
            
            await session.commit()
            print(f"✅ {len(TRAINING_SECTIONS)} seções de treinamento criadas com sucesso!")
            
        except Exception as e:
            await session.rollback()
            print(f"❌ Erro ao popular conteúdo: {e}")
            raise

if __name__ == "__main__":
    asyncio.run(seed_training_content())

