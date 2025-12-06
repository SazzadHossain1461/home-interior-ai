export const dashboardImages = [
  {
    id: 1,
    title: "Traditional Living Room",
    description: "Classic Bangladeshi living room with modern amenities",
    category: "living_room",
    style: "traditional",
    colors: ["#FDF8F0", "#D4A574", "#8B4513"],
    imageUrl: "/images/dashboard/traditional-living.jpg",
    popularity: 95,
    userRating: 4.8
  },
  {
    id: 2,
    title: "Modern Bedroom",
    description: "Contemporary bedroom with minimalist design",
    category: "bedroom", 
    style: "modern",
    colors: ["#FFFFFF", "#A67C52", "#FFD700"],
    imageUrl: "/images/dashboard/modern-bedroom.jpg",
    popularity: 88,
    userRating: 4.6
  },
  {
    id: 3,
    title: "Fusion Kitchen",
    description: "Blend of traditional and modern kitchen elements",
    category: "kitchen",
    style: "fusion",
    colors: ["#F5E6D3", "#CC6A3D", "#8B4513"],
    imageUrl: "/images/dashboard/fusion-kitchen.jpg",
    popularity: 92,
    userRating: 4.7
  },
  {
    id: 4,
    title: "Minimalist Dining",
    description: "Clean and simple dining room design",
    category: "dining_room",
    style: "minimalist",
    colors: ["#FFFFFF", "#D4A574", "#696969"],
    imageUrl: "/images/dashboard/minimalist-dining.jpg",
    popularity: 76,
    userRating: 4.3
  },
  {
    id: 5,
    title: "Traditional Bedroom",
    description: "Classic Bangladeshi bedroom with wooden furniture",
    category: "bedroom",
    style: "traditional",
    colors: ["#FDF8F0", "#8B4513", "#FFD700"],
    imageUrl: "/images/dashboard/traditional-bedroom.jpg",
    popularity: 89,
    userRating: 4.5
  },
  {
    id: 6,
    title: "Modern Living Room",
    description: "Sleek contemporary living space",
    category: "living_room",
    style: "modern",
    colors: ["#FFFFFF", "#A67C52", "#2F2F2F"],
    imageUrl: "/images/dashboard/modern-living.jpg",
    popularity: 84,
    userRating: 4.4
  }
]

export const generateDashboardImage = (category: string, style: string) => {
  const baseColors = {
    traditional: ['#FDF8F0', '#D4A574', '#8B4513'],
    modern: ['#FFFFFF', '#A67C52', '#2F2F2F'],
    fusion: ['#F5E6D3', '#CC6A3D', '#8B4513'],
    minimalist: ['#FFFFFF', '#D4A574', '#696969']
  }

  return {
    id: Date.now(),
    title: `${style.charAt(0).toUpperCase() + style.slice(1)} ${category.replace('_', ' ')}`,
    description: `Beautiful ${style} style ${category.replace('_', ' ')} design`,
    category,
    style,
    colors: baseColors[style as keyof typeof baseColors] || baseColors.traditional,
    imageUrl: `/images/dashboard/${style}-${category}.jpg`,
    popularity: Math.floor(Math.random() * 30) + 70,
    userRating: (Math.random() * 1.5 + 3.5).toFixed(1)
  }
}