// API Configuration
export const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:5000'
export const API_ENDPOINTS = {
  UPLOAD: `${API_BASE_URL}/api/upload`,
  HEALTH: `${API_BASE_URL}/api/health`,
  ROOM_TYPES: `${API_BASE_URL}/api/room-types`,
  STYLES: `${API_BASE_URL}/api/styles`,
  COLOR_SCHEMES: `${API_BASE_URL}/api/color-schemes`,
  DESIGNS: `${API_BASE_URL}/api/designs`,
  STATS: `${API_BASE_URL}/api/stats`,
}

// Design Options
export const ROOM_TYPES = [
  { value: 'living_room', label: 'Living Room' },
  { value: 'bedroom', label: 'Bedroom' },
  { value: 'kitchen', label: 'Kitchen' },
  { value: 'dining_room', label: 'Dining Room' },
  { value: 'bathroom', label: 'Bathroom' },
  { value: 'office', label: 'Office' },
]

export const DESIGN_STYLES = [
  { value: 'traditional', label: 'Traditional' },
  { value: 'modern_fusion', label: 'Modern Fusion' },
  { value: 'minimal', label: 'Minimal' },
  { value: 'contemporary', label: 'Contemporary' },
  { value: 'vintage', label: 'Vintage' },
]

export const COLOR_SCHEMES = [
  { value: 'warm_earthy', label: 'Warm Earthy' },
  { value: 'cool_blues', label: 'Cool Blues' },
  { value: 'neutral_grays', label: 'Neutral Grays' },
  { value: 'vibrant_traditional', label: 'Vibrant Traditional' },
  { value: 'monochrome', label: 'Monochrome' },
]

// File Upload
export const MAX_FILE_SIZE = 50 * 1024 * 1024 // 50MB
export const ALLOWED_FILE_TYPES = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
export const ALLOWED_EXTENSIONS = ['jpg', 'jpeg', 'png', 'gif', 'webp']

// Features
export const FEATURES = [
  {
    title: 'AI-Powered',
    description: 'Advanced machine learning algorithms analyze your space',
    icon: '🤖',
  },
  {
    title: 'SimCLR Technology',
    description: 'Deep feature extraction for understanding room composition',
    icon: '🧠',
  },
  {
    title: 'Smart Layout',
    description: 'RL-optimized furniture placement for space utilization',
    icon: '🏠',
  },
  {
    title: 'Color Palettes',
    description: 'Traditional and modern color schemes',
    icon: '🎨',
  },
  {
    title: 'Lightning Fast',
    description: 'Generate stunning designs in seconds',
    icon: '⚡',
  },
  {
    title: 'Quality Guaranteed',
    description: 'ML-powered quality scoring ensures excellent results',
    icon: '✨',
  },
]

// Design Gallery (Sample Data)
export const GALLERY_DESIGNS = [
  {
    id: 1,
    title: 'Modern Living Room',
    style: 'Modern Fusion',
    room: 'Living Room',
    image: '🏡',
  },
  {
    id: 2,
    title: 'Cozy Bedroom',
    style: 'Traditional',
    room: 'Bedroom',
    image: '🛏️',
  },
  {
    id: 3,
    title: 'Contemporary Kitchen',
    style: 'Contemporary',
    room: 'Kitchen',
    image: '🍳',
  },
  {
    id: 4,
    title: 'Elegant Dining',
    style: 'Vintage',
    room: 'Dining Room',
    image: '🍽️',
  },
  {
    id: 5,
    title: 'Minimalist Office',
    style: 'Minimal',
    room: 'Office',
    image: '💼',
  },
  {
    id: 6,
    title: 'Spa Bathroom',
    style: 'Modern Fusion',
    room: 'Bathroom',
    image: '🚿',
  },
]
