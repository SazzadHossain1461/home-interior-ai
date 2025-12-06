import { useState, useCallback } from 'react'
import toast from 'react-hot-toast'
import { apiService, DesignGenerationRequest, DesignGenerationResponse } from '@/lib/api'

export function useDesignGeneration() {
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [design, setDesign] = useState<DesignGenerationResponse | null>(null)

  const generateDesign = useCallback(
    async (request: DesignGenerationRequest) => {
      setIsLoading(true)
      setError(null)
      try {
        const response = await apiService.generateDesign(request)
        setDesign(response)
        toast.success('Design generated successfully!')
        return response
      } catch (err) {
        const errorMessage = err instanceof Error ? err.message : 'Failed to generate design'
        setError(errorMessage)
        toast.error(errorMessage)
        throw err
      } finally {
        setIsLoading(false)
      }
    },
    []
  )

  return { generateDesign, isLoading, error, design }
}

export function useDesignRating() {
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const rateDesign = useCallback(
    async (designId: number, rating: number) => {
      setIsLoading(true)
      setError(null)
      try {
        const response = await apiService.rateDesign(designId, rating)
        toast.success('Design rated successfully!')
        return response
      } catch (err) {
        const errorMessage = err instanceof Error ? err.message : 'Failed to rate design'
        setError(errorMessage)
        toast.error(errorMessage)
        throw err
      } finally {
        setIsLoading(false)
      }
    },
    []
  )

  return { rateDesign, isLoading, error }
}

export function useDownloadDesign() {
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const downloadDesign = useCallback(
    async (designId: number, filename?: string) => {
      setIsLoading(true)
      setError(null)
      try {
        const blob = await apiService.downloadDesign(designId)
        const url = window.URL.createObjectURL(blob)
        const link = document.createElement('a')
        link.href = url
        link.download = filename || `design-${designId}.jpg`
        document.body.appendChild(link)
        link.click()
        document.body.removeChild(link)
        window.URL.revokeObjectURL(url)
        toast.success('Design downloaded successfully!')
      } catch (err) {
        const errorMessage = err instanceof Error ? err.message : 'Failed to download design'
        setError(errorMessage)
        toast.error(errorMessage)
      } finally {
        setIsLoading(false)
      }
    },
    []
  )

  return { downloadDesign, isLoading, error }
}
