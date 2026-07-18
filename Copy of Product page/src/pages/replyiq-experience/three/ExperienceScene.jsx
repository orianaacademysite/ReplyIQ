import React, { useRef, useMemo } from 'react';
import { useFrame, useThree } from '@react-three/fiber';
import { Float, PerspectiveCamera, Environment, Stars, useScroll, useGLTF } from '@react-three/drei';
import * as THREE from 'three';
import { MailModel } from './MailModel';
import { DataFlow } from './DataFlow';

export const ExperienceScene = ({ progress }) => {
  const { viewport } = useThree();
  const groupRef = useRef();
  
  // Sanity check for progress
  const p = typeof progress === 'number' && !isNaN(progress) ? progress : 0;

  // 1. DYNAMIC CAMERA PATH
  useFrame((state) => {
    if (state.clock.elapsedTime < 0.1) console.log('[R3F] Scene Rendering Active', p);
    
    // Hero Zoom (0 -> 10%)
    const zPos = THREE.MathUtils.lerp(12, 6, Math.min(1, p * 10));
    // Opening Zoom (35 -> 50%)
    const zoomDeep = p > 0.35 ? THREE.MathUtils.lerp(0, -3, (p - 0.35) * 6) : 0;
    
    state.camera.position.z = zPos + zoomDeep;
    state.camera.position.y = THREE.MathUtils.lerp(0, -1, p);
    state.camera.lookAt(0, 0, 0);
  });

  // 2. MODEL TRANSFORMS SYNC
  const mailRotation = useMemo(() => {
    return {
      x: THREE.MathUtils.lerp(0.5, 0, Math.min(1, p * 4)), 
      y: p > 0.1 && p < 0.3 ? (p - 0.1) * 10 : 0, 
    }
  }, [p]);

  return (
    <>
      <color attach="background" args={['#f8fafc']} />
      
      {/* Safe-Mode Lighting (No external HDR needed) */}
      <ambientLight intensity={1.5} />
      <hemisphereLight intensity={0.5} groundColor="#2563eb" />
      <directionalLight position={[10, 10, 10]} intensity={2.5} castShadow />
      <pointLight position={[-10, 5, -5]} intensity={1.5} color="#2563eb" />
      
      {/* DIAGNOSTIC RED BOX (ALWAYS VISIBLE) */}
      <mesh position={[-4, 0, 0]}>
         <boxGeometry args={[1, 1, 1]} />
         <meshBasicMaterial color="red" />
      </mesh>

      <group ref={groupRef}>
        <Float speed={2} rotationIntensity={0.5} floatIntensity={0.5}>
          <MailModel progress={p} rotation={mailRotation} />
        </Float>
        
        {/* Real-time Data Flow (Active 50% -> 75%) */}
        {progress > 0.45 && <DataFlow progress={progress} />}

        {/* Neural Core Ring (Scene 5) */}
        {progress > 0.45 && <NeuralRing progress={progress} />}
      </group>

      {/* Background Parallax Particles */}
      <Particles progress={progress} />
    </>
  );
};

const Particles = ({ progress }) => {
  const count = 1000;
  const positions = useMemo(() => {
    const pos = new Float32Array(count * 3);
    for (let i = 0; i < count; i++) {
      pos[i * 3] = (Math.random() - 0.5) * 20;
      pos[i * 3 + 1] = (Math.random() - 0.5) * 20;
      pos[i * 3 + 2] = (Math.random() - 0.5) * 20;
    }
    return pos;
  }, []);

  const ref = useRef();
  useFrame((state) => {
    ref.current.rotation.y += 0.001;
    ref.current.position.y = progress * 2;
  });

  return (
    <points ref={ref}>
      <bufferGeometry>
        <bufferAttribute
          attach="attributes-position"
          count={positions.length / 3}
          array={positions}
          itemSize={3}
        />
      </bufferGeometry>
      <pointsMaterial size={0.02} color="#cbd5e1" transparent opacity={0.4} />
    </points>
  );
};

const NeuralRing = ({ progress }) => {
  const meshRef = useRef();
  const flowIntensity = progress > 0.45 && progress < 0.8 ? (progress - 0.45) * 4 : 0;

  useFrame((state) => {
    if (!meshRef.current) return;
    meshRef.current.rotation.z += 0.01;
    meshRef.current.scale.setScalar(1 + Math.sin(state.clock.elapsedTime * 4) * 0.05);
  });

  return (
    <mesh ref={meshRef} rotation={[Math.PI / 2, 0, 0]} scale={flowIntensity}>
      <ringGeometry args={[3.5, 3.6, 64]} />
      <meshBasicMaterial 
        color="#2563eb" 
        transparent 
        opacity={flowIntensity * 0.3} 
        blending={THREE.AdditiveBlending}
        side={THREE.DoubleSide}
      />
      {/* Outer Glow Ring */}
      <mesh scale={1.05}>
         <ringGeometry args={[3.6, 3.8, 64]} />
         <meshBasicMaterial color="#2563eb" transparent opacity={flowIntensity * 0.1} side={THREE.DoubleSide} />
      </mesh>
    </mesh>
  );
};
