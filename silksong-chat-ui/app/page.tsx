"use client"

import { useState } from "react"
import ChatBubble from "@/components/ChatBubble"
import ChatInput from "@/components/ChatInput"

type Message = {
  role: "user" | "bot"
  text: string
}

export default function Home() {
  const [messages, setMessages] = useState<Message[]>([])
  const [loading, setLoading] = useState(false)

  async function sendMessage(text: string) {
    // Add user message
    setMessages((prev) => [...prev, { role: "user", text }])
    setLoading(true)

    try {
      const res = await fetch("http://localhost:8000/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ user_message: text }),
      })

      const data = await res.json()

      // Add bot response
      setMessages((prev) => [...prev, { role: "bot", text: data.response }])
    } catch (error) {
      console.error("Error sending message:", error)
      setMessages((prev) => [
        ...prev,
        { role: "bot", text: "Oops! Something went wrong." },
      ])
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="min-h-screen flex items-center justify-center p-6 ">
      {/* UI PANEL */}
      <div className="w-[50vw] max-w-4xl h-[70vh] bg-[#0e1016]/95 backdrop-blur-xl border border-white/10 rounded-3xl shadow-2xl shadow-black/70 flex flex-col">
        {/* HEADER */}
        <header className="text-center py-6 border-b border-white/10">
          <h1 className="text-3xl font-serif text-white">Silksong Companion</h1>
          <p className="text-sm text-white/60 mt-1">Whispered knowledge of Hallownest</p>
        </header>

        {/* CHAT AREA */}
        <section className="flex-1 overflow-y-auto px-8 py-8 space-y-6">
          {messages.map((m, i) => (
            <ChatBubble key={i} role={m.role} text={m.text} />
          ))}
          {loading && <ChatBubble role="bot" text="Listening to the silk..." />}
        </section>

        {/* INPUT */}
        <div className="p-6 border-t border-white/10">
          <ChatInput onSend={sendMessage} />
        </div>
      </div>
    </main>
  )
}
