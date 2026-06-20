import ReactMarkdown from 'react-markdown'
import type { Message } from '../types'

interface Props {
  message: Message
}

export default function ChatMessage({ message }: Props) {
  const isUser = message.role === 'user'

  return (
    <div className={`flex items-start gap-3 px-4 py-3 ${isUser ? 'flex-row-reverse' : ''}`}>
      <div className={`w-8 h-8 rounded-lg flex items-center justify-center text-white text-xs font-bold shrink-0 ${
        isUser ? 'bg-gray-600' : 'bg-primary-600'
      }`}>
        {isUser ? 'U' : 'AI'}
      </div>
      <div className={`max-w-[80%] ${isUser ? 'items-end' : 'items-start'}`}>
        {isUser ? (
          <div className="bg-primary-600/20 border border-primary-500/30 rounded-2xl px-4 py-2.5">
            <p className="text-gray-100">{message.content}</p>
          </div>
        ) : (
          <div className="glass-panel px-4 py-3 space-y-2">
            {message.category && (
              <div className="flex items-center gap-2">
                {message.category === 'Error' ? (
                  <span className="text-xs font-medium text-red-400 bg-red-500/10 px-2 py-0.5 rounded-full">
                    Error
                  </span>
                ) : (
                  <span className="text-xs font-medium text-primary-400 bg-primary-500/10 px-2 py-0.5 rounded-full">
                    {message.category}
                  </span>
                )}
                {message.ticket_required && (
                  <span className="text-xs font-medium text-amber-400 bg-amber-500/10 px-2 py-0.5 rounded-full">
                    Ticket Recommended
                  </span>
                )}
              </div>
            )}
            <div className="prose prose-invert prose-sm max-w-none">
              <ReactMarkdown>{message.content}</ReactMarkdown>
            </div>
            {message.recommended_action && (
              <div className="flex items-start gap-2 p-2 bg-gray-800/50 rounded-lg border border-gray-700/50">
                <span className="text-xs text-gray-400 font-medium shrink-0 mt-0.5">Action:</span>
                <span className="text-xs text-gray-300">{message.recommended_action}</span>
              </div>
            )}
            {message.sources && message.sources.length > 0 && (
              <div className="flex flex-wrap gap-1.5">
                {message.sources.map((source, i) => (
                  <span key={i} className="text-[10px] text-gray-500 bg-gray-800 px-1.5 py-0.5 rounded">
                    {source}
                  </span>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
