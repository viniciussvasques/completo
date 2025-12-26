'use client'

import React from 'react'

export default function AIConfigPage() {
  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-3xl font-bold text-gray-900">Configuração de IA</h2>
          <p className="text-gray-600 mt-2">Gerencie os modelos de IA disponíveis para o sistema</p>
        </div>
      </div>

      <div className="bg-white rounded-lg shadow p-12 text-center">
        <div className="text-6xl mb-4">��</div>
        <h3 className="text-xl font-semibold mb-2">Sistema de Configuração de IA</h3>
        <p className="text-gray-600 mb-6">
          Interface completa para configuração de APIs de IA em desenvolvimento.
        </p>
        <div className="text-sm text-gray-500">
          Funcionalidades implementadas:
          <ul className="mt-2 space-y-1">
            <li>✅ Backend API para configurações</li>
            <li>✅ Suporte a múltiplos providers (OpenAI, Groq, Anthropic, Google)</li>
            <li>✅ Persistência segura no banco de dados</li>
            <li>✅ Teste automático de conectividade</li>
            <li>🔄 Interface frontend em finalização</li>
          </ul>
        </div>
      </div>
    </div>
  )
}
