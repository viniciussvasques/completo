'use client'

import React, { useState } from 'react'
import { useRouter } from 'next/navigation'
import api from '@/lib/api'
import { toast } from '@/components/Toast'
import Button from '@/components/Button'
import Input from '@/components/Input'
import Select from '@/components/Select'
import { useLanguage } from '@/contexts/LanguageContext'

interface Lead {
  name: string
  company?: string
  address?: string
  phone?: string
  email?: string
  website?: string
  rating?: number
  reviews?: number
  category?: string
  source: string
  raw_data?: any
}

export default function LeadFinderPage() {
  const router = useRouter()
  const { t } = useLanguage()
  const [searchParams, setSearchParams] = useState({
    query: '',
    location: '',
    source: 'google_maps',
    max_results: '20'
  })
  const [leads, setLeads] = useState<Lead[]>([])
  const [loading, setLoading] = useState(false)
  const [selectedLeads, setSelectedLeads] = useState<Set<number>>(new Set())
  const [saving, setSaving] = useState(false)

  const handleSearch = async () => {
    if (!searchParams.query.trim()) {
      toast.error('Digite um termo de busca')
      return
    }

    setLoading(true)
    setLeads([])
    setSelectedLeads(new Set())

    try {
      const response = await api.post('/api/lead-finder/search', {
        query: searchParams.query,
        location: searchParams.location,
        source: searchParams.source,
        max_results: parseInt(searchParams.max_results)
      })

      if (response.data && response.data.leads) {
        setLeads(response.data.leads)
        toast.success(`${response.data.leads.length} leads encontrados`)
      } else {
        toast.error('Nenhum lead encontrado')
      }
    } catch (error: any) {
      console.error('Erro ao buscar leads:', error)
      toast.error(error.response?.data?.detail || 'Erro ao buscar leads')
    } finally {
      setLoading(false)
    }
  }

  const toggleLeadSelection = (index: number) => {
    const newSelected = new Set(selectedLeads)
    if (newSelected.has(index)) {
      newSelected.delete(index)
    } else {
      newSelected.add(index)
    }
    setSelectedLeads(newSelected)
  }

  const selectAll = () => {
    setSelectedLeads(new Set(leads.map((_, i) => i)))
  }

  const deselectAll = () => {
    setSelectedLeads(new Set())
  }

  const handleSaveLeads = async () => {
    if (selectedLeads.size === 0) {
      toast.error('Selecione pelo menos um lead para salvar')
      return
    }

    setSaving(true)
    try {
      const leadsToSave = Array.from(selectedLeads).map(i => leads[i])
      const response = await api.post('/api/lead-finder/save', {
        leads: leadsToSave
      })

      toast.success(`${response.data.saved} leads salvos com sucesso`)
      setSelectedLeads(new Set())
      
      // Remover leads salvos da lista
      const remainingLeads = leads.filter((_, i) => !selectedLeads.has(i))
      setLeads(remainingLeads)
    } catch (error: any) {
      console.error('Erro ao salvar leads:', error)
      toast.error(error.response?.data?.detail || 'Erro ao salvar leads')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div>
      <div className="mb-6">
        <h2 className="text-3xl font-bold text-gray-900">Busca de Leads</h2>
        <p className="text-gray-600 mt-2">Encontre leads automaticamente no Google Maps e outras fontes</p>
      </div>

      {/* Formulário de Busca */}
      <div className="bg-white rounded-lg shadow p-6 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
          <div>
            <Input
              label="Termo de Busca"
              value={searchParams.query}
              onChange={(e) => setSearchParams({ ...searchParams, query: e.target.value })}
              placeholder="Ex: restaurantes, empresas de tecnologia, clínicas..."
            />
          </div>
          <div>
            <Input
              label="Localização"
              value={searchParams.location}
              onChange={(e) => setSearchParams({ ...searchParams, location: e.target.value })}
              placeholder="Ex: São Paulo, Brasil"
            />
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
          <div>
            <Select
              label="Fonte"
              value={searchParams.source}
              onChange={(e) => setSearchParams({ ...searchParams, source: e.target.value })}
              options={[
                { value: 'google_maps', label: 'Google Maps' },
                { value: 'web_search', label: 'Busca Web' },
                { value: 'linkedin', label: 'LinkedIn (em breve)' },
                { value: 'all', label: 'Todas as Fontes' }
              ]}
            />
          </div>
          <div>
            <Select
              label="Máximo de Resultados"
              value={searchParams.max_results}
              onChange={(e) => setSearchParams({ ...searchParams, max_results: e.target.value })}
              options={[
                { value: '10', label: '10' },
                { value: '20', label: '20' },
                { value: '50', label: '50' },
                { value: '100', label: '100' }
              ]}
            />
          </div>
        </div>

        <Button
          onClick={handleSearch}
          disabled={loading}
          className="w-full md:w-auto"
        >
          {loading ? 'Buscando...' : 'Buscar Leads'}
        </Button>
      </div>

      {/* Resultados */}
      {leads.length > 0 && (
        <div className="bg-white rounded-lg shadow">
          <div className="p-4 border-b flex justify-between items-center">
            <div>
              <h3 className="text-lg font-semibold">
                {leads.length} Leads Encontrados
              </h3>
              <p className="text-sm text-gray-500">
                {selectedLeads.size} selecionados
              </p>
            </div>
            <div className="flex gap-2">
              <Button
                variant="outline"
                size="sm"
                onClick={selectAll}
              >
                Selecionar Todos
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={deselectAll}
              >
                Desmarcar Todos
              </Button>
              <Button
                onClick={handleSaveLeads}
                disabled={selectedLeads.size === 0 || saving}
                size="sm"
              >
                {saving ? 'Salvando...' : `Salvar ${selectedLeads.size} Lead(s)`}
              </Button>
            </div>
          </div>

          <div className="divide-y">
            {leads.map((lead, index) => (
              <div
                key={index}
                className={`p-4 hover:bg-gray-50 cursor-pointer ${
                  selectedLeads.has(index) ? 'bg-blue-50' : ''
                }`}
                onClick={() => toggleLeadSelection(index)}
              >
                <div className="flex items-start gap-4">
                  <input
                    type="checkbox"
                    checked={selectedLeads.has(index)}
                    onChange={() => toggleLeadSelection(index)}
                    className="mt-1"
                    onClick={(e) => e.stopPropagation()}
                  />
                  <div className="flex-1">
                    <div className="flex items-start justify-between">
                      <div>
                        <h4 className="font-semibold text-lg">{lead.name}</h4>
                        {lead.company && (
                          <p className="text-gray-600">{lead.company}</p>
                        )}
                      </div>
                      <span className="px-2 py-1 text-xs bg-gray-100 rounded">
                        {lead.source}
                      </span>
                    </div>

                    <div className="mt-2 grid grid-cols-1 md:grid-cols-2 gap-2 text-sm text-gray-600">
                      {lead.address && (
                        <div>
                          <span className="font-medium">Endereço:</span> {lead.address}
                        </div>
                      )}
                      {lead.phone && (
                        <div>
                          <span className="font-medium">Telefone:</span> {lead.phone}
                        </div>
                      )}
                      {lead.email && (
                        <div>
                          <span className="font-medium">Email:</span> {lead.email}
                        </div>
                      )}
                      {lead.website && (
                        <div>
                          <span className="font-medium">Site:</span>{' '}
                          <a
                            href={lead.website}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-primary hover:underline"
                            onClick={(e) => e.stopPropagation()}
                          >
                            {lead.website}
                          </a>
                        </div>
                      )}
                      {lead.rating && (
                        <div>
                          <span className="font-medium">Avaliação:</span>{' '}
                          {lead.rating.toFixed(1)} ⭐ ({lead.reviews || 0} avaliações)
                        </div>
                      )}
                      {lead.category && (
                        <div>
                          <span className="font-medium">Categoria:</span> {lead.category}
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {loading && (
        <div className="text-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto"></div>
          <p className="mt-4 text-gray-600">Buscando leads...</p>
        </div>
      )}

      {!loading && leads.length === 0 && searchParams.query && (
        <div className="text-center py-12 bg-white rounded-lg shadow">
          <p className="text-gray-500">Nenhum lead encontrado. Tente outros termos de busca.</p>
        </div>
      )}
    </div>
  )
}

