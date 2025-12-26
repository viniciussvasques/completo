import type { Metadata } from 'next'
import { getTranslations } from 'next-intl/server'

export async function generateMetadata({ params: { locale } }: { params: { locale: string } }): Promise<Metadata> {
  const t = await getTranslations({ locale, namespace: 'privacy' })

  return {
    title: t('title'),
    description: t('description'),
  }
}

export default function PrivacyPolicyPage({ params: { locale } }: { params: { locale: string } }) {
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
              {locale === 'es' ? 'Política de Privacidad' : locale === 'en' ? 'Privacy Policy' : 'Política de Privacidade'}
            </h1>

            <div className="text-sm text-gray-600 mb-8 text-center">
              {locale === 'es' ? 'Última actualización:' : locale === 'en' ? 'Last updated:' : 'Última atualização:'} {getLocalizedDate()}
            </div>

            <div className="space-y-8">
              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">
                  {locale === 'es' ? '1. Introducción' : locale === 'en' ? '1. Introduction' : '1. Introdução'}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {locale === 'es'
                    ? 'Innexar ("nosotros", "nuestro" o "empresa") valora la privacidad de nuestros usuarios y visitantes de nuestro sitio web. Esta Política de Privacidad explica cómo recopilamos, usamos, divulgamos y protegemos su información personal cuando utiliza nuestros servicios, incluyendo nuestro sitio web, aplicaciones y servicios relacionados.'
                    : locale === 'en'
                    ? 'Innexar ("we", "our" or "company") values the privacy of our users and website visitors. This Privacy Policy explains how we collect, use, disclose and protect your personal information when you use our services, including our website, applications and related services.'
                    : 'A Innexar ("nós", "nosso" ou "empresa") valoriza a privacidade dos nossos usuários e visitantes do nosso site. Esta Política de Privacidade explica como coletamos, usamos, divulgamos e protegemos suas informações pessoais quando você utiliza nossos serviços, incluindo nosso site, aplicações e serviços relacionados.'
                  }
                </p>
                <p className="text-gray-700 leading-relaxed mt-4">
                  {locale === 'es'
                    ? 'Al acceder o utilizar nuestros servicios, usted acepta las prácticas descritas en esta política. Si no está de acuerdo con estos términos, por favor, no utilice nuestros servicios.'
                    : locale === 'en'
                    ? 'By accessing or using our services, you agree to the practices described in this policy. If you do not agree to these terms, please do not use our services.'
                    : 'Ao acessar ou utilizar nossos serviços, você concorda com as práticas descritas nesta política. Se você não concordar com estes termos, por favor, não utilize nossos serviços.'
                  }
                </p>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">
                  {locale === 'es' ? '2. Información que Recopilamos' : locale === 'en' ? '2. Information We Collect' : '2. Informações que Coletamos'}
                </h2>

                <h3 className="text-xl font-medium text-gray-700 mb-3">
                  {locale === 'es' ? '2.1 Información Proporcionada por Usted' : locale === 'en' ? '2.1 Information Provided by You' : '2.1 Informações Fornecidas por Você'}
                </h3>
                <ul className="list-disc list-inside text-gray-700 space-y-2 ml-4">
                  {locale === 'es' ? (
                    <>
                      <li>Nombre completo e información de contacto (email, teléfono)</li>
                      <li>Información de la empresa (nombre, sector, tamaño)</li>
                      <li>Detalles del proyecto y requisitos específicos</li>
                      <li>Información proporcionada a través de formularios de contacto o chat</li>
                      <li>Comentarios y comunicaciones voluntarias</li>
                    </>
                  ) : locale === 'en' ? (
                    <>
                      <li>Full name and contact information (email, phone)</li>
                      <li>Company information (name, sector, size)</li>
                      <li>Project details and specific requirements</li>
                      <li>Information provided through contact forms or chat</li>
                      <li>Feedback and voluntary communications</li>
                    </>
                  ) : (
                    <>
                      <li>Nome completo e informações de contato (email, telefone)</li>
                      <li>Informações da empresa (nome, setor, tamanho)</li>
                      <li>Detalhes do projeto e requisitos específicos</li>
                      <li>Informações fornecidas através de formulários de contato ou chat</li>
                      <li>Feedback e comunicações voluntárias</li>
                    </>
                  )}
                </ul>

                <h3 className="text-xl font-medium text-gray-700 mb-3 mt-6">
                  {locale === 'es' ? '2.2 Información Recopilada Automáticamente' : locale === 'en' ? '2.2 Information Collected Automatically' : '2.2 Informações Coletadas Automaticamente'}
                </h3>
                <ul className="list-disc list-inside text-gray-700 space-y-2 ml-4">
                  {locale === 'es' ? (
                    <>
                      <li>Dirección IP y ubicación geográfica aproximada</li>
                      <li>Tipo de dispositivo, navegador y sistema operativo</li>
                      <li>Páginas visitadas y tiempo de permanencia</li>
                      <li>Cookies y tecnologías similares de seguimiento</li>
                      <li>Datos de uso e interacciones con nuestro sitio web</li>
                    </>
                  ) : locale === 'en' ? (
                    <>
                      <li>IP address and approximate geographic location</li>
                      <li>Device type, browser and operating system</li>
                      <li>Pages visited and time spent</li>
                      <li>Cookies and similar tracking technologies</li>
                      <li>Usage data and interactions with our website</li>
                    </>
                  ) : (
                    <>
                      <li>Endereço IP e localização geográfica aproximada</li>
                      <li>Tipo de dispositivo, navegador e sistema operacional</li>
                      <li>Páginas visitadas e tempo de permanência</li>
                      <li>Cookies e tecnologias similares de rastreamento</li>
                      <li>Dados de uso e interações com nosso site</li>
                    </>
                  )}
                </ul>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">
                  {locale === 'es' ? '3. Cómo Usamos Su Información' : locale === 'en' ? '3. How We Use Your Information' : '3. Como Usamos Suas Informações'}
                </h2>
                <p className="text-gray-700 leading-relaxed mb-4">
                  {locale === 'es'
                    ? 'Utilizamos la información recopilada para los siguientes propósitos:'
                    : locale === 'en'
                    ? 'We use the collected information for the following purposes:'
                    : 'Utilizamos as informações coletadas para os seguintes propósitos:'
                  }
                </p>
                <ul className="list-disc list-inside text-gray-700 space-y-2 ml-4">
                  {locale === 'es' ? (
                    <>
                      <li>Proporcionar y mejorar nuestros servicios de desarrollo de software</li>
                      <li>Comunicarnos con usted sobre sus proyectos y necesidades</li>
                      <li>Procesar solicitudes de presupuesto y propuestas</li>
                      <li>Personalizar su experiencia en nuestro sitio web</li>
                      <li>Enviar información relevante sobre nuestros servicios</li>
                      <li>Cumplir con obligaciones legales y contractuales</li>
                      <li>Mejorar nuestro sitio web y servicios a través de análisis</li>
                      <li>Prevenir fraudes y mantener la seguridad de la plataforma</li>
                    </>
                  ) : locale === 'en' ? (
                    <>
                      <li>Provide and improve our software development services</li>
                      <li>Communicate with you about your projects and needs</li>
                      <li>Process budget requests and proposals</li>
                      <li>Personalize your experience on our website</li>
                      <li>Send relevant information about our services</li>
                      <li>Comply with legal and contractual obligations</li>
                      <li>Improve our website and services through analytics</li>
                      <li>Prevent fraud and maintain platform security</li>
                    </>
                  ) : (
                    <>
                      <li>Fornecer e melhorar nossos serviços de desenvolvimento de software</li>
                      <li>Comunicar-se com você sobre seus projetos e necessidades</li>
                      <li>Processar solicitações de orçamento e propostas</li>
                      <li>Personalizar sua experiência em nosso site</li>
                      <li>Enviar informações relevantes sobre nossos serviços</li>
                      <li>Cumprir obrigações legais e contratuais</li>
                      <li>Melhorar nosso site e serviços através de análises</li>
                      <li>Prevenir fraudes e manter a segurança da plataforma</li>
                    </>
                  )}
                </ul>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">
                  {locale === 'es' ? '4. Compartir Información' : locale === 'en' ? '4. Information Sharing' : '4. Compartilhamento de Informações'}
                </h2>
                <p className="text-gray-700 leading-relaxed mb-4">
                  {locale === 'es'
                    ? 'No vendemos, alquilamos o comercializamos su información personal a terceros. Podemos compartir su información solo en las siguientes circunstancias:'
                    : locale === 'en'
                    ? 'We do not sell, rent or market your personal information to third parties. We may share your information only in the following circumstances:'
                    : 'Não vendemos, alugamos ou comercializamos suas informações pessoais para terceiros. Podemos compartilhar suas informações apenas nas seguintes circunstâncias:'
                  }
                </p>
                <ul className="list-disc list-inside text-gray-700 space-y-2 ml-4">
                  {locale === 'es' ? (
                    <>
                      <li>Con su consentimiento explícito</li>
                      <li>Con proveedores de servicios que nos ayudan a operar (bajo acuerdos de confidencialidad)</li>
                      <li>Cuando sea requerido por ley u orden judicial</li>
                      <li>Para proteger nuestros derechos legales y seguridad</li>
                      <li>En caso de fusión, adquisición o venta de activos (con notificación previa)</li>
                    </>
                  ) : locale === 'en' ? (
                    <>
                      <li>With your explicit consent</li>
                      <li>With service providers who help us operate (under confidentiality agreements)</li>
                      <li>When required by law or court order</li>
                      <li>To protect our legal rights and security</li>
                      <li>In case of merger, acquisition or asset sale (with prior notification)</li>
                    </>
                  ) : (
                    <>
                      <li>Com seu consentimento explícito</li>
                      <li>Com provedores de serviços que nos ajudam a operar (sob acordos de confidencialidade)</li>
                      <li>Quando exigido por lei ou ordem judicial</li>
                      <li>Para proteger nossos direitos legais e segurança</li>
                      <li>Em caso de fusão, aquisição ou venda de ativos (com notificação prévia)</li>
                    </>
                  )}
                </ul>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">
                  {locale === 'es' ? '5. Cookies y Tecnologías de Rastreo' : locale === 'en' ? '5. Cookies and Tracking Technologies' : '5. Cookies e Tecnologias de Rastreamento'}
                </h2>
                <p className="text-gray-700 leading-relaxed mb-4">
                  {locale === 'es'
                    ? 'Utilizamos cookies y tecnologías similares para mejorar su experiencia en nuestro sitio web. Los tipos de cookies que utilizamos incluyen:'
                    : locale === 'en'
                    ? 'We use cookies and similar technologies to improve your experience on our website. The types of cookies we use include:'
                    : 'Utilizamos cookies e tecnologias similares para melhorar sua experiência em nosso site. Os tipos de cookies que utilizamos incluem:'
                  }
                </p>
                <ul className="list-disc list-inside text-gray-700 space-y-2 ml-4">
                  {locale === 'es' ? (
                    <>
                      <li><strong>Cookies esenciales:</strong> Necesarios para el funcionamiento del sitio web</li>
                      <li><strong>Cookies de rendimiento:</strong> Para analizar el uso del sitio web</li>
                      <li><strong>Cookies funcionales:</strong> Para recordar sus preferencias</li>
                      <li><strong>Cookies de marketing:</strong> Para personalizar contenido y anuncios</li>
                    </>
                  ) : locale === 'en' ? (
                    <>
                      <li><strong>Essential cookies:</strong> Necessary for website functionality</li>
                      <li><strong>Performance cookies:</strong> To analyze website usage</li>
                      <li><strong>Functional cookies:</strong> To remember your preferences</li>
                      <li><strong>Marketing cookies:</strong> To personalize content and ads</li>
                    </>
                  ) : (
                    <>
                      <li><strong>Cookies essenciais:</strong> Necessários para o funcionamento do site</li>
                      <li><strong>Cookies de desempenho:</strong> Para analisar o uso do site</li>
                      <li><strong>Cookies funcionais:</strong> Para lembrar suas preferências</li>
                      <li><strong>Cookies de marketing:</strong> Para personalizar conteúdo e anúncios</li>
                    </>
                  )}
                </ul>
                <p className="text-gray-700 leading-relaxed mt-4">
                  {locale === 'es'
                    ? 'Puede controlar el uso de cookies a través de la configuración de su navegador.'
                    : locale === 'en'
                    ? 'You can control the use of cookies through your browser settings.'
                    : 'Você pode controlar o uso de cookies através das configurações do seu navegador.'
                  }
                </p>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">
                  {locale === 'es' ? '6. Seguridad de los Datos' : locale === 'en' ? '6. Data Security' : '6. Segurança dos Dados'}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {locale === 'es'
                    ? 'Implementamos medidas de seguridad técnicas, administrativas y físicas apropiadas para proteger su información personal contra acceso no autorizado, alteración, divulgación o destrucción. Sin embargo, ningún método de transmisión por internet o almacenamiento electrónico es 100% seguro.'
                    : locale === 'en'
                    ? 'We implement appropriate technical, administrative and physical security measures to protect your personal information against unauthorized access, alteration, disclosure or destruction. However, no method of transmission over the internet or electronic storage is 100% secure.'
                    : 'Implementamos medidas de segurança técnicas, administrativas e físicas apropriadas para proteger suas informações pessoais contra acesso não autorizado, alteração, divulgação ou destruição. No entanto, nenhum método de transmissão pela internet ou armazenamento eletrônico é 100% seguro.'
                  }
                </p>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">
                  {locale === 'es' ? '7. Sus Derechos' : locale === 'en' ? '7. Your Rights' : '7. Seus Direitos'}
                </h2>
                <p className="text-gray-700 leading-relaxed mb-4">
                  {locale === 'es'
                    ? 'Usted tiene los siguientes derechos respecto a sus datos personales:'
                    : locale === 'en'
                    ? 'You have the following rights regarding your personal data:'
                    : 'Você tem os seguintes direitos em relação aos seus dados pessoais:'
                  }
                </p>
                <ul className="list-disc list-inside text-gray-700 space-y-2 ml-4">
                  {locale === 'es' ? (
                    <>
                      <li>Acceso a sus datos personales que mantenemos</li>
                      <li>Corrección de datos incompletos o incorrectos</li>
                      <li>Eliminación de sus datos personales (derecho al olvido)</li>
                      <li>Portabilidad de los datos a otro servicio</li>
                      <li>Restricción o oposición al procesamiento</li>
                      <li>Retirada de consentimiento cuando corresponda</li>
                    </>
                  ) : locale === 'en' ? (
                    <>
                      <li>Access to your personal data we maintain</li>
                      <li>Correction of incomplete or incorrect data</li>
                      <li>Deletion of your personal data (right to be forgotten)</li>
                      <li>Data portability to another service</li>
                      <li>Restriction or objection to processing</li>
                      <li>Withdrawal of consent when applicable</li>
                    </>
                  ) : (
                    <>
                      <li>Acesso aos seus dados pessoais que mantemos</li>
                      <li>Correção de dados incompletos ou incorretos</li>
                      <li>Exclusão de seus dados pessoais (direito ao esquecimento)</li>
                      <li>Portabilidade dos dados para outro serviço</li>
                      <li>Restrição ou oposição ao processamento</li>
                      <li>Retirada de consentimento quando aplicável</li>
                    </>
                  )}
                </ul>
                <p className="text-gray-700 leading-relaxed mt-4">
                  {locale === 'es'
                    ? 'Para ejercer estos derechos, contáctenos a través del email: privacy@innexar.app'
                    : locale === 'en'
                    ? 'To exercise these rights, contact us through email: privacy@innexar.app'
                    : 'Para exercer estes direitos, entre em contato conosco através do email: privacy@innexar.app'
                  }
                </p>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">
                  {locale === 'es' ? '8. Retención de Datos' : locale === 'en' ? '8. Data Retention' : '8. Retenção de Dados'}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {locale === 'es'
                    ? 'Mantenemos su información personal solo por el tiempo necesario para cumplir con los propósitos descritos en esta política, a menos que un período de retención más largo sea requerido o permitido por ley. Los datos relacionados con proyectos en curso se mantienen hasta la conclusión del proyecto y por un período adicional para garantía.'
                    : locale === 'en'
                    ? 'We maintain your personal information only for as long as necessary to fulfill the purposes described in this policy, unless a longer retention period is required or permitted by law. Data related to ongoing projects is maintained until project completion and for an additional period for warranty.'
                    : 'Mantemos suas informações pessoais apenas pelo tempo necessário para cumprir os propósitos descritos nesta política, a menos que um período de retenção mais longo seja exigido ou permitido por lei. Dados relacionados a projetos em andamento são mantidos até a conclusão do projeto e por um período adicional para garantia.'
                  }
                </p>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">
                  {locale === 'es' ? '9. Transferencias Internacionales' : locale === 'en' ? '9. International Transfers' : '9. Transferências Internacionais'}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {locale === 'es'
                    ? 'Su información puede ser transferida y procesada en países diferentes a su país de residencia. Implementamos salvaguardas adecuadas para proteger su información durante tales transferencias, incluyendo cláusulas contractuales estándar y certificaciones de protección de datos.'
                    : locale === 'en'
                    ? 'Your information may be transferred and processed in countries different from your country of residence. We implement adequate safeguards to protect your information during such transfers, including standard contractual clauses and data protection certifications.'
                    : 'Suas informações podem ser transferidas e processadas em países diferentes do seu país de residência. Implementamos salvaguardas adequadas para proteger suas informações durante tais transferências, incluindo cláusulas contratuais padrão e certificações de proteção de dados.'
                  }
                </p>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">
                  {locale === 'es' ? '10. Privacidad de Menores' : locale === 'en' ? '10. Children\'s Privacy' : '10. Privacidade de Menores'}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {locale === 'es'
                    ? 'Nuestros servicios no están dirigidos a menores de 18 años. No recopilamos intencionalmente información personal de menores de edad. Si tomamos conocimiento de que hemos recopilado información personal de un niño menor de 18 años, tomaremos medidas para eliminar esa información de inmediato.'
                    : locale === 'en'
                    ? 'Our services are not directed to minors under 18 years of age. We do not intentionally collect personal information from minors. If we become aware that we have collected personal information from a child under 18 years of age, we will take steps to delete that information immediately.'
                    : 'Nossos serviços não são direcionados a menores de 18 anos. Não coletamos intencionalmente informações pessoais de menores de idade. Se tomarmos conhecimento de que coletamos informações pessoais de uma criança menor de 18 anos, tomaremos medidas para excluir essas informações prontamente.'
                  }
                </p>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">
                  {locale === 'es' ? '11. Enlaces a Terceros' : locale === 'en' ? '11. Third-Party Links' : '11. Links para Terceiros'}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {locale === 'es'
                    ? 'Nuestro sitio web puede contener enlaces a sitios web de terceros. No somos responsables de las prácticas de privacidad de esos sitios. Le recomendamos que revise las políticas de privacidad de cualquier sitio web que visite.'
                    : locale === 'en'
                    ? 'Our website may contain links to third-party websites. We are not responsible for the privacy practices of those sites. We recommend that you review the privacy policies of any website you visit.'
                    : 'Nosso site pode conter links para sites de terceiros. Não somos responsáveis pelas práticas de privacidade desses sites. Recomendamos que você revise as políticas de privacidade de qualquer site que visite.'
                  }
                </p>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">
                  {locale === 'es' ? '12. Cambios a Esta Política' : locale === 'en' ? '12. Changes to This Policy' : '12. Alterações a Esta Política'}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {locale === 'es'
                    ? 'Podemos actualizar esta Política de Privacidad periódicamente. Cuando hagamos cambios significativos, notificaremos a usted a través de email o aviso prominente en nuestro sitio web. El uso continuado de nuestros servicios después de tales cambios constituye su aceptación de la política revisada.'
                    : locale === 'en'
                    ? 'We may update this Privacy Policy periodically. When we make significant changes, we will notify you through email or prominent notice on our website. Continued use of our services after such changes constitutes your acceptance of the revised policy.'
                    : 'Podemos atualizar esta Política de Privacidade periodicamente. Quando fizermos alterações significativas, notificaremos você através de email ou aviso proeminente em nosso site. O uso continuado de nossos serviços após tais alterações constitui sua aceitação da política revisada.'
                  }
                </p>
              </section>

              <section>
                <h2 className="text-2xl font-semibold text-gray-800 mb-4">
                  {locale === 'es' ? '13. Contacto' : locale === 'en' ? '13. Contact' : '13. Contato'}
                </h2>
                <p className="text-gray-700 leading-relaxed mb-4">
                  {locale === 'es'
                    ? 'Si tiene preguntas sobre esta Política de Privacidad o nuestras prácticas de datos, contáctenos:'
                    : locale === 'en'
                    ? 'If you have questions about this Privacy Policy or our data practices, contact us:'
                    : 'Se você tiver dúvidas sobre esta Política de Privacidade ou nossas práticas de dados, entre em contato conosco:'
                  }
                </p>
                <div className="bg-gray-50 p-4 rounded-lg">
                  <p className="text-gray-700"><strong>{locale === 'es' ? 'Email:' : locale === 'en' ? 'Email:' : 'Email:'}</strong> privacy@innexar.app</p>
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