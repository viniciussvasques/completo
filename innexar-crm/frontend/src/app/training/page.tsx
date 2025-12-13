'use client'

import React, { useState, useEffect } from 'react'
import { useLanguage } from '@/contexts/LanguageContext'
import Button from '@/components/Button'
import api from '@/lib/api'
import { toast } from '@/components/Toast'

interface TrainingSection {
  id: number
  title: string
  slug: string
  icon: string
  order: number
  content: string
  section_metadata?: any
}

interface SectionProgress {
  id: number
  section_id: number
  section: TrainingSection
  completed: boolean
  completed_at: string | null
  time_spent_minutes: number
  notes: string | null
  quiz_score: number | null
}

interface UserProgress {
  total_sections: number
  completed_sections: number
  progress_percentage: number
  sections: SectionProgress[]
}

export default function TrainingPage() {
  const { t } = useLanguage()
  const [sections, setSections] = useState<TrainingSection[]>([])
  const [activeSection, setActiveSection] = useState<string | null>(null)
  const [currentSection, setCurrentSection] = useState<TrainingSection | null>(null)
  const [progress, setProgress] = useState<UserProgress | null>(null)
  const [loading, setLoading] = useState(true)
  const [savingProgress, setSavingProgress] = useState(false)

  useEffect(() => {
    loadSections()
    loadProgress()
  }, [])

  useEffect(() => {
    if (activeSection && sections.length > 0) {
      loadSectionContent(activeSection)
    }
  }, [activeSection, sections])

  const loadSections = async () => {
    try {
      const response = await api.get('/api/training')
      const sectionsData = response.data.sort((a: TrainingSection, b: TrainingSection) => a.order - b.order)
      setSections(sectionsData)
      
      // Definir primeira seção como ativa
      if (sectionsData.length > 0 && !activeSection) {
        setActiveSection(sectionsData[0].slug)
      }
    } catch (error: any) {
      console.error('Erro ao carregar seções:', error)
      toast.error('Erro ao carregar conteúdo do curso')
    } finally {
      setLoading(false)
    }
  }

  const loadSectionContent = async (slug: string) => {
    try {
      const response = await api.get(`/api/training/sections/${slug}`)
      setCurrentSection(response.data)
    } catch (error: any) {
      console.error('Erro ao carregar seção:', error)
      toast.error('Erro ao carregar conteúdo da seção')
    }
  }

  const loadProgress = async () => {
    try {
      const response = await api.get('/api/training/progress')
      setProgress(response.data)
    } catch (error: any) {
      console.error('Erro ao carregar progresso:', error)
    }
  }

  const toggleSectionComplete = async (sectionId: number, currentlyCompleted: boolean) => {
    setSavingProgress(true)
    try {
      const section = sections.find(s => s.id === sectionId)
      if (!section) return

      await api.post('/api/training/progress', {
        section_id: sectionId,
        completed: !currentlyCompleted,
        time_spent_minutes: 0
      })

      await loadProgress()
      toast.success(currentlyCompleted ? 'Seção marcada como não concluída' : 'Seção concluída!')
    } catch (error: any) {
      console.error('Erro ao atualizar progresso:', error)
      toast.error('Erro ao salvar progresso')
    } finally {
      setSavingProgress(false)
    }
  }

  const isSectionCompleted = (sectionId: number): boolean => {
    if (!progress) return false
    const sectionProgress = progress.sections.find(p => p.section_id === sectionId)
    return sectionProgress?.completed || false
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Carregando conteúdo do curso...</p>
        </div>
      </div>
    )
  }

  const progressPercentage = progress ? progress.progress_percentage : 0

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 to-blue-800 text-white py-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <h1 className="text-4xl font-bold mb-2">🎓 Capacitação de Vendedores</h1>
          <p className="text-blue-100 text-lg">
            Aprenda tudo sobre a Innexar, nossos produtos e como vender com sucesso
          </p>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* Sidebar Navigation */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-lg shadow-md p-6 sticky top-4">
              <div className="mb-6">
                <h2 className="text-lg font-semibold mb-2">Progresso do Curso</h2>
                <div className="w-full bg-gray-200 rounded-full h-3 mb-2">
                  <div
                    className="bg-blue-600 h-3 rounded-full transition-all duration-300"
                    style={{ width: `${progressPercentage}%` }}
                  />
                </div>
                <p className="text-sm text-gray-600">
                  {progress?.completed_sections || 0} de {progress?.total_sections || sections.length} concluído
                </p>
                <p className="text-xs text-gray-500 mt-1">{progressPercentage.toFixed(0)}% completo</p>
              </div>

              <nav className="space-y-2">
                {sections.map((section) => {
                  const completed = isSectionCompleted(section.id)
                  return (
                    <button
                      key={section.id}
                      onClick={() => setActiveSection(section.slug)}
                      className={`w-full text-left px-4 py-3 rounded-lg transition-all flex items-center justify-between ${
                        activeSection === section.slug
                          ? 'bg-blue-50 text-blue-700 font-semibold border-l-4 border-blue-600'
                          : 'text-gray-700 hover:bg-gray-50'
                      }`}
                    >
                      <span className="flex items-center gap-2">
                        <span>{section.icon}</span>
                        <span>{section.title}</span>
                      </span>
                      {completed && (
                        <span className="text-green-500">✓</span>
                      )}
                    </button>
                  )
                })}
              </nav>
            </div>
          </div>

          {/* Main Content */}
          <div className="lg:col-span-3">
            <div className="bg-white rounded-lg shadow-md p-8">
              {currentSection ? (
                <>
                  <div className="flex items-center justify-between mb-6">
                    <h2 className="text-3xl font-bold text-gray-900">
                      {currentSection.icon} {currentSection.title}
                    </h2>
                    <Button
                      onClick={() => toggleSectionComplete(currentSection.id, isSectionCompleted(currentSection.id))}
                      variant={isSectionCompleted(currentSection.id) ? 'secondary' : 'primary'}
                      size="sm"
                      disabled={savingProgress}
                    >
                      {savingProgress ? 'Salvando...' : isSectionCompleted(currentSection.id) ? '✓ Concluído' : 'Marcar como Concluído'}
                    </Button>
                  </div>

                  {/* Renderizar conteúdo HTML */}
                  <div 
                    className="prose max-w-none"
                    dangerouslySetInnerHTML={{ __html: currentSection.content }}
                  />

                  {currentSection.section_metadata?.estimated_time_minutes && (
                    <div className="mt-6 bg-gray-50 p-4 rounded-lg">
                      <p className="text-sm text-gray-600">
                        <strong>Tempo estimado:</strong> {currentSection.section_metadata.estimated_time_minutes} minutos
                      </p>
                    </div>
                  )}
                </>
              ) : (
                <div className="text-center py-12">
                  <p className="text-gray-500">Selecione uma seção para começar</p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
