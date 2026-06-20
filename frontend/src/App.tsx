import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { SessionProvider, useSession } from './context/SessionContext'
import Sidebar from './components/Sidebar'
import ChatPage from './pages/ChatPage'
import AdminPage from './pages/AdminPage'

function AppLayout() {
  const { sessionId, newChat } = useSession()

  return (
    <div className="flex h-screen bg-gray-950">
      <Sidebar onNewChat={newChat} />
      <Routes>
        <Route path="/" element={<ChatPage sessionId={sessionId} />} />
        <Route path="/admin" element={<AdminPage />} />
      </Routes>
    </div>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <SessionProvider>
        <AppLayout />
      </SessionProvider>
    </BrowserRouter>
  )
}
