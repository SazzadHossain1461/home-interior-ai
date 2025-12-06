'use client'

import { useState } from 'react'
import { FaUpload } from 'react-icons/fa'

interface ImageUploaderProps {
  onUpload: (file: File) => void
  isLoading?: boolean
}

export function ImageUploader({ onUpload, isLoading = false }: ImageUploaderProps) {
  const [isDragging, setIsDragging] = useState(false)

  return (
    <div
      onDragOver={(e) => { e.preventDefault(); setIsDragging(true) }}
      onDragLeave={() => setIsDragging(false)}
      onDrop={(e) => {
        e.preventDefault()
        setIsDragging(false)
        const files = e.dataTransfer.files
        if (files.length > 0) onUpload(files[0])
      }}
      className={`
        relative border-2 border-dashed rounded-2xl p-12 text-center transition-all duration-200
        ${isDragging ? 'border-primary-500 bg-primary-50' : 'border-slate-300 bg-slate-50 hover:border-primary-400'}
        ${isLoading ? 'opacity-50 pointer-events-none' : ''}
      `}
    >
      <input
        type="file"
        accept="image/*"
        onChange={(e) => {
          const f = e.target.files
          if (f && f.length > 0) onUpload(f[0])
        }}
        disabled={isLoading}
        className="absolute inset-0 opacity-0 cursor-pointer disabled:cursor-not-allowed"
      />

      <div className="pointer-events-none">
        <FaUpload className="mx-auto text-4xl mb-4 text-primary-500" />
        <h3 className="font-bold text-lg mb-2">Upload your room image</h3>
        <p className="text-slate-600 mb-4">
          Drag and drop your image here or click to select
        </p>
        <p className="text-sm text-slate-500">
          Supported formats: PNG, JPG, GIF (Max 50MB)
        </p>
      </div>

      {isLoading && (
        <div className="absolute inset-0 flex items-center justify-center bg-white/50 rounded-2xl">
          <div className="animate-spin rounded-full h-12 w-12 border-4 border-primary-200 border-t-primary-500"></div>
        </div>
      )}
    </div>
  )
}
