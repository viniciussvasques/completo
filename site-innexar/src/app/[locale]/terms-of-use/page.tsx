import type { Metadata } from 'next'
import { getTranslations } from 'next-intl/server'

export async function generateMetadata({ params: { locale } }: { params: { locale: string } }): Promise<Metadata> {
  const t = await getTranslations({ locale, namespace: 'terms' })

  return {
    title: t('title'),
    description: t('description'),
  }
}

export default function TermsOfUsePage({ params: { locale } }: { params: { locale: string } }) {
  const getLocalizedDate = () => {
    const date = new Date()
    if (locale === 'es') return date.toLocaleDateString('es-ES')
    if (locale === 'en') return date.toLocaleDateString('en-US')
    return date.toLocaleDateString('pt-BR')
  }
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-white">
      <div className="max-w-4xl mx-auto px-4 py-16">
        <div className="bg-white rounded-2xl shadow-xl p-8 md:p-12">
          <div className="prose prose-lg max-w-none">
            <h1 className="text-4xl font-bold text-gray-900 mb-8 text-center">
              {locale === 'es' ? 'Términos de Uso' : locale === 'en' ? 'Terms of Use' : 'Termos de Uso'}
            </h1>

            <div className="text-sm text-gray-600 mb-8 text-center">
              {locale === 'es' ? 'Última actualización:' : locale === 'en' ? 'Last updated:' : 'Última atualização:'} {getLocalizedDate()}
            </div>

            <div className="space-y-8">
              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">
                  {locale === 'es' ? '1. Aceptación de los Términos' : locale === 'en' ? '1. Acceptance of Terms' : '1. Aceitação dos Termos'}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {locale === 'es'
                    ? '¡Bienvenido a Innexar! Estos Términos de Uso ("Términos") rigen el uso de nuestro sitio web, aplicaciones, servicios y cualquier interacción con Innexar. Al acceder o utilizar nuestros servicios, usted acepta cumplir con estos Términos. Si no está de acuerdo con estos términos, no utilice nuestros servicios.'
                    : locale === 'en'
                    ? 'Welcome to Innexar! These Terms of Use ("Terms") govern the use of our website, applications, services and any interaction with Innexar. By accessing or using our services, you agree to comply with these Terms. If you do not agree to these terms, do not use our services.'
                    : 'Bem-vindo à Innexar! Estes Termos de Uso ("Termos") regem o uso do nosso site, aplicações, serviços e qualquer interação com a Innexar. Ao acessar ou utilizar nossos serviços, você concorda em cumprir estes Termos. Se você não concordar com estes termos, não utilize nossos serviços.'
                  }
                </p>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">2. Definições</h2>
                <ul className="list-disc list-inside text-gray-700 space-y-2 ml-4">
                  <li><strong>"Serviços":</strong> Inclui nosso site, aplicações web, APIs, chat de atendimento e qualquer outro serviço oferecido pela Innexar</li>
                  <li><strong>"Usuário":</strong> Qualquer pessoa que acessa ou utiliza nossos serviços</li>
                  <li><strong>"Conteúdo":</strong> Inclui textos, imagens, vídeos, software, dados e qualquer material disponível em nossos serviços</li>
                  <li><strong>"Projeto":</strong> Desenvolvimento de software, sistemas ou soluções solicitadas pelo usuário</li>
                </ul>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">3. Descrição dos Serviços</h2>
                <p className="text-gray-700 leading-relaxed mb-4">
                  A Innexar oferece serviços especializados em desenvolvimento de software, incluindo:
                </p>
                <ul className="list-disc list-inside text-gray-700 space-y-2 ml-4">
                  <li>Sistemas web personalizados</li>
                  <li>Aplicativos móveis (iOS e Android)</li>
                  <li>Plataformas SaaS</li>
                  <li>Consultoria em tecnologia</li>
                  <li>Manutenção e suporte de sistemas</li>
                  <li>Desenvolvimento de APIs</li>
                  <li>Integrações de sistemas</li>
                </ul>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">4. Elegibilidade</h2>
                <p className="text-gray-700 leading-relaxed">
                  Para utilizar nossos serviços, você deve ter pelo menos 18 anos de idade e ter capacidade legal para celebrar contratos. Se você estiver utilizando nossos serviços em nome de uma empresa, você declara ter autoridade para vincular tal empresa a estes Termos.
                </p>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">5. Conta de Usuário</h2>
                <p className="text-gray-700 leading-relaxed">
                  Alguns serviços podem exigir a criação de uma conta. Você é responsável por manter a confidencialidade de suas credenciais de acesso e por todas as atividades que ocorrem em sua conta. Você deve notificar imediatamente a Innexar sobre qualquer uso não autorizado de sua conta.
                </p>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">6. Uso Aceitável</h2>
                <p className="text-gray-700 leading-relaxed mb-4">
                  Você concorda em utilizar nossos serviços apenas para fins legais e de acordo com estes Termos. Você NÃO deve:
                </p>
                <ul className="list-disc list-inside text-gray-700 space-y-2 ml-4">
                  <li>Violar leis ou regulamentos aplicáveis</li>
                  <li>Infringir direitos de propriedade intelectual de terceiros</li>
                  <li>Transmitir malware, vírus ou código prejudicial</li>
                  <li>Tentar acessar sistemas sem autorização</li>
                  <li>Utilizar nossos serviços para spam ou atividades fraudulentas</li>
                  <li>Copiar, modificar ou distribuir nosso conteúdo sem permissão</li>
                  <li>Interferir no funcionamento normal dos serviços</li>
                  <li>Utilizar nossos serviços de forma que cause danos a terceiros</li>
                </ul>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">7. Propriedade Intelectual</h2>
                <p className="text-gray-700 leading-relaxed mb-4">
                  Todo o conteúdo disponível em nossos serviços, incluindo mas não limitado a textos, gráficos, logos, ícones, imagens, clipes de áudio, downloads digitais e compilações de dados é propriedade da Innexar ou de seus licenciadores e está protegido por leis de direitos autorais e propriedade intelectual.
                </p>
                <p className="text-gray-700 leading-relaxed">
                  Você pode visualizar e imprimir o conteúdo apenas para uso pessoal e não comercial. Qualquer outro uso requer permissão expressa por escrito da Innexar.
                </p>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">8. Serviços de Desenvolvimento</h2>

                <h3 className="text-xl font-medium text-gray-700 mb-3">8.1 Processo de Desenvolvimento</h3>
                <ul className="list-disc list-inside text-gray-700 space-y-2 ml-4">
                  <li>Orçamento e proposta são fornecidos após análise dos requisitos</li>
                  <li>Contratos formais são estabelecidos antes do início do desenvolvimento</li>
                  <li>Prazos estimados são fornecidos, mas podem variar devido a complexidades técnicas</li>
                  <li>Atualizações regulares do progresso são fornecidas ao cliente</li>
                  <li>Testes e validações são realizados antes da entrega final</li>
                </ul>

                <h3 className="text-xl font-medium text-gray-700 mb-3 mt-6">8.2 Propriedade do Código</h3>
                <p className="text-gray-700 leading-relaxed">
                  Após a conclusão e pagamento total do projeto, o código fonte e propriedade intelectual do software desenvolvido são transferidos ao cliente, salvo acordo específico em contrário.
                </p>

                <h3 className="text-xl font-medium text-gray-700 mb-3 mt-6">8.3 Garantia</h3>
                <p className="text-gray-700 leading-relaxed">
                  Fornecemos garantia de 90 dias para correção de bugs no software desenvolvido. Esta garantia não cobre modificações solicitadas pelo cliente ou problemas decorrentes de uso indevido.
                </p>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">9. Preços e Pagamento</h2>
                <p className="text-gray-700 leading-relaxed mb-4">
                  Os preços dos nossos serviços são fornecidos mediante orçamento específico para cada projeto. Os termos de pagamento incluem:
                </p>
                <ul className="list-disc list-inside text-gray-700 space-y-2 ml-4">
                  <li>Pagamento inicial de 30-50% ao início do projeto</li>
                  <li>Pagamentos intermediários baseados em marcos de desenvolvimento</li>
                  <li>Pagamento final após entrega e testes de aceitação</li>
                  <li>Prazos de pagamento estabelecidos no contrato</li>
                  <li>Juros de mora em caso de atraso no pagamento</li>
                </ul>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">10. Limitação de Responsabilidade</h2>
                <p className="text-gray-700 leading-relaxed">
                  Na máxima extensão permitida por lei, a Innexar não será responsável por quaisquer danos diretos, indiretos, incidentais, especiais, consequenciais ou punitivos decorrentes do uso ou incapacidade de usar nossos serviços. Nossa responsabilidade total não excederá o valor pago pelo usuário nos 12 meses anteriores.
                </p>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">11. Indenização</h2>
                <p className="text-gray-700 leading-relaxed">
                  Você concorda em indenizar e isentar a Innexar, seus diretores, funcionários e agentes de quaisquer reclamações, demandas, perdas ou danos decorrentes do seu uso dos serviços ou violação destes Termos.
                </p>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">12. Rescisão</h2>
                <p className="text-gray-700 leading-relaxed">
                  Podemos rescindir ou suspender seu acesso aos serviços imediatamente, sem aviso prévio, por qualquer motivo, incluindo violação destes Termos. Você pode rescindir sua conta a qualquer momento.
                </p>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">13. Lei Aplicável e Jurisdição</h2>
                <p className="text-gray-700 leading-relaxed">
                  Estes Termos são regidos pelas leis da República Federativa do Brasil. Qualquer disputa será resolvida nos tribunais competentes de São Paulo, SP, renunciando a qualquer outro foro que possa ser competente.
                </p>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">14. Disposições Gerais</h2>

                <h3 className="text-xl font-medium text-gray-700 mb-3">14.1 Acordo Integral</h3>
                <p className="text-gray-700 leading-relaxed mb-4">
                  Estes Termos constituem o acordo integral entre você e a Innexar e substituem todos os acordos anteriores.
                </p>

                <h3 className="text-xl font-medium text-gray-700 mb-3">14.2 Divisibilidade</h3>
                <p className="text-gray-700 leading-relaxed mb-4">
                  Se qualquer disposição destes Termos for considerada inválida, as demais disposições permanecerão em vigor.
                </p>

                <h3 className="text-xl font-medium text-gray-700 mb-3">14.3 Renúncia</h3>
                <p className="text-gray-700 leading-relaxed">
                  A falha da Innexar em fazer cumprir qualquer disposição não constituirá renúncia a tal direito.
                </p>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">15. Alterações aos Termos</h2>
                <p className="text-gray-700 leading-relaxed">
                  Podemos revisar estes Termos a qualquer momento. Quando fizermos alterações significativas, notificaremos você através de email ou aviso em nosso site. O uso continuado dos serviços após tais alterações constitui aceitação dos Termos revisados.
                </p>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">
                  {locale === 'es' ? '16. Contacto' : locale === 'en' ? '16. Contact' : '16. Contato'}
                </h2>
                <p className="text-gray-700 leading-relaxed mb-4">
                  {locale === 'es'
                    ? 'Para dudas sobre estos Términos, contáctenos:'
                    : locale === 'en'
                    ? 'For questions about these Terms, contact us:'
                    : 'Para dúvidas sobre estes Termos, entre em contato conosco:'
                  }
                </p>
                <div className="bg-gray-50 p-4 rounded-lg">
                  <p className="text-gray-700"><strong>{locale === 'es' ? 'Email:' : locale === 'en' ? 'Email:' : 'Email:'}</strong> legal@innexar.app</p>
                  <p className="text-gray-700"><strong>{locale === 'es' ? 'Teléfono:' : locale === 'en' ? 'Phone:' : 'Telefone:'}</strong> +55 (11) 99999-9999</p>
                  <p className="text-gray-700"><strong>{locale === 'es' ? 'Dirección:' : locale === 'en' ? 'Address:' : 'Endereço:'}</strong> São Paulo, SP - Brasil</p>
                </div>
              </section>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
