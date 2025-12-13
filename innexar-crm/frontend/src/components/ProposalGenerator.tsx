'use client'

import React, { useState } from 'react'
import api from '@/lib/api'
import { toast } from '@/components/Toast'
import Button from '@/components/Button'
import Modal from '@/components/Modal'
import { useLanguage } from '@/contexts/LanguageContext'

interface ProposalGeneratorProps {
  opportunityId: number
  opportunityName: string
  onProposalGenerated?: (proposalId: number) => void
  onClose?: () => void
}

export default function ProposalGenerator({
  opportunityId,
  opportunityName,
  onProposalGenerated,
  onClose
}: ProposalGeneratorProps) {
  const { t } = useLanguage()
  const [loading, setLoading] = useState(false)
  const [showModal, setShowModal] = useState(true)
  const [formData, setFormData] = useState({
    template_type: 'standard',
    include_pricing: true,
    custom_notes: ''
  })
  const [generatedProposal, setGeneratedProposal] = useState<any>(null)

  const handleGenerate = async () => {
    setLoading(true)
    try {
      const response = await api.post('/api/ai-proposal', {
        opportunity_id: opportunityId,
        template_type: formData.template_type,
        include_pricing: formData.include_pricing,
        custom_notes: formData.custom_notes || undefined
      })

      setGeneratedProposal(response.data)
      toast.success('Proposta gerada com sucesso!')
      
      if (onProposalGenerated) {
        onProposalGenerated(response.data.id)
      }
    } catch (error: any) {
      console.error('Erro ao gerar proposta:', error)
      toast.error(error.response?.data?.detail || 'Erro ao gerar proposta')
    } finally {
      setLoading(false)
    }
  }

  const handleClose = () => {
    setShowModal(false)
    if (onClose) {
      onClose()
    }
  }

  const handleEdit = () => {
    // Abrir editor de proposta (implementar depois)
    toast.info('Editor de proposta em desenvolvimento')
  }

  const handleDownload = () => {
    // Implementar download de PDF (implementar depois)
    toast.info('Download de PDF em desenvolvimento')
  }

  if (generatedProposal) {
    return (
      <Modal isOpen={showModal} onClose={handleClose} title="Proposta Gerada">
        <div className="space-y-4">
          <div className="bg-green-50 border border-green-200 rounded-lg p-4">
            <p className="text-green-800 font-medium">Proposta gerada com sucesso!</p>
            <p className="text-green-600 text-sm mt-1">Você pode editar, visualizar ou marcar como enviada.</p>
          </div>

          <div className="max-h-96 overflow-y-auto border rounded-lg p-4 bg-gray-50">
            <div className="prose max-w-none">
              <pre className="whitespace-pre-wrap text-sm">{generatedProposal.content}</pre>
            </div>
          </div>

          <div className="flex gap-2 justify-end">
            <Button variant="outline" onClick={handleEdit}>
              Editar
            </Button>
            <Button variant="outline" onClick={handleDownload}>
              Download PDF
            </Button>
            <Button onClick={handleClose}>
              Fechar
            </Button>
          </div>
        </div>
      </Modal>
    )
  }

  return (
    <Modal isOpen={showModal} onClose={handleClose} title="Gerar Proposta com IA">
      <div className="space-y-4">
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <p className="text-blue-800 font-medium">Oportunidade: {opportunityName}</p>
          <p className="text-blue-600 text-sm mt-1">
            A IA irá gerar uma proposta comercial completa baseada nos dados da oportunidade.
          </p>
        </div>

        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Tipo de Template
            </label>
            <select
              value={formData.template_type}
              onChange={(e) => setFormData({ ...formData, template_type: e.target.value })}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary"
            >
              <option value="standard">Padrão</option>
              <option value="detailed">Detalhado</option>
              <option value="simple">Simples</option>
            </select>
          </div>

          <div className="flex items-center">
            <input
              type="checkbox"
              id="include_pricing"
              checked={formData.include_pricing}
              onChange={(e) => setFormData({ ...formData, include_pricing: e.target.checked })}
              className="h-4 w-4 text-primary focus:ring-primary border-gray-300 rounded"
            />
            <label htmlFor="include_pricing" className="ml-2 block text-sm text-gray-700">
              Incluir informações de preço
            </label>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Notas Adicionais (opcional)
            </label>
            <textarea
              value={formData.custom_notes}
              onChange={(e) => setFormData({ ...formData, custom_notes: e.target.value })}
              placeholder="Adicione informações adicionais que devem ser incluídas na proposta..."
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary resize-none"
              rows={4}
            />
          </div>
        </div>

        <div className="flex gap-2 justify-end">
          <Button variant="outline" onClick={handleClose} disabled={loading}>
            Cancelar
          </Button>
          <Button onClick={handleGenerate} disabled={loading}>
            {loading ? 'Gerando...' : 'Gerar Proposta'}
          </Button>
        </div>
      </div>
    </Modal>
  )
}

