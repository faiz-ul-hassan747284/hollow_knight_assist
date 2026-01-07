type Props = {
  role: "user" | "bot"
  text: string
}

export default function ChatBubble({ role, text }: Props) {
  const isUser = role === "user"

  return (
    <div
      className={`flex ${
        isUser ? "justify-end" : "justify-start"
      }`}
    >
      <div
        className={`
          relative max-w-[80%]
          px-7 py-5
          rounded-3xl
          text-base md:text-lg
          leading-relaxed
          shadow-xl shadow-black/40
          ${
            isUser
              ? "bg-silk text-white rounded-br-lg"
              : "bg-black/85 text-white border border-white/15 rounded-bl-lg"
          }
        `}
      >
        {text}

        {/* soft glow */}
        <div
          className={`absolute inset-0 rounded-3xl pointer-events-none
          ${
            isUser
              ? "shadow-[0_0_25px_rgba(177,18,38,0.35)]"
              : "shadow-[0_0_30px_rgba(255,255,255,0.08)]"
          }`}
        />
      </div>
    </div>
  )
}
