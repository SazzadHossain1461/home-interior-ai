// Design related types
export interface Design {
  id: number
  user_id: string
  room_type: string
  style_preference: string
  color_scheme: string
  status: 'pending' | 'processing' | 'completed' | 'failed'
  created_at: string
  updated_at?: string
  processing_time: number
  quality_score: number
  user_rating?: number
  error_message?: string
}

export interface DesignRequest {
  image: File | Blob
  roomType: string
  style: string
  colorScheme: string
  userId?: string
}

export interface DesignResponse {
  success: boolean
  design_id: number
  generated_image: string
  processing_time: number
  quality_score: number
  layout_info?: LayoutInfo
  message: string
}

export interface LayoutInfo {
  actions: string[]
  total_reward: number
  utilization: number
  furniture_count: number
}

// User related types
export interface User {
  id?: string
  user_id: string
  email?: string
  created_at?: string
  total_designs: number
}

// API Response types
export interface ApiResponse<T> {
  success: boolean
  data?: T
  error?: string
  message?: string
}

export interface ApiError {
  error: string
  code?: string
  details?: Record<string, any>
}

// Statistics types
export interface Stats {
  total_designs: number
  total_users: number
  avg_processing_time: number
  timestamp: string
}

// Design options types
export interface RoomType {
  value: string
  label: string
}

export interface DesignStyle {
  value: string
  label: string
}

export interface ColorScheme {
  value: string
  label: string
}

// Component props types
export interface ImageUploaderProps {
  onImageSelect: (file: File) => void
  isLoading?: boolean
}

export interface DesignGeneratorProps {
  onDesignGenerated?: (design: DesignResponse) => void
  userId?: string
}

export interface DesignRatingProps {
  designId: number
  onRatingSubmit?: (rating: number) => void
}

export interface ErrorBoundaryProps {
  children: React.ReactNode
  fallback?: React.ReactNode
}

// Language types
export type Language = 'en' | 'bn'

export interface LanguageOption {
  code: Language
  label: string
}
