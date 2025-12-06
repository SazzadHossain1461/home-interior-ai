// F:\My_Projects\home-interior-ai\components\Features.tsx
'use client'

import { motion as m } from 'framer-motion'
import { FiImage, FiLayout, FiZap } from 'react-icons/fi'
import { GiBrain } from 'react-icons/gi'
import { FaPaintBrush, FaChartBar } from 'react-icons/fa'

export default function Features() {
  const features = [
    {
      icon: GiBrain,
      title: 'AI-Powered',
      description: 'Advanced machine learning algorithms analyze your space and create personalized designs.'
    },
    {
      icon: FiImage,
      title: 'SimCLR Technology',
      description: 'Deep feature extraction for understanding room composition and style elements.'
    },
    {
      icon: FiLayout,
      title: 'Smart Layout',
      description: 'RL-optimized furniture placement for maximum space utilization.'
    },
    {
      icon: FaPaintBrush,
      title: 'Color Palettes',
      description: 'Traditional and modern color schemes for authentic, beautiful designs.'
    },
    {
      icon: FiZap,
      title: 'Lightning Fast',
      description: 'Generate stunning designs in just 2-5 seconds.'
    },
    {
      icon: FaChartBar,
      title: 'Quality Guaranteed',
      description: 'ML-powered quality scoring ensures excellent design results.'
    },
  ]

  return (
    <section id="features" className="section-padding bg-gradient-to-br from-gray-50 to-white">
      <div className="container-custom">
        <m.div
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          viewport={{ once: true }}
          className="text-center mb-12"
        >
          <h2 className="text-3xl md:text-4xl font-bold mb-4">
            Powered by Advanced AI
          </h2>
          <p className="text-gray-600 max-w-2xl mx-auto">
            Our platform uses cutting-edge machine learning to create beautiful, personalized interior designs.
          </p>
        </m.div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {features.map((feature, index) => (
            <m.div
              key={feature.title}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: index * 0.1 }}
              className="card group hover:shadow-large"
            >
              <div className="w-12 h-12 bg-gradient-to-br from-primary-400 to-secondary-400 rounded-lg flex items-center justify-center mb-4 group-hover:scale-110 transition-transform">
                <feature.icon className="text-white" size={24} />
              </div>
              <h3 className="text-lg font-semibold mb-2">{feature.title}</h3>
              <p className="text-gray-600 text-sm leading-relaxed">
                {feature.description}
              </p>
            </m.div>
          ))}
        </div>
      </div>
    </section>
  )
}
