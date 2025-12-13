'use client'

import React, { useState, useEffect } from 'react'
import api from '@/lib/api'
import { toast } from '@/components/Toast'
import Button from '@/components/Button'
import Input from '@/components/Input'
import { useLanguage } from '@/contexts/LanguageContext'

interface LeadFinderConfig {
  id?: number
  provider: string
  api_key?: string
  api_secret?: string
  base_url?: string
  is_active: boolean
  status: string
  config?: Record<string, any>
  created_at?: string
  updated_at?: string
  last_tested_at?: string
  last_error?: string
}

const PROVIDERS = [
  {
    value: 'google_maps',
    label: 'Google Maps Places API',
    description: 'Busca de estabelecimentos e empresas no Google Maps',
    docs_url: 'https://developers.google.com/maps/documentation/places/web-service'
  },
  {
    value: 'linkedin',
    label: 'LinkedIn API',
    description: 'Busca de perfis e empresas no LinkedIn',
    docs_url: 'https://docs.microsoft.com/en-us/linkedin/'
  },
  {
    value: 'facebook',
    label: 'Facebook Business API',
    description: 'Busca de páginas de negócios no Facebook',
    docs_url: 'https://developers.facebook.com/docs/graph-api'
  },
  {
    value: 'yelp',
    label: 'Yelp Fusion API',
    description: 'Busca de negócios e avaliações no Yelp',
    docs_url: 'https://www.yelp.com/developers/documentation/v3'
  },
  {
    value: 'foursquare',
    label: 'Foursquare Places API',
    description: 'Busca de lugares e estabelecimentos',
    docs_url: 'https://developer.foursquare.com/docs'
  },
  {
    value: 'clearbit',
    label: 'Clearbit Enrichment API',
    description: 'Enriquecimento de dados de empresas',
    docs_url: 'https://clearbit.com/docs'
  },
  {
    value: 'hunter',
    label: 'Hunter.io API',
    description: 'Busca de emails e informações de contato',
    docs_url: 'https://hunter.io/api-documentation'
  },
  {
    value: 'apollo',
    label: 'Apollo.io API',
    description: 'Busca de leads e informações de contato',
    docs_url: 'https://apolloio.github.io/apollo-api-docs/'
  },
  {
    value: 'zoominfo',
    label: 'ZoomInfo API',
    description: 'Busca de informações de empresas e contatos',
    docs_url: 'https://developer.zoominfo.com/'
  }
]

