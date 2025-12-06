// F:\My_Projects\home-interior-ai\components\ImageUpload.tsx
import React, { useState, useCallback } from 'react'
import { useTranslation } from 'react-i18next'
import { useDropzone } from 'react-dropzone'
import { Upload, Image as ImageIcon, Sparkles } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'

interface UploadSectionProps {
  onImageUpload: (file: File) => void
  isGenerating?: boolean
}

export default function ImageUpload({ onImageUpload, isGenerating }: UploadSectionProps) {
  const { t } = useTranslation()
  const [preview, setPreview] = useState<string | null>(null)

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const file = acceptedFiles[0]
    if (file) {
      const reader = new FileReader()
      reader.onload = (e) => setPreview(e.target?.result as string)
      reader.readAsDataURL(file)
      onImageUpload(file)
    }
  }, [onImageUpload])

  const { getRootProps, getInputProps, isDragActive, isDragAccept, isDragReject } = useDropzone({
    onDrop,
    accept: { 'image/*': ['.jpeg', '.jpg', '.png', '.webp'] },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024,
    disabled: isGenerating
  })

  return (
    <section className="py-20 bg-gradient-to-br from-gray-50 to-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <h2 className="text-4xl md:text-5xl font-bold text-gray-900 mb-4">
            {t('upload.title')}
          </h2>
          <p className="text-xl text-gray-600">
            Transform your space with just a few clicks
          </p>
        </motion.div>

        <div className="max-w-4xl mx-auto">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            {/* Upload Area */}
            <motion.div
              initial={{ opacity: 0, x: -20 }}
              whileInView={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.8 }}
              viewport={{ once: true }}
            >
              <div
                {...getRootProps()}
                className={`
                  relative border-2 border-dashed rounded-2xl p-8 text-center cursor-pointer transition-all duration-300 min-h-[400px] flex flex-col items-center justify-center
                  ${isDragActive ? 'border-blue-500 bg-blue-50' : 'border-gray-300 hover:border-blue-400 hover:bg-blue-50'}
                  ${isDragReject ? 'border-red-500 bg-red-50' : ''}
                  ${isDragAccept ? 'border-green-500 bg-green-50' : ''}
                  ${isGenerating ? 'opacity-50 cursor-not-allowed' : ''}
                `}
              >
                <input {...getInputProps()} />

                <AnimatePresence mode="wait">
                  {preview ? (
                    <motion.div
                      initial={{ opacity: 0, scale: 0.8 }}
                      animate={{ opacity: 1, scale: 1 }}
                      exit={{ opacity: 0, scale: 0.8 }}
                      className="w-full h-full"
                    >
                      <img
                        src={preview}
                        alt="Preview"
                        className="w-full h-full object-cover rounded-xl"
                      />
                    </motion.div>
                  ) : (
                    <motion.div
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      exit={{ opacity: 0, y: -20 }}
                      className="space-y-6"
                    >
                      <div className="w-20 h-20 bg-gradient-to-br from-blue-500 to-purple-500 rounded-full flex items-center justify-center mx-auto">
                        <Upload className="w-10 h-10 text-white" />
                      </div>
                      <div className="space-y-2">
                        <p className="text-xl font-semibold text-gray-900">
                          {isDragActive ? 'Drop your image here' : t('upload.drag_drop')}
                        </p>
                        <p className="text-gray-600">{t('upload.supported_formats')}</p>
                        <p className="text-sm text-gray-500">{t('upload.max_size')}</p>
                      </div>
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>
            </motion.div>

            {/* Sample Results */}
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              whileInView={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.8 }}
              viewport={{ once: true }}
              className="space-y-6"
            >
              {isGenerating && (
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="bg-gradient-to-br from-blue-50 to-purple-50 rounded-2xl p-6 border border-blue-200"
                >
                  <div className="flex items-center space-x-4">
                    <div className="w-12 h-12 bg-gradient-to-br from-blue-500 to-purple-500 rounded-full flex items-center justify-center">
                      <Sparkles className="w-6 h-6 text-white animate-spin" />
                    </div>
                    <div>
                      <h3 className="text-lg font-semibold text-gray-900">AI is working...</h3>
                      <p className="text-gray-600">Creating your perfect design</p>
                    </div>
                  </div>
                  <div className="mt-4 bg-white rounded-lg p-3">
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div className="bg-gradient-to-r from-blue-500 to-purple-500 h-2 rounded-full animate-pulse" style={{ width: '60%' }} />
                    </div>
                  </div>
                </motion.div>
              )}

              <div className="space-y-4">
                <h3 className="text-lg font-semibold text-gray-900">Sample Transformations</h3>
                <div className="grid grid-cols-2 gap-4">
                  {[1, 2, 3, 4].map((item) => (
                    <div key={item} className="relative group cursor-pointer">
                      <div className="aspect-square bg-gradient-to-br from-amber-100 to-orange-100 rounded-xl overflow-hidden" />
                      <div className="absolute inset-0 bg-black/20 group-hover:bg-black/40 transition-all duration-300 rounded-xl flex items-center justify-center">
                        <ImageIcon className="w-8 h-8 text-white opacity-60" />
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </motion.div>
          </div>
        </div>
      </div>
    </section>
  )
}
