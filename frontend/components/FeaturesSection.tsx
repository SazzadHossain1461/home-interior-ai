import React from 'react'
import { motion } from 'framer-motion'
import { useTranslation } from 'react-i18next'
import { Brain, Eye, Palette, Zap } from 'lucide-react'

export default function FeaturesSection() {
  const { t } = useTranslation()

  const features = [
    {
      icon: Brain,
      title: 'ai_design',
      description: 'ai_design_desc',
      color: 'from-blue-500 to-purple-500'
    },
    {
      icon: Eye,
      title: '3d_preview',
      description: '3d_preview_desc',
      color: 'from-green-500 to-teal-500'
    },
    {
      icon: Palette,
      title: 'traditional_theme',
      description: 'traditional_theme_desc',
      color: 'from-orange-500 to-red-500'
    },
    {
      icon: Zap,
      title: 'instant_results',
      description: 'instant_results_desc',
      color: 'from-yellow-500 to-orange-500'
    }
  ]

  return (
    <section className="py-20 bg-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <h2 className="text-4xl md:text-5xl font-bold text-gray-900 mb-4">
            {t('features.title')}
          </h2>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Experience the perfect blend of traditional Bangladeshi aesthetics and cutting-edge AI technology
          </p>
        </motion.div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
          {features.map((feature, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, y: 30 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: index * 0.1 }}
              viewport={{ once: true }}
              className="relative group"
            >
              <div className="bg-gradient-to-br from-gray-50 to-white p-8 rounded-2xl shadow-lg hover:shadow-xl transition-all duration-300 transform hover:-translate-y-2 border border-gray-100">
                <div className={`w-16 h-16 bg-gradient-to-br ${feature.color} rounded-xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform duration-300`}>
                  <feature.icon className="w-8 h-8 text-white" />
                </div>
                <h3 className="text-xl font-semibold text-gray-900 mb-4">
                  {t(`features.${feature.title}`)}
                </h3>
                <p className="text-gray-600">
                  {t(`features.${feature.description}`)}
                </p>
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  )
}