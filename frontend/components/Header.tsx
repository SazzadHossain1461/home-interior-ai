'use client'

import Link from 'next/link'
import { useState } from 'react'
import { FiMenu, FiX } from 'react-icons/fi'

export function Header() {
  const [isOpen, setIsOpen] = useState(false)

  return (
    <header className="sticky top-0 z-50 bg-white shadow-soft">
      <nav className="max-w-7xl mx-auto px-4 md:px-8 py-4">
        <div className="flex justify-between items-center">
          {/* Logo */}
          <Link href="/" className="flex items-center gap-2">
            <div className="w-10 h-10 bg-gradient-to-br from-primary-500 to-secondary-500 rounded-lg flex items-center justify-center">
              <span className="text-white font-bold text-xl">🏠</span>
            </div>
            <span className="font-bold text-2xl bg-gradient-to-r from-primary-600 to-secondary-600 bg-clip-text text-transparent hidden md:inline">
              Home Interior AI
            </span>
          </Link>

          {/* Desktop Menu */}
          <div className="hidden md:flex items-center gap-8">
            <Link href="/#design" className="text-slate-600 hover:text-primary-600 font-medium transition-colors">
              Design Studio
            </Link>
            <Link href="/#gallery" className="text-slate-600 hover:text-primary-600 font-medium transition-colors">
              Gallery
            </Link>
            <Link href="/#features" className="text-slate-600 hover:text-primary-600 font-medium transition-colors">
              Features
            </Link>
            <Link href="/#contact" className="text-slate-600 hover:text-primary-600 font-medium transition-colors">
              Contact
            </Link>
            <button className="btn-primary">
              Get Started
            </button>
          </div>

          {/* Mobile Menu Button */}
          <button
            className="md:hidden text-slate-600"
            onClick={() => setIsOpen(!isOpen)}
          >
            {isOpen ? <FiX size={24} /> : <FiMenu size={24} />}
          </button>
        </div>

        {/* Mobile Menu */}
        {isOpen && (
          <div className="md:hidden mt-4 space-y-4 pb-4">
            <Link href="/#design" className="block text-slate-600 hover:text-primary-600 font-medium">
              Design Studio
            </Link>
            <Link href="/#gallery" className="block text-slate-600 hover:text-primary-600 font-medium">
              Gallery
            </Link>
            <Link href="/#features" className="block text-slate-600 hover:text-primary-600 font-medium">
              Features
            </Link>
            <Link href="/#contact" className="block text-slate-600 hover:text-primary-600 font-medium">
              Contact
            </Link>
            <button className="btn-primary w-full">
              Get Started
            </button>
          </div>
        )}
      </nav>
    </header>
  )
}

export default Header
