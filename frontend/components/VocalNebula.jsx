'use client'
import React, { useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import * as THREE from 'three'

export function VocalNebula({ analyzerData }) {
  const meshRef = useRef()
  const materialRef = useRef()

  useFrame((state) => {
    const { clock } = state
    if (meshRef.current) {
      const scale = 1 + analyzerData.energy * 0.5
      meshRef.current.scale.set(scale, scale, scale)
      meshRef.current.rotation.x = clock.getElapsedTime() * 0.2
      meshRef.current.rotation.y = clock.getElapsedTime() * 0.3
    }
    if (materialRef.current) {
      materialRef.current.color.setHSL(analyzerData.pitch / 1000, 0.8, 0.5)
    }
  })

  return (
    <mesh ref={meshRef}>
      <icosahedronGeometry args={[1, 15]} />
      <meshStandardMaterial
        ref={materialRef}
        wireframe
        emissive={new THREE.Color("#00f2ff")}
        emissiveIntensity={2}
      />
    </mesh>
  )
}
