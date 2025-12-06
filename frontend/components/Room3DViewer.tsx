import React, { useRef, useMemo } from 'react'
import { useFrame } from '@react-three/fiber'
import { Box, Plane, Text } from '@react-three/drei'
import * as THREE from 'three'

interface Room3DViewerProps {
  uploadedImage: string | null
  generatedDesign: string | null
}

interface FurnitureItem {
  type: number
  position: [number, number, number]
  rotation: [number, number, number]
  size: [number, number, number]
  color: string
}

export default function Room3DViewer({ uploadedImage, generatedDesign }: Room3DViewerProps) {
  const roomRef = useRef<THREE.Group>(null)

  // Create room geometry
  const roomGeometry = useMemo(() => {
    return {
      width: 10,
      height: 8,
      depth: 10
    }
  }, [])

  // Bangladeshi traditional furniture with proper types
  const furniture = useMemo<FurnitureItem[]>(() => [
    {
      type: 0,
      position: [-3, 1, -3],
      rotation: [0, 0, 0],
      size: [2, 2, 1],
      color: '#8B4513'
    },
    {
      type: 1,
      position: [3, 0.5, 2],
      rotation: [0, 0, 0],
      size: [1.5, 1, 1.5],
      color: '#A67C52'
    },
    {
      type: 2,
      position: [0, 1.5, -4],
      rotation: [0, 0, 0],
      size: [4, 0.1, 2],
      color: '#CC6A3D'
    },
    {
      type: 3,
      position: [4, 6, -4],
      rotation: [0, 0, 0],
      size: [0.5, 2, 0.5],
      color: '#FFD700'
    }
  ], [])

  useFrame((state) => {
    if (roomRef.current) {
      roomRef.current.rotation.y = Math.sin(state.clock.elapsedTime * 0.1) * 0.05
    }
  })

  return (
    <group ref={roomRef}>
      {/* Floor with Bangladeshi traditional color */}
      <Plane 
        args={[roomGeometry.width, roomGeometry.depth]} 
        rotation={[-Math.PI / 2, 0, 0]} 
        position={[0, 0, 0]}
      >
        <meshStandardMaterial 
          color="#D4A574" 
          roughness={0.8}
          metalness={0.2}
        />
      </Plane>

      {/* Walls */}
      <Plane 
        args={[roomGeometry.width, roomGeometry.height]} 
        position={[0, roomGeometry.height / 2, -roomGeometry.depth / 2]}
      >
        <meshStandardMaterial 
          color="#FDF8F0" 
          roughness={0.9}
        />
      </Plane>

      <Plane 
        args={[roomGeometry.depth, roomGeometry.height]} 
        rotation={[0, Math.PI / 2, 0]}
        position={[-roomGeometry.width / 2, roomGeometry.height / 2, 0]}
      >
        <meshStandardMaterial 
          color="#F5E6D3" 
          roughness={0.9}
        />
      </Plane>

      {/* Furniture with proper typing */}
      {furniture.map((item, index) => (
        <Box key={index} position={item.position} args={item.size}>
          <meshStandardMaterial 
            color={item.color} 
            roughness={item.type === 3 ? 0.2 : 0.7}
            metalness={item.type === 3 ? 0.8 : 0.0}
          />
        </Box>
      ))}

      {/* Text label with Bengali text */}
      <Text
        position={[0, 7, 0]}
        fontSize={0.8}
        color="#8B4513"
        anchorX="center"
        anchorY="middle"
        font="/fonts/bengali.woff"
      >
        বাংলাদেশী ঐতিহ্যবাহী আবাসন
      </Text>

      {/* Uploaded image placeholder */}
      {uploadedImage && (
        <Box position={[0, 4, -4.9]} args={[3, 2, 0.1]}>
          <meshStandardMaterial color="#FFFFFF" />
        </Box>
      )}

      {/* Generated design placeholder */}
      {generatedDesign && (
        <Box position={[0, 4, 4.9]} args={[3, 2, 0.1]}>
          <meshStandardMaterial 
            color="#F5E6D3" 
            emissive="#FFD700" 
            emissiveIntensity={0.2} 
          />
        </Box>
      )}
    </group>
  )
}