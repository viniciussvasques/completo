import { NextRequest, NextResponse } from 'next/server'

export async function POST(request: NextRequest) {
  try {
    const body = await request.json()
    const { name, email, phone, company, message } = body

    // Validar que temos pelo menos email ou telefone
    if (!email && !phone) {
      return NextResponse.json(
        { error: 'Email ou telefone é obrigatório' },
        { status: 400 }
      )
    }

    const crmApiUrl = process.env.CRM_API_URL || 'https://api.sales.innexar.app'
    const apiToken = process.env.CRM_API_TOKEN || process.env.EXTERNAL_API_TOKEN || ''

    if (!apiToken) {
      console.error('CRM_API_TOKEN não configurado')
      return NextResponse.json(
        { error: 'Configuração do CRM não encontrada' },
        { status: 500 }
      )
    }

    const leadData = {
      name: name || 'Visitante do Site',
      email: email || '',
      phone: phone || '',
      company: company || '',
      message: message || 'Lead capturado através do chat do site',
      source: 'website_chat',
    }

    const response = await fetch(`${crmApiUrl}/api/external/web-to-lead`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-API-Token': apiToken,
      },
      body: JSON.stringify(leadData),
    })

    if (!response.ok) {
      const errorText = await response.text()
      console.error('Erro ao capturar lead no CRM:', errorText)
      return NextResponse.json(
        { error: 'Erro ao enviar lead para o CRM', details: errorText },
        { status: response.status }
      )
    }

    const data = await response.json()
    return NextResponse.json({
      success: true,
      contact_id: data.contact_id,
      message: data.message || 'Lead capturado com sucesso'
    })

  } catch (error: any) {
    console.error('Erro ao processar captura de lead:', error)
    return NextResponse.json(
      {
        error: 'Erro ao processar lead',
        details: process.env.NODE_ENV === 'development' ? error.message : undefined
      },
      { status: 500 }
    )
  }
}


