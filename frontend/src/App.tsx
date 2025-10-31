import { useState } from 'react'
import ChatWidget from './components/ChatWidget'
import Hero from './components/Hero'
import Services from './components/Services'

function App() {
  const [isChatOpen, setIsChatOpen] = useState(false)

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-blue-900 to-slate-900">
      <Hero onOpenChat={() => setIsChatOpen(true)} />
      <Services />
      <ChatWidget isOpen={isChatOpen} onClose={() => setIsChatOpen(false)} />
    </div>
  )
}

export default App
