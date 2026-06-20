/** API client for the Enterprise Customer Support AI backend. */

import axios from 'axios'
import type {
  ChatResponse,
  TicketResponse,
  WarrantyResponse,
  HealthResponse,
  AdminStats,
} from '../types'

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
  timeout: 60000,
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response) {
      const message = error.response.data?.detail || error.response.data?.error || 'An error occurred'
      return Promise.reject(new Error(message))
    }
    if (error.request) {
      return Promise.reject(new Error('Network error: Unable to reach the server'))
    }
    return Promise.reject(error)
  },
)

export async function sendMessage(sessionId: string, message: string): Promise<ChatResponse> {
  const { data } = await api.post<ChatResponse>('/chat', { session_id: sessionId, message })
  return data
}

export async function createTicket(issue: string): Promise<TicketResponse> {
  const { data } = await api.post<TicketResponse>('/create-ticket', { issue })
  return data
}

export async function checkWarranty(productName: string): Promise<WarrantyResponse> {
  const { data } = await api.post<WarrantyResponse>('/check-warranty', {
    product_name: productName,
  })
  return data
}

export async function getHealth(): Promise<HealthResponse> {
  const { data } = await api.get<HealthResponse>('/health')
  return data
}

export async function getAdminStats(): Promise<AdminStats> {
  const { data } = await api.get<AdminStats>('/admin/stats')
  return data
}

export async function clearSession(sessionId: string): Promise<void> {
  await api.post('/clear-session', { session_id: sessionId })
}
