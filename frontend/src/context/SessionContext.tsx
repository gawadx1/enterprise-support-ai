import { createContext, useContext, useState, useCallback, type ReactNode } from 'react'

interface SessionContextType {
  sessionId: string
  newChat: () => void
}

function generateSessionId(): string {
  const stored = sessionStorage.getItem('session_id')
  if (stored) return stored
  const id = `session-${Date.now()}-${Math.random().toString(36).substring(2, 7)}`
  sessionStorage.setItem('session_id', id)
  return id
}

const SessionContext = createContext<SessionContextType | null>(null)

export function SessionProvider({ children }: { children: ReactNode }) {
  const [sessionId, setSessionId] = useState(generateSessionId)

  const newChat = useCallback(() => {
    const newId = `session-${Date.now()}-${Math.random().toString(36).substring(2, 7)}`
    sessionStorage.setItem('session_id', newId)
    setSessionId(newId)
  }, [])

  return (
    <SessionContext.Provider value={{ sessionId, newChat }}>
      {children}
    </SessionContext.Provider>
  )
}

export function useSession(): SessionContextType {
  const ctx = useContext(SessionContext)
  if (!ctx) throw new Error('useSession must be used within SessionProvider')
  return ctx
}
