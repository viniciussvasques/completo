'use client'

import React from 'react'
import Modal from './Modal'
import Button from './Button'
import { useLanguage } from '@/contexts/LanguageContext'

interface Action {
  id: string
  type: 'create_lead' | 'create_quote' | 'schedule_meeting' | 'update_lead' | 'create_opportunity'
  data: Record<string, any>
}

interface ActionConfirmationModalProps {
  isOpen: boolean
  action: Action | null
  onConfirm: () => void
  onCancel: () => void
  loading?: boolean
}

export default function ActionConfirmationModal({
  isOpen,
  action,
  onConfirm,
  onCancel,
  loading = false
}: ActionConfirmationModalProps) {
  const { t } = useLanguage()

  if (!action) return null

  const getActionDescription = (action: Action) => {
    switch (action.type) {
      case 'create_lead':
        return {
          title: 'Confirmar criação de lead',
          description: `Criar lead para ${action.data.name || 'Nome não informado'}`,
          details: [
            `Nome: ${action.data.name || 'N/A'}`,
            `Email: ${action.data.email || 'N/A'}`,
            `Telefone: ${action.data.phone || 'N/A'}`,
            `Empresa: ${action.data.company || 'N/A'}`
          ].filter(line => !line.includes('N/A'))
        }
      case 'create_quote':
        return {
          title: 'Confirmar criação de orçamento',
          description: `Criar orçamento para "${action.data.project_description || 'Projeto não informado'}"`,
          details: [
            `Descrição: ${action.data.project_description || 'N/A'}`,
            `Faixa de orçamento: ${action.data.budget_range || 'N/A'}`,
            `Prazo: ${action.data.timeline || 'N/A'}`
          ].filter(line => !line.includes('N/A'))
        }
      case 'schedule_meeting':
        return {
          title: 'Confirmar agendamento de reunião',
          description: `Agendar reunião com o contato ID ${action.data.contact_id || 'N/A'}`,
          details: [
            `Contato ID: ${action.data.contact_id || 'N/A'}`,
            `Data preferida: ${action.data.preferred_date || 'N/A'}`,
            `Tópico: ${action.data.topic || 'Reunião agendada via IA'}`
          ].filter(line => !line.includes('N/A'))
        }
      case 'update_lead':
        return {
          title: 'Confirmar atualização de lead',
          description: 'Atualizar informações do lead',
          details: Object.entries(action.data).map(([key, value]) => `${key}: ${value}`)
        }
      case 'create_opportunity':
        return {
          title: 'Confirmar criação de oportunidade',
          description: `Criar oportunidade de ${action.data.value ? `R$ ${action.data.value}` : 'valor não informado'}`,
          details: [
            `Nome: ${action.data.name || 'N/A'}`,
            `Valor: R$ ${action.data.value || 'N/A'}`,
            `Estágio: ${action.data.stage || 'N/A'}`
          ].filter(line => !line.includes('N/A'))
        }
      default:
        return {
          title: 'Confirmar ação',
          description: `Executar ação do tipo: ${action.type}`,
          details: Object.entries(action.data).map(([key, value]) => `${key}: ${value}`)
        }
    }
  }

  const actionInfo = getActionDescription(action)

  return (
    <Modal
      isOpen={isOpen}
      onClose={onCancel}
      title={actionInfo.title}
      size="md"
    >
      <div className="space-y-4">
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <div className="flex items-start">
            <div className="flex-shrink-0">
              <svg className="h-5 w-5 text-blue-400" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd" />
              </svg>
            </div>
            <div className="ml-3">
              <h3 className="text-sm font-medium text-blue-800">
                Revisar ação
              </h3>
              <div className="mt-2 text-sm text-blue-700">
                <p>{actionInfo.description}</p>
              </div>
            </div>
          </div>
        </div>

        <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
          <h4 className="text-sm font-medium text-gray-900 mb-2">Detalhes da ação:</h4>
          <ul className="text-sm text-gray-700 space-y-1">
            {actionInfo.details.map((detail, index) => (
              <li key={index} className="flex items-start">
                <span className="text-gray-400 mr-2">•</span>
                {detail}
              </li>
            ))}
          </ul>
        </div>

        <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
          <div className="flex items-start">
            <div className="flex-shrink-0">
              <svg className="h-5 w-5 text-yellow-400" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
              </svg>
            </div>
            <div className="ml-3">
              <h3 className="text-sm font-medium text-yellow-800">
                Atenção
              </h3>
              <div className="mt-2 text-sm text-yellow-700">
                <p>
                  Esta ação será executada no sistema. Verifique se os dados estão corretos antes de confirmar.
                </p>
              </div>
            </div>
          </div>
        </div>

        <div className="flex justify-end space-x-3 pt-4 border-t">
          <Button
            variant="secondary"
            onClick={onCancel}
            disabled={loading}
          >
            Cancelar
          </Button>
          <Button
            onClick={onConfirm}
            disabled={loading}
            loading={loading}
          >
            {loading ? 'Executando...' : 'Confirmar e Executar'}
          </Button>
        </div>
      </div>
    </Modal>
  )
}
