'use client'

import React, { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import api from '@/lib/api'
import { toast } from '@/components/Toast'
import Button from '@/components/Button'
import { useLanguage } from '@/contexts/LanguageContext'

interface PrioritizedLead {
  contact: {
    id: number
    name: string
    company: string | null
    email: string | null
    phone: string | null
    status: string
  }
  sentiment: {
    score: number
    engagement_score: number
    priority: string
    analyzed_at: string | null
  }
}

export default function PrioritizedLeadsPage() {
  const router = useRouter()
  const { t } = useLanguage()
  const [leads, setLeads] = useState<PrioritizedLead[]>([])
  const [loading, setLoading] = useState(true)
  const [priorityFilter, setPriorityFilter] = useState<string>('all')
  const [analyzingContact, setAnalyzingContact] = useState<number | null>(null)

  useEffect(() => {
    if (typeof window === 'undefined') return
    const token = localStorage.getItem('token')
    if (!token) {
      router.push('/login')
      return
    }
    loadPrioritizedLeads()
  }, [router, priorityFilter])

  const loadPrioritizedLeads = async () => {
    setLoading(true)
    try {
      const params = priorityFilter !== 'all' ? `?priority=${priorityFilter}` : ''
      const response = await api.get(`/api/ai-sentiment${params}`)
      setLeads(response.data.leads || [])
    } catch (error: any) {
      console.error('Erro ao carregar leads priorizados:', error)
      toast.error('Erro ao carregar leads priorizados')
    } finally {
      setLoading(false)
    }
  }

  const handleAnalyzeContact = async (contactId: number) => {
    setAnalyzingContact(contactId)
    try {
      await api.post(`/api/ai-sentiment/analyze-contact/${contactId}`)
      toast.success('Análise de sentimento realizada com sucesso!')
      loadPrioritizedLeads()
    } catch (error: any) {
      console.error('Erro ao analisar contato:', error)
      toast.error(error.response?.data?.detail || 'Erro ao analisar sentimento')
    } finally {
      setAnalyzingContact(null)
    }
  }

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'high':
        return 'bg-red-100 text-red-800 border-red-300'
      case 'medium':
        return 'bg-yellow-100 text-yellow-800 border-yellow-300'
      case 'low':
        return 'bg-gray-100 text-gray-800 border-gray-300'
      default:
        return 'bg-gray-100 text-gray-800 border-gray-300'
    }
  }

  const getPriorityLabel = (priority: string) => {
    switch (priority) {
      case 'high':
        return 'Alta Prioridade'
      case 'medium':
        return 'Média Prioridade'
      case 'low':
        return 'Baixa Prioridade'
      default:
        return priority
    }
  }

  const getSentimentColor = (score: number) => {
    if (score >= 0.5) return 'text-green-600'
    if (score >= 0) return 'text-yellow-600'
    return 'text-red-600'
  }

  if (loading) {
    return (
      <div className="space-y-4">
        <div className="h-8 bg-gray-200 rounded w-48 animate-pulse"></div>
        <div className="bg-white rounded-lg shadow p-6">
          <div className="space-y-3">
            {[1, 2, 3, 4, 5].map(i => (
              <div key={i} className="h-12 bg-gray-100 rounded animate-pulse"></div>
            ))}
          </div>
        </div>
      </div>
    )
  }

  return (
    <div>
      <div className="mb-6 flex justify-between items-center">
        <div>
          <h2 className="text-3xl font-bold text-gray-900">Leads Priorizados</h2>
          <p className="text-gray-600 mt-2">
            Leads classificados por análise de sentimento e engajamento
          </p>
        </div>
      </div>

      {/* Filtros */}
      <div className="mb-6 bg-white rounded-lg shadow p-4">
        <div className="flex items-center gap-4">
          <label className="text-sm font-medium text-gray-700">Filtrar por Prioridade:</label>
          <select
            value={priorityFilter}
            onChange={(e) => setPriorityFilter(e.target.value)}
            className="px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary"
          >
            <option value="all">Todas</option>
            <option value="high">Alta</option>
            <option value="medium">Média</option>
            <option value="low">Baixa</option>
          </select>
        </div>
      </div>

      {/* Lista de Leads */}
      <div className="bg-white rounded-lg shadow overflow-hidden">
        {leads.length === 0 ? (
          <div className="text-center py-12">
            <p className="text-gray-500">Nenhum lead priorizado encontrado.</p>
            <p className="text-gray-400 text-sm mt-2">
              Analise contatos para gerar priorizações automáticas.
            </p>
          </div>
        ) : (
          <div className="divide-y divide-gray-200">
            {leads.map((lead) => (
              <div key={lead.contact.id} className="p-6 hover:bg-gray-50 transition-colors">
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <h3 className="text-lg font-semibold text-gray-900">
                        {lead.contact.name}
                      </h3>
                      <span className={`px-3 py-1 rounded-full text-xs font-medium border ${getPriorityColor(lead.sentiment.priority)}`}>
                        {getPriorityLabel(lead.sentiment.priority)}
                      </span>
                    </div>
                    
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-4">
                      <div>
                        <p className="text-xs text-gray-500 mb-1">Empresa</p>
                        <p className="text-sm font-medium text-gray-900">
                          {lead.contact.company || '-'}
                        </p>
                      </div>
                      <div>
                        <p className="text-xs text-gray-500 mb-1">Engajamento</p>
                        <p className="text-sm font-medium text-gray-900">
                          {lead.sentiment.engagement_score}/100
                        </p>
                      </div>
                      <div>
                        <p className="text-xs text-gray-500 mb-1">Sentimento</p>
                        <p className={`text-sm font-medium ${getSentimentColor(lead.sentiment.score)}`}>
                          {lead.sentiment.score >= 0.5 ? 'Positivo' : lead.sentiment.score >= 0 ? 'Neutro' : 'Negativo'}
                          {' '}({lead.sentiment.score.toFixed(2)})
                        </p>
                      </div>
                      <div>
                        <p className="text-xs text-gray-500 mb-1">Email</p>
                        <p className="text-sm text-gray-900">
                          {lead.contact.email || '-'}
                        </p>
                      </div>
                    </div>
                  </div>

                  <div className="ml-4 flex flex-col gap-2">
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => handleAnalyzeContact(lead.contact.id)}
                      disabled={analyzingContact === lead.contact.id}
                    >
                      {analyzingContact === lead.contact.id ? 'Analisando...' : 'Re-analisar'}
                    </Button>
                    <Button
                      size="sm"
                      onClick={() => router.push(`/contacts/${lead.contact.id}`)}
                    >
                      Ver Detalhes
                    </Button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

