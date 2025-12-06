import React, { createContext, useContext, useState, ReactNode } from 'react'

interface BanglaTraditionalContextType {
  theme: string
  setTheme: (theme: string) => void
  language: 'bn' | 'en'
  setLanguage: (language: 'bn' | 'en') => void
  colorScheme: {
    primary: string
    secondary: string
    accent: string
    background: string
    text: string
  }
}

const BanglaTraditionalContext = createContext<BanglaTraditionalContextType | undefined>(undefined)

interface BanglaTraditionalProviderProps {
  children: ReactNode
}

export const BanglaTraditionalProvider: React.FC<BanglaTraditionalProviderProps> = ({ children }) => {
  const [theme, setTheme] = useState<string>('traditional')
  const [language, setLanguage] = useState<'bn' | 'en'>('bn')

  const colorScheme = {
    primary: '#8B4513',
    secondary: '#D4A574',
    accent: '#FFD700',
    background: '#FDF8F0',
    text: '#2F2F2F'
  }

  return (
    <BanglaTraditionalContext.Provider value={{
      theme,
      setTheme,
      language,
      setLanguage,
      colorScheme
    }}>
      {children}
    </BanglaTraditionalContext.Provider>
  )
}

export const useBanglaTraditional = (): BanglaTraditionalContextType => {
  const context = useContext(BanglaTraditionalContext)
  if (context === undefined) {
    throw new Error('useBanglaTraditional must be used within a BanglaTraditionalProvider')
  }
  return context
}