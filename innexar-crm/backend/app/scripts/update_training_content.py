"""
Script para atualizar o conteúdo de treinamento existente no banco.
Execute: python -m app.scripts.update_training_content
"""
import asyncio
from sqlalchemy import select, update
from app.core.database import AsyncSessionLocal
from app.models.training_content import TrainingSection

# Conteúdo atualizado das seções (apenas as que mudaram)
UPDATED_SECTIONS = {
    "clients": {
        "content": """<div class="prose max-w-none">
            <div class="bg-blue-50 border-l-4 border-blue-500 p-4 mb-6 rounded">
                <p class="text-gray-700">
                    Identificar o perfil ideal de cliente é fundamental para o sucesso nas vendas. 
                    Abaixo estão os principais perfis que se beneficiam dos nossos serviços de desenvolvimento customizado.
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

                <div class="bg-white border-2 border-orange-200 rounded-lg p-6">
                    <h3 class="text-xl font-semibold mb-3 flex items-center gap-2">
                        <span class="text-2xl">🏪</span>
                        E-commerce e Varejo
                    </h3>
                    <ul class="list-disc list-inside space-y-2 text-gray-700 mb-4">
                        <li><strong>Perfil:</strong> Lojas online e varejistas</li>
                        <li><strong>Necessidade:</strong> Plataforma de e-commerce ou integração customizada</li>
                        <li><strong>Produto ideal:</strong> Desenvolvimento de e-commerce completo</li>
                        <li><strong>Orçamento:</strong> R$ 80k - R$ 300k</li>
                    </ul>
                    <div class="bg-orange-50 p-3 rounded">
                        <p class="text-sm text-orange-800">
                            <strong>Como abordar:</strong> Destaque experiência do usuário, integração 
                            com gateways de pagamento e otimização de conversão.
                        </p>
                    </div>
                </div>

                <div class="bg-white border-2 border-red-200 rounded-lg p-6">
                    <h3 class="text-xl font-semibold mb-3 flex items-center gap-2">
                        <span class="text-2xl">🏭</span>
                        Empresas que Precisam de Transformação Digital
                    </h3>
                    <ul class="list-disc list-inside space-y-2 text-gray-700 mb-4">
                        <li><strong>Perfil:</strong> Empresas tradicionais modernizando processos</li>
                        <li><strong>Necessidade:</strong> Sistemas corporativos e automação customizada</li>
                        <li><strong>Produto ideal:</strong> Desenvolvimento customizado + consultoria</li>
                        <li><strong>Orçamento:</strong> R$ 100k - R$ 1M+</li>
                    </ul>
                    <div class="bg-red-50 p-3 rounded">
                        <p class="text-sm text-red-800">
                            <strong>Como abordar:</strong> Foque em ROI, redução de custos operacionais 
                            e modernização de processos.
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
        </div>"""
    },
    "products": {
        "content": """<div class="prose max-w-none">
            <div class="bg-blue-50 border-l-4 border-blue-500 p-4 mb-6 rounded">
                <p class="text-gray-700">
                    Conhecer detalhadamente nossos produtos é essencial para apresentar a melhor solução 
                    para cada cliente. Focamos exclusivamente em desenvolvimento customizado sob medida.
                </p>
            </div>

            <div class="bg-gradient-to-br from-blue-50 to-blue-100 rounded-lg p-8 mb-6">
                <h3 class="text-2xl font-bold text-gray-900 mb-2">Sites e Landing Pages</h3>
                <p class="text-gray-700 text-lg mb-4">
                    Experiências web focadas em conversão e performance
                </p>
                <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div>
                        <h4 class="font-semibold text-gray-900 mb-3">Características</h4>
                        <ul class="list-disc list-inside space-y-2 text-gray-700">
                            <li>Design moderno e responsivo</li>
                            <li>Otimização SEO integrada</li>
                            <li>Performance otimizada (Core Web Vitals)</li>
                            <li>Integração com analytics e tracking</li>
                            <li>Multi-idioma quando necessário</li>
                        </ul>
                    </div>
                    <div>
                        <h4 class="font-semibold text-gray-900 mb-3">Investimento</h4>
                        <div class="space-y-2">
                            <div class="bg-white p-3 rounded-lg">
                                <span class="font-semibold">Landing Page:</span> R$ 15k - R$ 40k
                            </div>
                            <div class="bg-white p-3 rounded-lg">
                                <span class="font-semibold">Site Institucional:</span> R$ 30k - R$ 80k
                            </div>
                            <div class="bg-white p-3 rounded-lg">
                                <span class="font-semibold">Site Complexo:</span> R$ 80k - R$ 200k
                            </div>
                        </div>
                    </div>
                </div>
                <div class="mt-4 bg-white p-4 rounded-lg">
                    <h4 class="font-semibold text-gray-900 mb-2">💡 Argumentos de Vendas</h4>
                    <ul class="list-disc list-inside space-y-1 text-gray-700 text-sm">
                        <li>"Sites que convertem visitantes em clientes"</li>
                        <li>"Performance otimizada para melhor ranking no Google"</li>
                        <li>"Design único e profissional que representa sua marca"</li>
                    </ul>
                </div>
            </div>

            <div class="bg-gradient-to-br from-green-50 to-green-100 rounded-lg p-8 mb-6">
                <h3 class="text-2xl font-bold text-gray-900 mb-2">Aplicações Web e Sistemas Corporativos</h3>
                <p class="text-gray-700 text-lg mb-4">
                    Plataformas customizadas para gestão, automação e processos internos
                </p>
                <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div>
                        <h4 class="font-semibold text-gray-900 mb-3">Características</h4>
                        <ul class="list-disc list-inside space-y-2 text-gray-700">
                            <li>Desenvolvimento 100% personalizado</li>
                            <li>Integração com sistemas existentes</li>
                            <li>Dashboards e relatórios customizados</li>
                            <li>Automação de processos</li>
                            <li>Multi-usuário com controle de permissões</li>
                        </ul>
                    </div>
                    <div>
                        <h4 class="font-semibold text-gray-900 mb-3">Investimento</h4>
                        <div class="space-y-2">
                            <div class="bg-white p-3 rounded-lg">
                                <span class="font-semibold">Sistema Simples:</span> R$ 50k - R$ 150k
                            </div>
                            <div class="bg-white p-3 rounded-lg">
                                <span class="font-semibold">Sistema Médio:</span> R$ 150k - R$ 300k
                            </div>
                            <div class="bg-white p-3 rounded-lg">
                                <span class="font-semibold">Sistema Complexo:</span> R$ 300k+
                            </div>
                        </div>
                    </div>
                </div>
                <div class="mt-4 bg-white p-4 rounded-lg">
                    <h4 class="font-semibold text-gray-900 mb-2">💡 Argumentos de Vendas</h4>
                    <ul class="list-disc list-inside space-y-1 text-gray-700 text-sm">
                        <li>"Solução desenvolvida especificamente para suas necessidades"</li>
                        <li>"Automação que reduz custos operacionais"</li>
                        <li>"Escalável conforme seu negócio cresce"</li>
                    </ul>
                </div>
            </div>

            <div class="bg-gradient-to-br from-purple-50 to-purple-100 rounded-lg p-8 mb-6">
                <h3 class="text-2xl font-bold text-gray-900 mb-2">Aplicativos Móveis</h3>
                <p class="text-gray-700 text-lg mb-4">
                    Apps iOS, Android e PWA para conectar sua empresa com clientes e equipes
                </p>
                <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div>
                        <h4 class="font-semibold text-gray-900 mb-3">Características</h4>
                        <ul class="list-disc list-inside space-y-2 text-gray-700">
                            <li>Desenvolvimento multiplataforma (React Native)</li>
                            <li>Apps nativos quando necessário</li>
                            <li>Integração com sistemas backend</li>
                            <li>Notificações push</li>
                            <li>Modo offline quando aplicável</li>
                        </ul>
                    </div>
                    <div>
                        <h4 class="font-semibold text-gray-900 mb-3">Investimento</h4>
                        <div class="space-y-2">
                            <div class="bg-white p-3 rounded-lg">
                                <span class="font-semibold">App Simples:</span> R$ 60k - R$ 120k
                            </div>
                            <div class="bg-white p-3 rounded-lg">
                                <span class="font-semibold">App Médio:</span> R$ 120k - R$ 250k
                            </div>
                            <div class="bg-white p-3 rounded-lg">
                                <span class="font-semibold">App Complexo:</span> R$ 250k+
                            </div>
                        </div>
                    </div>
                </div>
                <div class="mt-4 bg-white p-4 rounded-lg">
                    <h4 class="font-semibold text-gray-900 mb-2">💡 Argumentos de Vendas</h4>
                    <ul class="list-disc list-inside space-y-1 text-gray-700 text-sm">
                        <li>"Acesso aos seus sistemas de qualquer lugar"</li>
                        <li>"Experiência nativa para iOS e Android"</li>
                        <li>"Aumenta produtividade da equipe em campo"</li>
                    </ul>
                </div>
            </div>

            <div class="bg-gradient-to-br from-orange-50 to-orange-100 rounded-lg p-8 mb-6">
                <h3 class="text-2xl font-bold text-gray-900 mb-2">E-commerce</h3>
                <p class="text-gray-700 text-lg mb-4">
                    Plataformas completas de vendas online com gestão integrada
                </p>
                <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div>
                        <h4 class="font-semibold text-gray-900 mb-3">Características</h4>
                        <ul class="list-disc list-inside space-y-2 text-gray-700">
                            <li>Catálogo de produtos completo</li>
                            <li>Integração com gateways de pagamento</li>
                            <li>Gestão de estoque e pedidos</li>
                            <li>Painel administrativo completo</li>
                            <li>Integração com ERPs e sistemas de logística</li>
                        </ul>
                    </div>
                    <div>
                        <h4 class="font-semibold text-gray-900 mb-3">Investimento</h4>
                        <div class="space-y-2">
                            <div class="bg-white p-3 rounded-lg">
                                <span class="font-semibold">E-commerce Básico:</span> R$ 80k - R$ 150k
                            </div>
                            <div class="bg-white p-3 rounded-lg">
                                <span class="font-semibold">E-commerce Completo:</span> R$ 150k - R$ 300k
                            </div>
                            <div class="bg-white p-3 rounded-lg">
                                <span class="font-semibold">Marketplace:</span> R$ 300k+
                            </div>
                        </div>
                    </div>
                </div>
                <div class="mt-4 bg-white p-4 rounded-lg">
                    <h4 class="font-semibold text-gray-900 mb-2">💡 Argumentos de Vendas</h4>
                    <ul class="list-disc list-inside space-y-1 text-gray-700 text-sm">
                        <li>"Plataforma completa para vender online"</li>
                        <li>"Integração com seus sistemas existentes"</li>
                        <li>"Experiência de compra otimizada para conversão"</li>
                    </ul>
                </div>
            </div>

            <div class="mt-6 bg-gradient-to-r from-blue-50 to-purple-50 p-6 rounded-lg">
                <h3 class="text-xl font-semibold mb-4">📋 Modelo de Contratação</h3>
                <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                        <h4 class="font-semibold mb-2">Projeto Único</h4>
                        <p class="text-sm text-gray-700">
                            Desenvolvimento completo com entrega final. Ideal para projetos com escopo definido.
                        </p>
                    </div>
                    <div>
                        <h4 class="font-semibold mb-2">Retainer Mensal</h4>
                        <p class="text-sm text-gray-700">
                            Suporte contínuo, evolução do produto e manutenção. Ideal para projetos em crescimento.
                        </p>
                    </div>
                </div>
            </div>
        </div>""",
        "section_metadata": {
            "estimated_time_minutes": 30,
            "difficulty": "intermediate"
        }
    },
    "business-model": {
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
        </div>"""
    },
    "technologies": {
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
                    de ponta e que isso garante escalabilidade, segurança e performance. Isso diferencia 
                    a Innexar de empresas que usam tecnologias legadas.
                </p>
            </div>
        </div>""",
        "section_metadata": {
            "estimated_time_minutes": 30,
            "difficulty": "intermediate"
        }
    }
}

async def update_training_content():
    """Atualiza o conteúdo de treinamento existente"""
    async with AsyncSessionLocal() as session:
        try:
            updated_count = 0
            for slug, data in UPDATED_SECTIONS.items():
                result = await session.execute(
                    select(TrainingSection).where(TrainingSection.slug == slug)
                )
                section = result.scalar_one_or_none()
                
                if section:
                    section.content = data["content"]
                    if "section_metadata" in data:
                        section.section_metadata = data["section_metadata"]
                    updated_count += 1
                    print(f"✅ Atualizada seção: {section.title} ({slug})")
                else:
                    print(f"⚠️  Seção não encontrada: {slug}")
            
            await session.commit()
            print(f"\n✅ {updated_count} seção(ões) atualizada(s) com sucesso!")
            
        except Exception as e:
            await session.rollback()
            print(f"❌ Erro ao atualizar conteúdo: {e}")
            raise

if __name__ == "__main__":
    asyncio.run(update_training_content())

