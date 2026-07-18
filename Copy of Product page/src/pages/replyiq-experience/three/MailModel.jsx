import React, { useRef, useMemo } from 'react';
import { useFrame } from '@react-three/fiber';
import { RoundedBox, Text } from '@react-three/drei';
import * as THREE from 'three';

export const MailModel = ({ progress, rotation }) => {
  const groupRef = useRef();
  const flapRef = useRef();
  const cardRef = useRef();

  // Animation Constants
  const flapRotationThreshold = 0.35;
  const flapEndThreshold = 0.55;
  const cardThreshold = 0.5;
  const cardEndThreshold = 0.7;

  useFrame((state, delta) => {
    if (!groupRef.current) return;

    // 1. Sync Base Rotation
    groupRef.current.rotation.x = rotation.x;
    groupRef.current.rotation.y = rotation.y;

    // 2. Flap Logic (35% -> 55%)
    if (progress > flapRotationThreshold) {
      const flapProgress = Math.min(1, (progress - flapRotationThreshold) * 5);
      flapRef.current.rotation.x = THREE.MathUtils.lerp(0, -Math.PI * 0.75, flapProgress);
    } else {
      flapRef.current.rotation.x = 0;
    }

    // 3. Card Emergence (50% -> 70%)
    if (progress > cardThreshold) {
      const cardProgress = Math.min(1, (progress - cardThreshold) * 5);
      cardRef.current.position.y = THREE.MathUtils.lerp(0, 1.2, cardProgress);
      cardRef.current.opacity = THREE.MathUtils.lerp(0, 1, cardProgress * 2);
    } else {
      cardRef.current.position.y = 0;
      cardRef.current.opacity = 0;
    }
  });

  return (
    <group ref={groupRef} dispose={null}>
      {/* MAIN ENVELOPE BODY */}
      <RoundedBox args={[3, 2, 0.4]} radius={0.15} smoothness={4} scale={1}>
        <meshStandardMaterial 
          color="#ffffff" 
          roughness={0.1} 
          metalness={0.05} 
          envMapIntensity={1}
        />
      </RoundedBox>

      {/* ENVELOPE FLAP (Hinged at top) */}
      <group position={[0, 1, 0.2]} ref={flapRef}>
        <RoundedBox args={[3.01, 1.2, 0.05]} radius={0.05} smoothness={4} position={[0, -0.6, 0]}>
          <meshStandardMaterial color="#f1f5f9" roughness={0.2} metalness={0.1} />
        </RoundedBox>
        {/* Blue Accent Circle on flap */}
        <mesh position={[0, -0.6, 0.03]} rotation={[0, 0, 0]}>
          <circleGeometry args={[0.15, 32]} />
          <meshStandardMaterial color="#2563eb" emissive="#2563eb" emissiveIntensity={0.5} />
        </mesh>
      </group>

      {/* INTERNAL CONTENT CARD (Slides up) */}
      <group position={[0, 0.1, 0]} ref={cardRef}>
        <RoundedBox args={[2.6, 1.6, 0.05]} radius={0.1} smoothness={4}>
          <meshStandardMaterial 
            color="#ffffff" 
            transparent 
            opacity={1} 
            roughness={0} 
            metalness={0.1}
          />
        </RoundedBox>
        {/* Card Content Lines */}
        <Text
          position={[0, 0.3, 0.03]}
          fontSize={0.1}
          color="#1e293b"
          anchorX="center"
          anchorY="middle"
          maxWidth={2}
        >
          ANALYZING THREAD...
        </Text>
        <mesh position={[0, 0, 0.03]}>
           <planeGeometry args={[2, 0.05]} />
           <meshBasicMaterial color="#e2e8f0" />
        </mesh>
        <mesh position={[0, -0.2, 0.03]}>
           <planeGeometry args={[1.5, 0.05]} />
           <meshBasicMaterial color="#e2e8f0" />
        </mesh>
      </group>

      {/* BASE SHADOW / GLOW */}
      <mesh position={[0, -1.2, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[5, 5]} />
        <meshBasicMaterial 
          color="#2563eb" 
          transparent 
          opacity={0.1} 
          map={null} // Replace with a radial gradient if needed
        />
      </mesh>
    </group>
  );
};
