"use client"

import { useState } from "react"

export default function ChatInput({
  onSend,
}: {
  onSend: (msg: string) => void
}) {
  const [value, setValue] = useState("")

  return (
   <form
  onSubmit={(e) => {
    e.preventDefault()
    if (!value.trim()) return
    onSend(value)
    setValue("")
  }}
  className="
    mx-auto max-w-2xl
    flex items-center gap-4

    bg-[#1a1d26]
    border border-white/20

    px-8 py-5

    shadow-[0_8px_30px_rgba(0,0,0,0.8)]
  "
>
      <input
  value={value}
  onChange={(e) => setValue(e.target.value)}
  placeholder="Ask about Hallownest..."
  className="

    flex-1 bg-white
    text-white placeholder:text-white/50
    text-base md:text-lg
    focus:outline-none
        h-[3vh]

  "
/>


      <button
        type="submit"
        className="
          bg-silk text-white
          text-base font-semibold
          hover:brightness-110
          active:scale-95
          transition
                  h-[3vh]

        "
      >
        Send
      </button>
    </form>
  )
}
