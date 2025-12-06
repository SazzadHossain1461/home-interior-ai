import axios from 'axios'
import { API_ENDPOINTS } from './constants'

const apiClient = axios.create({
  baseURL: API_ENDPOINTS.UPLOAD.split('/api')[0],
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

export interface DesignGenerationRequest {
  image: File | Blob
  roomType: string
  style: string
  colorScheme: string
  userId?: string
}

export interface DesignGenerationResponse {
  success: boolean
  design_id: number
  generated_image: string
  processing_time: number
  quality_score: number
  layout_info?: {
    actions: string[]
    total_reward: number
    utilization: number
    furniture_count: number
  }
  message: string
}

export interface Design {
  id: number
  user_id: string
  room_type: string
  style_preference: string
  color_scheme: string
  status: string
  created_at: string
  processing_time: number
  quality_score: number
  user_rating?: number
}

// API Functions
export const apiService = {
  // Health Check
  async healthCheck(): Promise<boolean> {
    try {
      const response = await apiClient.get('/api/health')
      return response.status === 200
    } catch {
      return false
    }
  },

  // Design Generation
  async generateDesign(request: DesignGenerationRequest): Promise<DesignGenerationResponse> {
    const formData = new FormData()
    formData.append('image', request.image)
    formData.append('room_type', request.roomType)
    formData.append('style', request.style)
    formData.append('color_scheme', request.colorScheme)
    formData.append('user_id', request.userId || 'web_user')

    const response = await apiClient.post<DesignGenerationResponse>(
      '/api/upload',
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    )
    return response.data
  },

  // Get Design
  async getDesign(designId: number): Promise<Design> {
    const response = await apiClient.get<Design>(`/api/designs/${designId}`)
    return response.data
  },

  // Get User Designs
  async getUserDesigns(userId: string): Promise<Design[]> {
    const response = await apiClient.get<Design[]>(`/api/user/${userId}/designs`)
    return response.data
  },

  // Rate Design
  async rateDesign(designId: number, rating: number): Promise<{ success: boolean }> {
    const response = await apiClient.post<{ success: boolean }>(
      `/api/designs/${designId}/rate`,
      { rating }
    )
    return response.data
  },

  // Download Design
  async downloadDesign(designId: number): Promise<Blob> {
    const response = await apiClient.get(`/api/designs/${designId}/download`, {
      responseType: 'blob',
    })
    return response.data
  },

  // Get Room Types
  async getRoomTypes(): Promise<{ room_types: string[] }> {
    const response = await apiClient.get('/api/room-types')
    return response.data
  },

  // Get Styles
  async getStyles(): Promise<{ styles: string[] }> {
    const response = await apiClient.get('/api/styles')
    return response.data
  },

  // Get Color Schemes
  async getColorSchemes(): Promise<{ color_schemes: string[] }> {
    const response = await apiClient.get('/api/color-schemes')
    return response.data
  },

  // Get Statistics
  async getStats(): Promise<any> {
    const response = await apiClient.get('/api/stats')
    return response.data
  },
}

export default apiService
