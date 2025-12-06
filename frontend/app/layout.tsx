import type { Metadata } from 'next'
import { Inter, Noto_Sans_Bengali } from 'next/font/google'
import './globals.css'
import { Navbar } from '@/components'
import { Footer } from '@/components'
import { Toaster } from 'react-hot-toast'

const inter = Inter({ subsets: ['latin'] })
const bengali = Noto_Sans_Bengali({ subsets: ['bengali'] })

export const metadata: Metadata = {
  title: 'Home Interior AI - Transform Your Space',
  description: 'AI-powered interior design generator with traditional Bangladeshi aesthetics',
  icons: {
    icon: '/favicon.ico',
  },
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <head>
        <meta charSet="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <meta name="theme-color" content="#f59e0b" />
        <link rel="icon" href="/favicon.ico" />
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
      </head>
      <body className={`${inter.className} ${bengali.className}`}>
        <Navbar />
        <main>
          {children}
        </main>
        <Footer />
        <Toaster position="top-right" />
      </body>
    </html>
  )
}
