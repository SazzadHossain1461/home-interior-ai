'use client'

import { motion as m } from 'framer-motion'
import { FiZap, FiArrowRight } from 'react-icons/fi'

export default function Hero() {
  return (
    <m.section className="relative overflow-hidden pt-20 pb-32 md:pt-32 md:pb-40">
      {/* Background decorations */}
      <div className="absolute inset-0 -z-10 overflow-hidden">
        <div className="absolute top-20 left-1/2 -translate-x-1/2 w-96 h-96 bg-primary-200 rounded-full blur-3xl opacity-20"></div>
        <div className="absolute -bottom-32 right-10 w-96 h-96 bg-secondary-200 rounded-full blur-3xl opacity-20"></div>
      </div>

      <div className="container-custom">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
          {/* Left Content */}
          <m.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            viewport={{ once: true }}
          >
            <div className="flex items-center gap-2 mb-6">
              <FiZap className="text-primary-500" size={20} />
              <span className="text-sm font-medium text-primary-600">
                AI-Powered Interior Design
              </span>
            </div>

            <h1 className="text-4xl md:text-5xl lg:text-6xl font-bold mb-6 leading-tight">
              Transform Your Space with{' '}
              <span className="gradient-text">AI Magic</span>
            </h1>

            <p className="text-lg text-gray-600 mb-8 leading-relaxed">
              Generate stunning interior designs in seconds. Upload your room photo, choose your style, and let our advanced AI create beautiful, personalized designs inspired by traditional aesthetics.
            </p>

            <div className="flex flex-col sm:flex-row gap-4">
              <button className="btn-primary flex items-center justify-center gap-2">
                Start Designing
                <FiArrowRight size={20} />
              </button>
              <button className="btn-outline flex items-center justify-center gap-2">
                Watch Demo
              </button>
            </div>

            {/* Stats */}
            <div className="grid grid-cols-3 gap-6 mt-12 pt-12 border-t border-gray-200">
              <div>
                <p className="text-2xl font-bold text-primary-600">1000+</p>
                <p className="text-sm text-gray-600">Designs Created</p>
              </div>
              <div>
                <p className="text-2xl font-bold text-primary-600">500+</p>
                <p className="text-sm text-gray-600">Happy Users</p>
              </div>
              <div>
                <p className="text-2xl font-bold text-primary-600">99%</p>
                <p className="text-sm text-gray-600">Satisfaction</p>
              </div>
            </div>
          </m.div>

          {/* Right Image */}
          <m.div
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.6, delay: 0.2 }}
            viewport={{ once: true }}
            className="hidden lg:block"
          >
            <div className="relative">
              <div className="absolute inset-0 bg-gradient-to-br from-primary-400 to-secondary-400 rounded-2xl blur-xl opacity-30"></div>
              <div className="relative bg-white rounded-2xl p-6 shadow-large">
                <div className="aspect-square bg-gradient-to-br from-primary-100 to-secondary-100 rounded-lg flex items-center justify-center">
                  <div className="text-center">
                    <p className="text-6xl mb-4">🏠</p>
                    <p className="text-gray-600">Your Room Design</p>
                  </div>
                </div>
              </div>
            </div>
          </m.div>
        </div>
      </div>
    </m.section>
  )
}
