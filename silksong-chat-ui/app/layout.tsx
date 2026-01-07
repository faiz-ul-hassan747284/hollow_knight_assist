import "./globals.css"

export const metadata = {
  title: "Silksong Chat",
  description: "Hollow Knight: Silksong AI Companion",
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className="vignette">{children}</body>
    </html>
  )
}
