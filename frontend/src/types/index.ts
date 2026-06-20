/** Shared TypeScript types for the Enterprise Customer Support AI. */

export interface ChatRequest {
  session_id: string
  message: string
}

export interface ChatResponse {
  category: string
  answer: string
  recommended_action: string
  ticket_required: boolean
  sources: string[]
}

export interface TicketRequest {
  issue: string
}

export interface TicketResponse {
  ticket_id: string
  status: string
}

export interface WarrantyRequest {
  product_name: string
}

export interface WarrantyResponse {
  product: string
  warranty_info: string
}

export interface HealthResponse {
  status: string
  model: string
  knowledge_bases: string[]
  active_sessions: number
}

export interface AdminStats {
  total_conversations: number
  active_sessions: number
  sessions: string[]
  knowledge_bases: string[]
}

export interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  category?: string
  sources?: string[]
  recommended_action?: string
  ticket_required?: boolean
  timestamp: Date
}

export interface ApiError {
  error: string
  detail?: string
}
