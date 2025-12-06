'use client'

import { useState, useRef } from 'react'
import { motion } from 'framer-motion'
import toast from 'react-hot-toast'
import axios from 'axios'
import { FiUpload, FiLoader } from 'react-icons/fi'
import Image from 'next/image'

interface DesignOptions {
  roomType: string
  style: string
  colorScheme: string
}

export default function DesignGenerator() {
  const [selectedImage, setSelectedImage] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [generatedDesign, setGeneratedDesign] = useState<string | null>(null)
  const [processingTime, setProcessingTime] = useState<number>(0)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const [options, setOptions] = useState<DesignOptions>({
    roomType: 'living_room',
    style: 'traditional',
    colorScheme: 'warm_earthy',
  })

  const roomTypes = [
    { value: 'living_room', label: 'Living Room' },
    { value: 'bedroom', label: 'Bedroom' },
    { value: 'kitchen', label: 'Kitchen' },
    { value: 'dining_room', label: 'Dining Room' },
    { value: 'bathroom', label: 'Bathroom' },
    { value: 'office', label: 'Office' },
  ]

  const styles = [
    { value: 'traditional', label: 'Traditional' },
    { value: 'modern_fusion', label: 'Modern Fusion' },
    { value: 'minimal', label: 'Minimal' },
    { value: 'contemporary', label: 'Contemporary' },
    { value: 'vintage', label: 'Vintage' },
  ]

  const colorSchemes = [
    { value: 'warm_earthy', label: 'Warm Earthy' },
    { value: 'cool_blues', label: 'Cool Blues' },
    { value: 'neutral_grays', label: 'Neutral Grays' },
    { value: 'vibrant_traditional', label: 'Vibrant Traditional' },
    { value: 'monochrome', label: 'Monochrome' },
  ]

  const handleImageSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      const reader = new FileReader()
      reader.onload = (event) => {
        setSelectedImage(event.target?.result as string)
        setGeneratedDesign(null)
      }
      reader.readAsDataURL(file)
    }
  }

  const generateDesign = async () => {
    if (!selectedImage) {
      toast.error('Please select an image first')
      return
    }

    setLoading(true)
    try {
      const formData = new FormData()
      
      // Convert base64 to file
      const response = await fetch(selectedImage)
      const blob = await response.blob()
      formData.append('image', blob, 'room.jpg')
      formData.append('user_id', 'web_user')
      formData.append('room_type', options.roomType)
      formData.append('style', options.style)
      formData.append('color_scheme', options.colorScheme)

      const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:5000'
      
      const result = await axios.post(`${API_URL}/api/upload`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })

      if (result.data.success) {
        setGeneratedDesign(result.data.generated_image)
        setProcessingTime(result.data.processing_time)
        toast.success('Design generated successfully!')
      }
    } catch (error) {
      console.error(error)
      toast.error('Failed to generate design. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <section id="design" className="section-padding bg-white">
      <div className="container-custom">
        <motion.div
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          viewport={{ once: true }}
          className="text-center mb-12"
        >
          <h2 className="text-3xl md:text-4xl font-bold mb-4">
            Create Your Perfect Design
          </h2>
          <p className="text-gray-600 max-w-2xl mx-auto">
            Upload your room photo and let our AI generate beautiful interior designs tailored to your preferences.
          </p>
        </motion.div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-12">
          {/* Input Section */}
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            className="space-y-6"
          >
            {/* Image Upload */}
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-4">
                Upload Room Image
              </label>
              <div
                onClick={() => fileInputRef.current?.click()}
                className="border-2 border-dashed border-primary-300 rounded-lg p-8 text-center cursor-pointer hover:bg-primary-50 transition-colors"
              >
                {selectedImage ? (
                  <div className="relative w-full h-48 mb-4">
                    <Image
                      src={selectedImage}
                      alt="Selected"
                      fill
                      className="object-cover rounded"
                    />
                  </div>
                ) : (
                  <>
                    <FiUpload className="mx-auto mb-4 text-primary-500" size={40} />
                    <p className="text-gray-700 font-medium">
                      Click to upload or drag and drop
                    </p>
                    <p className="text-sm text-gray-500">PNG, JPG, GIF up to 50MB</p>
                  </>
                )}
              </div>
              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                onChange={handleImageSelect}
                className="hidden"
              />
            </div>

            {/* Room Type */}
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">
                Room Type
              </label>
              <select
                value={options.roomType}
                onChange={(e) => setOptions({ ...options, roomType: e.target.value })}
                className="input-base"
              >
                {roomTypes.map((room) => (
                  <option key={room.value} value={room.value}>
                    {room.label}
                  </option>
                ))}
              </select>
            </div>

            {/* Design Style */}
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">
                Design Style
              </label>
              <select
                value={options.style}
                onChange={(e) => setOptions({ ...options, style: e.target.value })}
                className="input-base"
              >
                {styles.map((s) => (
                  <option key={s.value} value={s.value}>
                    {s.label}
                  </option>
                ))}
              </select>
            </div>

            {/* Color Scheme */}
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">
                Color Scheme
              </label>
              <select
                value={options.colorScheme}
                onChange={(e) => setOptions({ ...options, colorScheme: e.target.value })}
                className="input-base"
              >
                {colorSchemes.map((color) => (
                  <option key={color.value} value={color.value}>
                    {color.label}
                  </option>
                ))}
              </select>
            </div>

            {/* Generate Button */}
            <button
              onClick={generateDesign}
              disabled={loading || !selectedImage}
              className="btn-primary w-full flex items-center justify-center gap-2"
            >
              {loading ? (
                <>
                  <FiLoader className="animate-spin" size={20} />
                  Generating Design...
                </>
              ) : (
                'Generate Design'
              )}
            </button>
          </motion.div>

          {/* Output Section */}
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            className="card"
          >
            {generatedDesign ? (
              <div className="space-y-4">
                <div className="relative w-full h-96">
                  <Image
                    src={generatedDesign}
                    alt="Generated Design"
                    fill
                    className="object-contain"
                  />
                </div>
                <div className="flex gap-4">
                  <button className="btn-primary flex-1">Download Design</button>
                  <button className="btn-outline flex-1">Share Design</button>
                </div>
                <p className="text-sm text-gray-600 text-center">
                  Generated in {processingTime?.toFixed(2)}s
                </p>
              </div>
            ) : (
              <div className="h-96 flex items-center justify-center">
                <div className="text-center text-gray-500">
                  <p className="text-lg">✨ Your design will appear here</p>
                  <p className="text-sm">Upload an image and configure options to generate</p>
                </div>
              </div>
            )}
          </motion.div>
        </div>
      </div>
    </section>
  )
}
