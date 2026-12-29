import { useEffect, useRef, useState } from 'react'
import { ArrowUp, Plane, Plus, MessageSquare, Menu, X, Sparkles, ShieldCheck, Luggage, Ticket, Clock3 } from 'lucide-react'

type Conversation = { id: number; title: string; created_at: string }
type Message = { id: number; conversation_id: number; role: string; content: string; created_at: string }

const API = '/api'
const starters = [
  { icon: Luggage, title: 'Baggage allowance', prompt: 'What is the baggage allowance?' },
  { icon: Ticket, title: 'Booking assistance', prompt: 'Can you help me look up a booking?' },
  { icon: Clock3, title: 'Flight status', prompt: 'Can you check a flight status?' },
]

export default function App() {
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [activeId, setActiveId] = useState<number | null>(null)
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [busy, setBusy] = useState(false)
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [error, setError] = useState('')
  const bottomRef = useRef<HTMLDivElement>(null)

  async function loadConversations() {
    const res = await fetch(`${API}/conversations`)
    if (!res.ok) throw new Error('Could not load conversations')
    setConversations(await res.json())
  }

  async function newConversation() {
    const res = await fetch(`${API}/conversations`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ title: 'New conversation' }) })
    if (!res.ok) throw new Error('Could not create conversation')
    const item: Conversation = await res.json()
    setConversations(prev => [item, ...prev])
    setActiveId(item.id)
    setMessages([])
    setError('')
    setSidebarOpen(false)
  }

  async function selectConversation(id: number) {
    setActiveId(id)
    setSidebarOpen(false)
    setError('')
    const res = await fetch(`${API}/conversations/${id}/messages`)
    if (res.ok) setMessages(await res.json())
  }

  async function sendMessage(text = input) {
    const content = text.trim()
    if (!content || busy) return
    setInput('')
    setError('')
    setBusy(true)
    try {
      let conversationId = activeId
      if (!conversationId) {
        const res = await fetch(`${API}/conversations`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ title: content.slice(0, 60) }) })
        if (!res.ok) throw new Error('Could not start a conversation')
        const created: Conversation = await res.json()
        conversationId = created.id
        setActiveId(created.id)
        setConversations(prev => [created, ...prev])
      }
      const temp: Message = { id: Date.now(), conversation_id: conversationId, role: 'user', content, created_at: new Date().toISOString() }
      setMessages(prev => [...prev, temp])
      const res = await fetch(`${API}/chat`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ conversation_id: conversationId, message: content }) })
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'The assistant could not respond')
      const assistant: Message = { id: Date.now() + 1, conversation_id: conversationId, role: 'assistant', content: data.reply, created_at: new Date().toISOString() }
      setMessages(prev => [...prev, assistant])
      await loadConversations()
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Something went wrong')
    } finally {
      setBusy(false)
    }
  }

  useEffect(() => { loadConversations().catch(() => setError('Unable to reach the API. Is Docker Compose running?')) }, [])
  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: 'smooth' }) }, [messages, busy])

  return (
    <div className="app-shell">
      <aside className={`sidebar ${sidebarOpen ? 'open' : ''}`}>
        <div className="brand"><div className="brand-mark"><Plane size={19} /></div><div><strong>SkyAssist</strong><span>AIRLINE CUSTOMER CARE</span></div><button className="mobile-close" onClick={() => setSidebarOpen(false)}><X size={18}/></button></div>
        <button className="new-chat" onClick={() => newConversation().catch(e => setError(e.message))}><Plus size={17}/> New conversation</button>
        <div className="side-label">RECENT CONVERSATIONS</div>
        <div className="conversation-list">
          {conversations.map(c => <button key={c.id} className={`conversation ${activeId === c.id ? 'selected' : ''}`} onClick={() => selectConversation(c.id)}><MessageSquare size={15}/><span>{c.title}</span></button>)}
          {conversations.length === 0 && <p className="empty-history">Your conversations will appear here.</p>}
        </div>
        <div className="sidebar-bottom"><div className="secure-icon"><ShieldCheck size={16}/></div><div><strong>Demo environment</strong><span>Do not enter real passenger data.</span></div></div>
      </aside>
      {sidebarOpen && <button className="scrim" aria-label="Close menu" onClick={() => setSidebarOpen(false)} />}
      <main className="main">
        <header className="topbar"><button className="menu-button" onClick={() => setSidebarOpen(true)}><Menu size={20}/></button><div className="topbar-title"><span className="status-dot"/><span>Customer support</span><span className="demo-pill">DEMO</span></div><div className="topbar-right">Powered by AI <Sparkles size={14}/></div></header>
        <section className="chat-area">
          {messages.length === 0 ? <div className="welcome">
            <div className="welcome-icon"><Plane size={25}/></div>
            <div className="eyebrow">YOUR TRAVEL, OUR PRIORITY</div>
            <h1>How can we help<br/><span>you today?</span></h1>
            <p>I'm SkyAssist, your virtual airline support assistant. Ask me about flights, bookings, baggage, or travel policies.</p>
            <div className="starter-grid">{starters.map(s => <button key={s.title} className="starter" onClick={() => sendMessage(s.prompt)}><s.icon size={18}/><span>{s.title}</span><ArrowUp size={14} className="starter-arrow"/></button>)}</div>
            <div className="demo-hint"><Sparkles size={15}/><span>Try a demo booking: <b>AB123456</b> · Demo flight: <b>FL100</b></span></div>
          </div> : <div className="messages">
            {messages.map(m => <div key={m.id} className={`message-row ${m.role === 'user' ? 'user-row' : ''}`}><div className={`avatar ${m.role === 'user' ? 'user-avatar' : ''}`}>{m.role === 'user' ? 'You' : <Plane size={15}/>}</div><div className="message-content"><div className="message-author">{m.role === 'user' ? 'You' : 'SkyAssist'}</div><div className={`bubble ${m.role === 'user' ? 'user-bubble' : ''}`}>{m.content}</div></div></div>)}
            {busy && <div className="message-row"><div className="avatar"><Plane size={15}/></div><div className="message-content"><div className="message-author">SkyAssist</div><div className="bubble typing"><i/><i/><i/></div></div></div>}
            <div ref={bottomRef}/>
          </div>}
          {error && <div className="error-banner">{error}</div>}
        </section>
        <footer className="composer-wrap"><form className="composer" onSubmit={e => { e.preventDefault(); sendMessage() }}><textarea value={input} onChange={e => setInput(e.target.value)} onKeyDown={e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage() } }} placeholder="Message SkyAssist..." rows={1} disabled={busy}/><button className="send-button" type="submit" disabled={!input.trim() || busy} aria-label="Send message"><ArrowUp size={19}/></button></form><div className="disclaimer">SkyAssist can make mistakes. Verify important travel details with the airline. · Demo only</div></footer>
      </main>
    </div>
  )
}
