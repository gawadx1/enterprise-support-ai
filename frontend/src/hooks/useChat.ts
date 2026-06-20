import { useState, useCallback } from 'react'
import { useMutation } from '@tanstack/react-query'
import { sendMessage } from '../services/api'
import type { Message, ChatResponse } from '../types'

export function useChat(sessionId: string) {
  const [messages, setMessages] = useState<Message[]>([])

  const chatMutation = useMutation({
    mutationFn: (message: string) => sendMessage(sessionId, message),
    onSuccess: (data: ChatResponse) => {
      const assistantMsg: Message = {
        id: `assistant-${Date.now()}`,
        role: 'assistant',
        content: data.answer,
        category: data.category,
        sources: data.sources,
        recommended_action: data.recommended_action,
        ticket_required: data.ticket_required,
        timestamp: new Date(),
      }
      setMessages((prev) => [...prev, assistantMsg])
    },
    onError: (error: Error) => {
      const errorMsg: Message = {
        id: `error-${Date.now()}`,
        role: 'assistant',
        content: error.message || 'An error occurred while processing your request.',
        category: 'Error',
        timestamp: new Date(),
      }
      setMessages((prev) => [...prev, errorMsg])
    },
  })

  const send = useCallback(
    (message: string) => {
      if (!message.trim()) return
      const userMsg: Message = {
        id: `user-${Date.now()}`,
        role: 'user',
        content: message,
        timestamp: new Date(),
      }
      setMessages((prev) => [...prev, userMsg])
      chatMutation.mutate(message)
    },
    [chatMutation],
  )

  const clearMessages = useCallback(() => {
    setMessages([])
  }, [])

  return {
    messages,
    send,
    clearMessages,
    isLoading: chatMutation.isPending,
    isError: chatMutation.isError,
    error: chatMutation.error,
  }
}
