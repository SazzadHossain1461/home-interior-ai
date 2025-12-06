'use client'

import React, { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { FiGlobe } from 'react-icons/fi'

const supportedLanguages = {
  en: 'English',
  bn: 'বাংলা',
}

export default function LanguageSwitcher() {
  const [isOpen, setIsOpen] = useState(false)
  const [currentLang, setCurrentLang] = useState<'en' | 'bn'>('en')

  const changeLanguage = (lng: 'en' | 'bn') => {
    setCurrentLang(lng)
    // Store language preference
    if (typeof window !== 'undefined') {
      localStorage.setItem('preferredLanguage', lng)
    }
    setIsOpen(false)
  }

  return (
    <div className="relative">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center space-x-2 px-3 py-2 rounded-lg bg-white/10 backdrop-blur-sm border border-white/20 text-white hover:bg-white/20 transition-all duration-300"
      >
        <FiGlobe className="w-4 h-4" />
        <span className="text-sm font-medium">
          {supportedLanguages[currentLang]}
        </span>
      </button>

      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="absolute right-0 mt-2 w-48 bg-white rounded-lg shadow-xl border border-gray-200 overflow-hidden z-50"
          >
            {(Object.entries(supportedLanguages) as [keyof typeof supportedLanguages, string][]).map(
              ([code, name]) => (
                <button
                  key={code}
                  onClick={() => changeLanguage(code)}
                  className={`w-full text-left px-4 py-3 text-sm font-medium transition-colors duration-200 ${
                    currentLang === code
                      ? 'bg-primary-100 text-primary-800'
                      : 'text-gray-700 hover:bg-gray-100'
                  }`}
                >
                  {name}
                </button>
              )
            )}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
