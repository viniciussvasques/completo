'use client'

import React, { useState, useRef, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import api from '@/lib/api'
import { toast } from '@/components/Toast'
import Button from '@/components/Button'
import ActionConfirmationModal from '@/components/ActionConfirmationModal'
import { useLanguage } from '@/contexts/LanguageContext'

interface Message {
  id: string
  content: string
  role: 'user' | 'assistant'
  timestamp: string
}

interface PendingAction {
  id: string
  type: string
  data: Record<string, any>
  queue_id?: string
}

export default function AIPage() {
  const router = useRouter()
  const { t } = useLanguage()
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [user, setUser] = useState<any>(null)
  const [pendingActions, setPendingActions] = useState<PendingAction[]>([])
  const [confirmationModal, setConfirmationModal] = useState<{
    isOpen: boolean
    action: PendingAction | null
  }>({ isOpen: false, action: null })
  const [confirmingAction, setConfirmingAction] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  useEffect(() => {
    if (typeof window === 'undefined') return
    const token = localStorage.getItem('token')
    const userStr = localStorage.getItem('user')
    if (!token) {
      router.push('/login')
      return
    }
    if (userStr) {
      try {
        setUser(JSON.parse(userStr))
      } catch (error) {
        console.error('Erro ao parsear usuário:', error)
      }
    }
    // Carregar histórico do chat
    loadChatHistory()
  }, [router])

  const loadChatHistory = async () => {
    try {
      const response = await api.get('/api/ai/chat/history?limit=50')
      if (response.data && response.data.length > 0) {
        setMessages(response.data.map((msg: any) => ({
          id: msg.id.toString(),
          content: msg.content,
          role: msg.role,
          timestamp: msg.created_at
        })))
      }
    } catch (error) {
      console.error('Erro ao carregar histórico:', error)
      // Não mostrar erro, apenas continuar sem histórico
    }
  }

  const handleSendMessage = async () => {
    if (!input.trim()) return

    const userMessage: Message = {
      id: Date.now().toString(),
      content: input,
      role: 'user',
      timestamp: new Date().toISOString()
    }

    setMessages(prev => [...prev, userMessage])
    setInput('')
    setLoading(true)

    try {
      const response = await api.post('/api/ai/chat', {
        prompt: input,
        context: {
          user_role: 'vendedor', // TODO: pegar do contexto do usuário
          conversation_history: messages.slice(-5) // últimos 5 mensagens para contexto
        }
      })

      const aiMessage: Message = {
        id: (Date.now() + 1).toString(),
        content: response.data.response,
        role: 'assistant',
        timestamp: response.data.timestamp
      }

      setMessages(prev => [...prev, aiMessage])

      // Handle new architecture response with queued actions
      if (response.data.actions_queued && response.data.queued_actions) {
        const newPendingActions = response.data.queued_actions
          .filter((action: any) => !action.queued) // Only show actions that need confirmation
          .map((action: any) => ({
            id: action.action_id,
            type: action.type,
            data: action.data,
            queue_id: action.queue_id
          }))

        if (newPendingActions.length > 0) {
          setPendingActions(prev => [...prev, ...newPendingActions])

          // Show first action for confirmation
          setConfirmationModal({
            isOpen: true,
            action: newPendingActions[0]
          })

          toast.info(t('ai.actionsQueued'))
        } else if (response.data.actions_queued > 0) {
          // All actions were auto-executed
          toast.success(t('ai.actionExecuted'))
        }
      }
      // Legacy response handling
      else if (response.data.action_executed) {
        toast.success(t('ai.actionExecuted'))
      }

    } catch (error) {
      console.error('Erro no chat com IA:', error)
      toast.error(t('ai.error'))
    } finally {
      setLoading(false)
    }
  }

  const handleConfirmAction = async () => {
    if (!confirmationModal.action) return

    setConfirmingAction(true)

    try {
      // Call action executor to execute the queued action
      const response = await api.post('/api/action-executor/execute-queued', {
        queue_id: confirmationModal.action.queue_id,
        action_id: confirmationModal.action.id
      })

      if (response.data.success) {
        toast.success(t('ai.actionConfirmed'))

        // Remove this action from pending actions
        setPendingActions(prev =>
          prev.filter(action => action.id !== confirmationModal.action!.id)
        )

        // Check if there are more pending actions
        const remainingActions = pendingActions.filter(
          action => action.id !== confirmationModal.action!.id
        )

        if (remainingActions.length > 0) {
          // Show next action
          setConfirmationModal({
            isOpen: true,
            action: remainingActions[0]
          })
        } else {
          // Close modal
          setConfirmationModal({ isOpen: false, action: null })
        }
      } else {
        throw new Error(response.data.error || 'Failed to execute action')
      }

    } catch (error) {
      console.error('Erro ao executar ação:', error)
      toast.error(t('ai.actionFailed'))
    } finally {
      setConfirmingAction(false)
    }
  }

  const handleCancelAction = () => {
    if (!confirmationModal.action) return

    toast.info(t('ai.actionCancelled'))

    // Remove this action from pending actions
    setPendingActions(prev =>
      prev.filter(action => action.id !== confirmationModal.action!.id)
    )

    // Check if there are more pending actions
    const remainingActions = pendingActions.filter(
      action => action.id !== confirmationModal.action!.id
    )

    if (remainingActions.length > 0) {
      // Show next action
      setConfirmationModal({
        isOpen: true,
        action: remainingActions[0]
      })
    } else {
      // Close modal
      setConfirmationModal({ isOpen: false, action: null })
    }
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSendMessage()
    }
  }

  const quickPrompts = [
    'Crie um contato para João Silva, email joao@empresa.com',
    'Crie uma oportunidade de R$ 50.000 para o cliente XYZ',
    'Analise minha performance de vendas deste mês',
    'Sugira estratégias para converter mais leads',
    'Crie uma tarefa para ligar para o cliente amanhã'
  ]

  return (
    <div className="flex flex-col h-[calc(100vh-8rem)]">
      <div className="mb-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-3xl font-bold text-gray-900">{t('ai.title')}</h2>
            <p className="text-gray-600 mt-2">{t('ai.description')}</p>
          </div>

          {/* Pending Actions Indicator */}
          {pendingActions.length > 0 && (
            <div className="bg-yellow-100 border border-yellow-300 rounded-lg px-4 py-2">
              <div className="flex items-center">
                <svg className="h-5 w-5 text-yellow-600 mr-2" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                </svg>
                <div>
                  <p className="text-sm font-medium text-yellow-800">
                    {pendingActions.length} {pendingActions.length === 1 ? 'ação pendente' : 'ações pendentes'}
                  </p>
                  <p className="text-xs text-yellow-600">
                    Confirmação necessária
                  </p>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      <div className="flex-1 flex gap-6">
        {/* Área de Chat */}
        <div className="flex-1 bg-white rounded-lg shadow flex flex-col">
          {/* Mensagens */}
          <div className="flex-1 overflow-y-auto p-4 space-y-4">
            {messages.length === 0 && (
              <div className="text-center text-gray-500 mt-8">
                <div className="mb-4">
                  <div className="inline-flex items-center justify-center w-24 h-24 rounded-full bg-gradient-to-br from-purple-500 to-pink-500 text-white text-5xl font-bold shadow-lg">
                    H
                  </div>
                </div>
                <h3 className="text-lg font-medium mb-2">{t('ai.welcome')}</h3>
                <p>{t('ai.welcomeMessage')}</p>
              </div>
            )}

            {messages.map((message) => (
              <div
                key={message.id}
                className={`flex items-start gap-2 ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                {message.role === 'assistant' && (
                  <div className="flex-shrink-0 mt-1">
                    <div className="w-8 h-8 rounded-full bg-gradient-to-br from-purple-500 to-pink-500 text-white text-sm font-bold flex items-center justify-center shadow-md">
                      H
                    </div>
                  </div>
                )}
                <div
                  className={`max-w-xs lg:max-w-md px-4 py-2 rounded-lg ${
                    message.role === 'user'
                      ? 'bg-primary text-white'
                      : 'bg-gray-100 text-gray-900'
                  }`}
                >
                  <p className="whitespace-pre-wrap">{message.content}</p>
                  <p className="text-xs opacity-70 mt-1">
                    {new Date(message.timestamp).toLocaleTimeString()}
                  </p>
                </div>
                {message.role === 'user' && (
                  <div className="flex-shrink-0 mt-1">
                    <div className="w-8 h-8 rounded-full bg-primary text-white text-sm font-bold flex items-center justify-center">
                      {user?.name?.charAt(0).toUpperCase() || 'U'}
                    </div>
                  </div>
                )}
              </div>
            ))}

            {loading && (
              <div className="flex items-start gap-2 justify-start">
                <div className="flex-shrink-0 mt-1">
                  <div className="w-8 h-8 rounded-full bg-gradient-to-br from-purple-500 to-pink-500 text-white text-sm font-bold flex items-center justify-center shadow-md animate-pulse">
                    H
                  </div>
                </div>
                <div className="bg-gray-100 px-4 py-2 rounded-lg">
                  <div className="flex items-center gap-2">
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-primary"></div>
                    <span className="text-sm text-gray-600">{t('ai.thinking')}</span>
                  </div>
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {/* Input */}
          <div className="border-t p-4">
            <div className="flex gap-2">
              <textarea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder={t('ai.placeholder')}
                className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary focus:border-primary resize-none"
                rows={2}
                disabled={loading}
              />
              <Button
                onClick={handleSendMessage}
                disabled={loading || !input.trim()}
                className="px-6"
              >
                {t('ai.send')}
              </Button>
            </div>
          </div>
        </div>

        {/* Painel Lateral */}
        <div className="w-80 bg-white rounded-lg shadow p-4">
          <h3 className="font-semibold mb-4">{t('ai.quickPrompts')}</h3>
          <div className="space-y-2">
            {quickPrompts.map((prompt, index) => (
              <button
                key={index}
                onClick={() => setInput(prompt)}
                className="w-full text-left p-3 border border-gray-200 rounded-md hover:bg-gray-50 transition-colors text-sm"
                disabled={loading}
              >
                {prompt}
              </button>
            ))}
          </div>

          <div className="mt-6 pt-6 border-t">
            <h4 className="font-medium mb-3">{t('ai.capabilities')}</h4>
            <ul className="text-sm text-gray-600 space-y-1">
              <li>• {t('ai.capability1')}</li>
              <li>• {t('ai.capability2')}</li>
              <li>• {t('ai.capability3')}</li>
              <li>• {t('ai.capability4')}</li>
            </ul>
          </div>
        </div>
      </div>

      {/* Action Confirmation Modal */}
      <ActionConfirmationModal
        isOpen={confirmationModal.isOpen}
        action={confirmationModal.action}
        onConfirm={handleConfirmAction}
        onCancel={handleCancelAction}
        loading={confirmingAction}
      />
    </div>
  )
}
