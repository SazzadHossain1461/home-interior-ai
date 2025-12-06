// F:\My_Projects\home-interior-ai\components\DesignControls.tsx
'use client'

import React, { useState } from 'react'
import { FiDownload, FiRotateCcw } from 'react-icons/fi'
import { MdPalette, MdTune } from 'react-icons/md'
// removed import of TfiSlider (was not available in some react-icons versions)

interface DesignControlsProps {
  onStyleChange?: (style: string) => void
  onColorChange?: (color: string) => void
  onExport?: () => void
}

interface ColorOption {
  id: string
  name: string
  color: string
  description: string
}

interface StyleOption {
  id: string
  name: string
  description: string
}

export default function DesignControls({ onStyleChange, onColorChange, onExport }: DesignControlsProps) {
  const [selectedStyle, setSelectedStyle] = useState<string>('traditional')
  const [selectedColor, setSelectedColor] = useState<string>('bangla-white')
  const [brightness, setBrightness] = useState<number>(50)
  const [contrast, setContrast] = useState<number>(50)
  const [saturation, setSaturation] = useState<number>(50)

  const colorOptions: ColorOption[] = [
    { id: 'bangla-white', name: 'বাংলা সাদা', color: '#FDF8F0', description: 'পরিষ্কার ও উজ্জ্বল' },
    { id: 'bangla-cream', name: 'ক্রিম', color: '#F5E6D3', description: 'উষ্ণ ও আরামদায়ক' },
    { id: 'bangla-light-brown', name: 'হালকা বাদামি', color: '#D4A574', description: 'প্রাকৃতিক ও শান্ত' },
    { id: 'bangla-medium-brown', name: 'মাঝারি বাদামি', color: '#A67C52', description: 'ঐতিহ্যবাহী ও মাটির' },
    { id: 'bangla-dark-brown', name: 'গাঢ় বাদামি', color: '#8B4513', description: 'শক্তিশালী ও স্থায়ী' },
    { id: 'bangla-terracotta', name: 'টেরাকোটা', color: '#CC6A3D', description: 'গরম ও আমন্ত্রণমূলক' },
    { id: 'bangla-gold', name: 'সোনালি', color: '#FFD700', description: 'অলংকারিক ও উৎসবমুখর' }
  ]

  const styleOptions: StyleOption[] = [
    { id: 'traditional', name: 'ঐতিহ্যবাহী', description: 'ক্লাসিক বাংলাদেশী নকশা' },
    { id: 'modern', name: 'আধুনিক', description: 'সমকালীন ও সরল' },
    { id: 'fusion', name: 'মিশ্রিত', description: 'ঐতিহ্য ও আধুনিকতার সংমিশ্রণ' },
    { id: 'minimalist', name: 'সাধারণ', description: 'সাধারণ ও কার্যকরী' }
  ]

  const handleStyleChange = (styleId: string) => {
    setSelectedStyle(styleId)
    onStyleChange?.(styleId)
  }

  const handleColorChange = (colorId: string) => {
    setSelectedColor(colorId)
    onColorChange?.(colorId)
  }

  const handleExport = () => {
    onExport?.()
  }

  const handleReset = () => {
    setSelectedStyle('traditional')
    setSelectedColor('bangla-white')
    setBrightness(50)
    setContrast(50)
    setSaturation(50)
  }

  return (
    <div className="space-y-6">
      {/* Style Selection */}
      <div className="bg-white/50 rounded-lg p-4 backdrop-blur-sm">
        <h3 className="text-lg font-semibold mb-3 flex items-center gap-2" style={{ color: 'var(--bangla-dark-brown)' }}>
          <MdPalette className="w-5 h-5" />
          স্টাইল নির্বাচন
        </h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          {styleOptions.map((style) => (
            <button
              key={style.id}
              onClick={() => handleStyleChange(style.id)}
              className={`p-3 rounded-lg border-2 transition-all duration-300 text-left ${
                selectedStyle === style.id
                  ? 'border-amber-600 bg-amber-50 text-amber-800'
                  : 'border-amber-200 bg-white/70 text-amber-700 hover:border-amber-400'
              }`}
            >
              <div className="font-medium">{style.name}</div>
              <div className="text-xs mt-1 opacity-75">{style.description}</div>
            </button>
          ))}
        </div>
      </div>

      {/* Color Palette */}
      <div className="bg-white/50 rounded-lg p-4 backdrop-blur-sm">
        <h3 className="text-lg font-semibold mb-3" style={{ color: 'var(--bangla-dark-brown)' }}>
          রঙ প্যালেট
        </h3>
        <div className="grid grid-cols-3 md:grid-cols-7 gap-3">
          {colorOptions.map((color) => (
            <button
              key={color.id}
              onClick={() => handleColorChange(color.id)}
              className={`flex flex-col items-center p-2 rounded-lg border-2 transition-all duration-300 ${
                selectedColor === color.id
                  ? 'border-amber-600 scale-105'
                  : 'border-gray-200 hover:border-amber-400'
              }`}
              title={color.description}
            >
              <div 
                className="w-12 h-12 rounded-full mb-2 border-2 border-white shadow-md"
                style={{ backgroundColor: color.color }}
              />
              <div className="text-xs text-center font-medium">{color.name}</div>
            </button>
          ))}
        </div>
      </div>

      {/* Adjustments */}
      <div className="bg-white/50 rounded-lg p-4 backdrop-blur-sm">
        <h3 className="text-lg font-semibold mb-3 flex items-center gap-2" style={{ color: 'var(--bangla-dark-brown)' }}>
          <MdTune className="w-5 h-5" />
          সমন্বয়
        </h3>
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-2">উজ্জ্বলতা</label>
            <input
              type="range"
              min="0"
              max="100"
              value={brightness}
              onChange={(e) => setBrightness(Number(e.target.value))}
              className="w-full h-2 bg-amber-200 rounded-lg appearance-none cursor-pointer"
            />
            <div className="flex justify-between text-xs text-gray-500 mt-1">
              <span>অন্ধকার</span>
              <span>{brightness}%</span>
              <span>উজ্জ্বল</span>
            </div>
          </div>
          
          <div>
            <label className="block text-sm font-medium mb-2">কনট্রাস্ট</label>
            <input
              type="range"
              min="0"
              max="100"
              value={contrast}
              onChange={(e) => setContrast(Number(e.target.value))}
              className="w-full h-2 bg-amber-200 rounded-lg appearance-none cursor-pointer"
            />
            <div className="flex justify-between text-xs text-gray-500 mt-1">
              <span>কম</span>
              <span>{contrast}%</span>
              <span>বেশি</span>
            </div>
          </div>
          
          <div>
            <label className="block text-sm font-medium mb-2">স্যাচুরেশন</label>
            <input
              type="range"
              min="0"
              max="100"
              value={saturation}
              onChange={(e) => setSaturation(Number(e.target.value))}
              className="w-full h-2 bg-amber-200 rounded-lg appearance-none cursor-pointer"
            />
            <div className="flex justify-between text-xs text-gray-500 mt-1">
              <span>নিস্তেজ</span>
              <span>{saturation}%</span>
              <span>প্রাণবন্ত</span>
            </div>
          </div>
        </div>
      </div>

      {/* Action Buttons */}
      <div className="flex flex-wrap gap-4 justify-center">
        <button
          onClick={handleExport}
          className="flex items-center gap-2 px-6 py-3 bg-amber-600 text-white rounded-lg hover:bg-amber-700 transition-colors duration-300 shadow-lg"
        >
          <FiDownload className="w-5 h-5" />
          ডিজাইন ডাউনলোড করুন
        </button>
        
        <button
          onClick={handleReset}
          className="flex items-center gap-2 px-6 py-3 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition-colors duration-300 shadow-lg"
        >
          <FiRotateCcw className="w-5 h-5" />
          রিসেট করুন
        </button>
      </div>
    </div>
  )
}
