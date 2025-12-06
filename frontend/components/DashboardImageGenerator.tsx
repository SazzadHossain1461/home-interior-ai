'use client'

import React from 'react'
import { motion } from 'framer-motion'

interface DashboardImageGeneratorProps {
  category: string
  style: string
  colors: string[]
  title: string
}

export default function DashboardImageGenerator({ category, style, colors, title }: DashboardImageGeneratorProps) {
  return (
    <motion.div
      whileHover={{ scale: 1.05 }}
      className="aspect-square rounded-2xl overflow-hidden shadow-lg hover:shadow-2xl transition-all duration-300 cursor-pointer group"
    >
      <div 
        className="w-full h-full relative"
        style={{
          background: `linear-gradient(135deg, ${colors[0]}, ${colors[1]}, ${colors[2]})`
        }}
      >
        {/* Decorative elements */}
        <div className="absolute inset-0 opacity-30">
          <div className="absolute top-4 left-4 w-16 h-16 bg-white/20 rounded-full"></div>
          <div className="absolute bottom-4 right-4 w-12 h-12 bg-white/20 rounded-lg rotate-45"></div>
          <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 w-20 h-20 bg-white/10 rounded-full"></div>
        </div>
        
        {/* Room representation */}
        <div className="absolute inset-4 bg-white/10 backdrop-blur-sm rounded-xl border border-white/20">
          <div className="p-4 h-full flex flex-col justify-between">
            <div className="flex justify-between items-start">
              <div className="w-8 h-8 bg-white/30 rounded-lg"></div>
              <div className="text-right">
                <div className="text-white/80 text-sm font-medium">{style}</div>
                <div className="text-white/60 text-xs">{category}</div>
              </div>
            </div>
            
            <div className="space-y-2">
              <div className="h-2 bg-white/20 rounded-full w-3/4"></div>
              <div className="h-2 bg-white/20 rounded-full w-1/2"></div>
              <div className="h-2 bg-white/20 rounded-full w-5/6"></div>
            </div>
          </div>
        </div>

        {/* Hover overlay */}
        <div className="absolute inset-0 bg-black/0 group-hover:bg-black/20 transition-all duration-300 flex items-center justify-center">
          <div className="opacity-0 group-hover:opacity-100 transition-opacity duration-300 text-white text-center">
            <div className="text-lg font-semibold mb-2">{title}</div>
            <div className="text-sm">Click to view details</div>
          </div>
        </div>
      </div>
    </motion.div>
  )
}