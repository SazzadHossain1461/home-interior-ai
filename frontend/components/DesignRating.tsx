'use client'

import { useState } from 'react'
import { FaStar } from 'react-icons/fa'

interface DesignRatingProps {
  designId: number
  onRate: (rating: number) => void
  isLoading?: boolean
}

export function DesignRating({ designId, onRate, isLoading = false }: DesignRatingProps) {
  const [rating, setRating] = useState(0)
  const [hoveredRating, setHoveredRating] = useState(0)

  const handleRate = (value: number) => {
    setRating(value)
    onRate(value)
  }

  return (
    <div className="flex items-center gap-4 p-4 bg-slate-50 rounded-lg">
      <span className="text-slate-600">Rate this design:</span>
      <div className="flex gap-2">
        {[1, 2, 3, 4, 5].map((value) => (
          <button
            key={value}
            onClick={() => handleRate(value)}
            onMouseEnter={() => setHoveredRating(value)}
            onMouseLeave={() => setHoveredRating(0)}
            disabled={isLoading}
            className="transition-transform duration-200 hover:scale-110 disabled:opacity-50"
          >
            <FaStar
              size={28}
              className={`
                transition-colors duration-200
                ${hoveredRating >= value || rating >= value
                  ? 'text-yellow-400 fill-yellow-400'
                  : 'text-slate-300'
                }
              `}
            />
          </button>
        ))}
      </div>
    </div>
  )
}
