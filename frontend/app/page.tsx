'use client'

import { useState, useCallback, useRef } from 'react'
import { motion } from 'framer-motion'
import toast from 'react-hot-toast'
import Hero from '@/components/Hero'
import DesignGenerator from '@/components/DesignGenerator'
import Features from '@/components/Features'
import Gallery from '@/components/Gallery'

interface DesignResponse {
  success: boolean
  design_id: number
  generated_image: string
  processing_time: number
  quality_score: number
  message: string
}

export default function Home() {
  const [uploadedImage, setUploadedImage] = useState<string | null>(null)
  const [generatedDesign, setGeneratedDesign] = useState<string | null>(null)
  const [isGenerating, setIsGenerating] = useState(false)
  const [selectedRoomType, setSelectedRoomType] = useState('living_room')
  const [selectedStyle, setSelectedStyle] = useState('traditional')
  
  const uploadRef = useRef<HTMLDivElement>(null)

  const scrollToUpload = () => {
    uploadRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  const handleImageUpload = useCallback(
    async (file: File) => {
      setIsGenerating(true)
      setUploadedImage(URL.createObjectURL(file))

      const formData = new FormData()
      formData.append('image', file)
      formData.append('room_type', selectedRoomType)
      formData.append('style', selectedStyle)
      formData.append('user_id', 'web_user')

      try {
        const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:5000'
        const response = await fetch(`${apiUrl}/api/upload`, {
          method: 'POST',
          body: formData,
        })

        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`)
        }

        const data: DesignResponse = await response.json()

        if (data.success) {
          setGeneratedDesign(data.generated_image)
          toast.success('Design generated successfully!')
        } else {
          toast.error('Failed to generate design')
        }
      } catch (error) {
        console.error('Error generating design:', error)
        toast.error('Error generating design. Please try again.')
      } finally {
        setIsGenerating(false)
      }
    },
    [selectedRoomType, selectedStyle]
  )

  return (
    <main className="min-h-screen bg-gradient-to-br from-gray-50 via-white to-gray-50">
      {/* Hero Section */}
      <Hero />

      {/* Design Generator Section */}
      <div ref={uploadRef} className="section-padding">
        <DesignGenerator />
      </div>

      {/* Features Section */}
      <Features />

      {/* Gallery Section */}
      <Gallery />

      {/* CTA Section */}
      <section className="py-20 bg-gradient-to-r from-primary-600 to-secondary-600">
        <div className="container-custom text-center">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
            viewport={{ once: true }}
          >
            <h2 className="text-4xl md:text-5xl font-bold text-white mb-6">
              Ready to Transform Your Space?
            </h2>
            <p className="text-xl text-white/90 mb-8 max-w-2xl mx-auto">
              Join thousands of satisfied users who have created their dream homes with our AI-powered design platform.
            </p>
            <button
              onClick={scrollToUpload}
              className="btn-primary bg-white text-primary-600 hover:bg-gray-100"
            >
              Get Started Now
            </button>
          </motion.div>
        </div>
      </section>
    </main>
  )
}
