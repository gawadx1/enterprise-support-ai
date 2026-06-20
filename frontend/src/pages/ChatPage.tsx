import { useEffect, useRef } from 'react'
import { useChat } from '../hooks/useChat'
import ChatMessage from '../components/ChatMessage'
import ChatInput from '../components/ChatInput'
import TypingIndicator from '../components/TypingIndicator'

interface Props {
  sessionId: string
}

export default function ChatPage({ sessionId }: Props) {
  const { messages, send, clearMessages, isLoading } = useChat(sessionId)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, isLoading])

  return (
    <div className="flex-1 flex flex-col h-screen">
      <header className="border-b border-gray-800 bg-gray-900/50 px-6 py-3">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-sm font-semibold text-gray-100">Enterprise Customer Support</h2>
            <p className="text-xs text-gray-500">AI-powered knowledge base assistant</p>
          </div>
          <button
            onClick={clearMessages}
            className="text-xs text-gray-500 hover:text-gray-300 transition-colors"
          >
            Clear conversation
          </button>
        </div>
      </header>

      <div className="flex-1 overflow-y-auto scrollbar-thin">
        {messages.length === 0 ? (
          <div className="h-full flex items-center justify-center">
            <div className="text-center max-w-md px-6">
              <div className="w-16 h-16 rounded-2xl bg-primary-600/20 border border-primary-500/30 flex items-center justify-center mx-auto mb-4">
                <svg className="w-8 h-8 text-primary-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
                </svg>
              </div>
              <h3 className="text-lg font-semibold text-gray-300 mb-2">How can I help you today?</h3>
              <p className="text-sm text-gray-500">
                Ask about laptops, phones, or software issues. I'll search our knowledge bases and provide the best answer.
              </p>
              <div className="flex flex-wrap gap-2 justify-center mt-4">
                {[
                  'My Galaxy phone is overheating',
                  'ThinkPad battery draining fast',
                  'License activation not working',
                  'Check warranty for iPhone 16',
                ].map((q) => (
                  <button
                    key={q}
                    onClick={() => send(q)}
                    className="text-xs bg-gray-800 hover:bg-gray-700 text-gray-300 px-3 py-1.5 rounded-lg border border-gray-700 transition-colors"
                  >
                    {q}
                  </button>
                ))}
              </div>
            </div>
          </div>
        ) : (
          <div className="py-4 space-y-1">
            {messages.map((msg) => (
              <ChatMessage key={msg.id} message={msg} />
            ))}
            {isLoading && <TypingIndicator />}
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>

      <ChatInput onSend={send} isLoading={isLoading} />
    </div>
  )
}