export default function LeadFinderConfigPage() {
  const { t } = useLanguage()
  const [configs, setConfigs] = useState<Record<string, LeadFinderConfig>>({})
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState<Record<string, boolean>>({})
  const [testing, setTesting] = useState<Record<string, boolean>>({})
  const [formData, setFormData] = useState<Record<string, LeadFinderConfig>>({})

  useEffect(() => {
    loadConfigs()
  }, [])

  const loadConfigs = async () => {
    try {
      setLoading(true)
      const response = await api.get('/api/lead-finder-config/')
      const configsMap: Record<string, LeadFinderConfig> = {}
      
      response.data.forEach((config: LeadFinderConfig) => {
        configsMap[config.provider] = config
        formData[config.provider] = { ...config }
      })
      
      setConfigs(configsMap)
      setFormData({ ...formData, ...configsMap })
    } catch (error: any) {
      console.error('Erro ao carregar configurações:', error)
      toast.error('Erro ao carregar configurações')
    } finally {
      setLoading(false)
    }
  }

  const handleSave = async (provider: string) => {
    try {
      setSaving({ ...saving, [provider]: true })
      const data = formData[provider] || {}
      
      await api.post('/api/lead-finder-config/', {
        provider,
        api_key: data.api_key || '',
        api_secret: data.api_secret || '',
        base_url: data.base_url || '',
        is_active: data.is_active || false,
        config: data.config || {}
      })
      
      toast.success('Configuração salva com sucesso')
      await loadConfigs()
    } catch (error: any) {
      console.error('Erro ao salvar configuração:', error)
      toast.error(error.response?.data?.detail || 'Erro ao salvar configuração')
    } finally {
      setSaving({ ...saving, [provider]: false })
    }
  }

  const handleTest = async (provider: string) => {
    try {
      setTesting({ ...testing, [provider]: true })
      const response = await api.post(`/api/lead-finder-config/${provider}/test`)
      
      if (response.data.status === 'active') {
        toast.success('Conexão testada com sucesso')
      } else {
        toast.error(response.data.last_error || 'Erro ao testar conexão')
      }
      
      await loadConfigs()
    } catch (error: any) {
      console.error('Erro ao testar configuração:', error)
      toast.error(error.response?.data?.detail || 'Erro ao testar conexão')
    } finally {
      setTesting({ ...testing, [provider]: false })
    }
  }

  const updateFormData = (provider: string, field: string, value: any) => {
    setFormData({
      ...formData,
      [provider]: {
        ...formData[provider],
        [field]: value
      }
    })
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
      </div>
    )
  }

  return (
    <div>
      <div className="mb-6">
        <h2 className="text-3xl font-bold text-gray-900">Configuração de APIs - Busca de Leads</h2>
        <p className="text-gray-600 mt-2">
          Configure as chaves de API para melhorar a qualidade dos resultados de busca
        </p>
      </div>

      <div className="space-y-6">
        {PROVIDERS.map(provider => {
          const config = configs[provider.value]
          const form = formData[provider.value] || {
            provider: provider.value,
            api_key: '',
            api_secret: '',
            base_url: '',
            is_active: false,
            config: {}
          }
          const hasConfig = !!config

          return (
            <div key={provider.value} className="bg-white rounded-lg shadow p-6">
              <div className="flex items-start justify-between mb-4">
                <div>
                  <h3 className="text-xl font-semibold">{provider.label}</h3>
                  <p className="text-gray-600 text-sm mt-1">{provider.description}</p>
                  {provider.docs_url && (
                    <a
                      href={provider.docs_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-primary text-sm hover:underline mt-1 inline-block"
                    >
                      Ver documentação →
                    </a>
                  )}
                </div>
                <div className="flex items-center gap-2">
                  {config && (
                    <span
                      className={`px-3 py-1 rounded-full text-xs font-medium ${
                        config.status === 'active'
                          ? 'bg-green-100 text-green-800'
                          : config.status === 'error'
                          ? 'bg-red-100 text-red-800'
                          : 'bg-gray-100 text-gray-800'
                      }`}
                    >
                      {config.status === 'active' ? 'Ativo' : config.status === 'error' ? 'Erro' : 'Inativo'}
                    </span>
                  )}
                  {config?.last_tested_at && (
                    <span className="text-xs text-gray-500">
                      Testado: {new Date(config.last_tested_at).toLocaleDateString()}
                    </span>
                  )}
                </div>
              </div>

              {config?.last_error && (
                <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded text-sm text-red-800">
                  <strong>Último erro:</strong> {config.last_error}
                </div>
              )}

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                <div>
                  <Input
                    label="API Key"
                    type="password"
                    value={form.api_key || ''}
                    onChange={(e) => updateFormData(provider.value, 'api_key', e.target.value)}
                    placeholder="Digite a chave de API"
                  />
                </div>
                <div>
                  <Input
                    label="API Secret (se necessário)"
                    type="password"
                    value={form.api_secret || ''}
                    onChange={(e) => updateFormData(provider.value, 'api_secret', e.target.value)}
                    placeholder="Digite o secret (opcional)"
                  />
                </div>
              </div>

              <div className="mb-4">
                <Input
                  label="URL Base (opcional)"
                  value={form.base_url || ''}
                  onChange={(e) => updateFormData(provider.value, 'base_url', e.target.value)}
                  placeholder="https://api.example.com"
                />
              </div>

              <div className="mb-4">
                <label className="flex items-center gap-2">
                  <input
                    type="checkbox"
                    checked={form.is_active || false}
                    onChange={(e) => updateFormData(provider.value, 'is_active', e.target.checked)}
                    className="rounded"
                  />
                  <span className="text-sm text-gray-700">Ativar esta API</span>
                </label>
              </div>

              <div className="flex gap-2">
                <Button
                  onClick={() => handleSave(provider.value)}
                  disabled={saving[provider.value]}
                  variant="primary"
                >
                  {saving[provider.value] ? 'Salvando...' : 'Salvar Configuração'}
                </Button>
                {hasConfig && form.api_key && (
                  <Button
                    onClick={() => handleTest(provider.value)}
                    disabled={testing[provider.value]}
                    variant="outline"
                  >
                    {testing[provider.value] ? 'Testando...' : 'Testar Conexão'}
                  </Button>
                )}
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}

