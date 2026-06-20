/** API client for the Enterprise Customer Support AI backend. */

import axios from 'axios'
import type {
  ChatResponse,
  TicketResponse,
  WarrantyResponse,
  HealthResponse,
  AdminStats,
} from '../types'

function getBaseUrl(): string {
  if (import.meta.env.VITE_API_URL) {
    return import.meta.env.VITE_API_URL.replace(/\/+$/, '')
  }
  return '/api'
}

function getApiClient() {
  const baseURL = getBaseUrl()

  const client = axios.create({
    baseURL,
    headers: { 'Content-Type': 'application/json' },
    timeout: 60000,
  })

  client.interceptors.response.use(
    (response) => response,
    (error) => {
      if (error.response) {
        const detail = error.response.data?.detail
        const errMsg = error.response.data?.error
        const message = detail || errMsg || `Server error (${error.response.status})`
        return Promise.reject(new Error(message))
      }
      if (error.request) {
        return Promise.reject(
          new Error(
            `Unable to reach the server at ${baseURL}. Make sure the backend is running and VITE_API_URL is set correctly in production.`,
          ),
        )
      }
      return Promise.reject(error)
    },
  )

  return client
}

const api = getApiClient()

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
