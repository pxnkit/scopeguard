import type { Metadata } from "next"
import { headers } from "next/headers"
import "./globals.css"

export async function generateMetadata(): Promise<Metadata> {
  const headerStore = await headers()
  const host = headerStore.get("host") ?? "scopeguard.openai.site"
  const forwardedProtocol = headerStore.get("x-forwarded-proto")
  const protocol = forwardedProtocol ?? (host.startsWith("localhost") ? "http" : "https")
  const origin = `${protocol}://${host}`
  return {
    title: "ScopeGuard | Memory non-interference for tool agents",
    description:
      "Inspect memory-to-argument influence, enforce explicit scope, and verify signed tool-call traces in a deterministic research prototype.",
    metadataBase: new URL(origin),
    openGraph: {
      title: "ScopeGuard",
      description: "Personalization needs an argument boundary.",
      type: "website",
      images: [{ url: `${origin}/og.png`, width: 1672, height: 941 }],
    },
    twitter: {
      card: "summary_large_image",
      title: "ScopeGuard",
      description: "Memory non-interference for tool agents",
      images: [`${origin}/og.png`],
    },
  }
}

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
