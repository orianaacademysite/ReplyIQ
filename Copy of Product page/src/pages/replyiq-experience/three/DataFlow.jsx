import React, { useRef, useMemo } from 'react';
import { useFrame } from '@react-three/fiber';
import { Text, Sphere, Float } from '@react-three/drei';
import * as THREE from 'three';

const nodeData = [
  { id: 1, name: 'Classifier', pos: [-4, 2, 0], color: '#3b82f6' },
  { id: 2, name: 'Summarizer', pos: [4, 2, 0], color: '#10b981' },
  { id: 3, name: 'Context Hub', pos: [-4, -2, 0], color: '#8b5cf6' },
  { id: 4, name: 'Generator', pos: [4, -2, 0], color: '#f59e0b' }
];

export const DataFlow = ({ progress }) => {
  const pointsRef = useRef();
  const nodesRef = useRef([]);

  // Data flow range: 50% -> 75%
  const flowIntensity = progress > 0.5 && progress < 0.75 ? (progress - 0.5) * 4 : 0;

  const count = 500;
  const particles = useMemo(() => {
    const data = [];
    for (let i = 0; i < count; i++) {
        data.push({
            position: new THREE.Vector3(
                (Math.random() - 0.5) * 20,
                (Math.random() - 0.5) * 20,
                (Math.random() - 0.5) * 10
            ),
            speed: 0.1 + Math.random() * 0.2,
            targetNode: Math.floor(Math.random() * nodeData.length)
        });
    }
    return data;
  }, []);

  useFrame((state, delta) => {
    if (!pointsRef.current) return;
    
    // Animate Particles towards Mail or Nodes
    const positions = pointsRef.current.geometry.attributes.position.array;
    for (let i = 0; i < count; i++) {
        const p = particles[i];
        const i3 = i * 3;
        
        // Flow towards center
        positions[i3] += (-positions[i3]) * p.speed * flowIntensity;
        positions[i3 + 1] += (-positions[i3 + 1]) * p.speed * flowIntensity;
        positions[i3 + 2] += (0 - positions[i3 + 2]) * p.speed * flowIntensity;

        // Reset if reached center
        if (Math.abs(positions[i3]) < 0.1 && flowIntensity > 0) {
            positions[i3] = (Math.random() - 0.5) * 20;
            positions[i3 + 1] = (Math.random() - 0.5) * 20;
            positions[i3 + 2] = (Math.random() - 0.5) * 10;
        }
    }
    pointsRef.current.geometry.attributes.position.needsUpdate = true;
  });

  return (
    <group>
      {/* PROCESSING NODES */}
      {nodeData.map((node, i) => (
        <ProcessingNode 
            key={node.id} 
            node={node} 
            progress={progress} 
            active={progress > (0.5 + i * 0.05)} 
        />
      ))}

      {/* DATA STREAMS (Particles) */}
      <points ref={pointsRef}>
        <bufferGeometry>
            <bufferAttribute
                attach="attributes-position"
                count={count}
                array={new Float32Array(count * 3)}
                itemSize={3}
            />
        </bufferGeometry>
        <pointsMaterial 
          size={0.08} 
          color="#3b82f6" 
          transparent 
          opacity={flowIntensity * 0.6} 
          blending={THREE.AdditiveBlending}
        />
      </points>

      {/* Neural Network Lines (Conceptual) */}
      <mesh rotation={[0, 0, progress * Math.PI]} scale={flowIntensity}>
        <ringGeometry args={[4, 4.1, 64]} />
        <meshBasicMaterial color="#3b82f6" transparent opacity={0.1} />
      </mesh>
    </group>
  );
};

const ProcessingNode = ({ node, progress, active }) => {
  return (
    <Float speed={2} rotationIntensity={1} floatIntensity={1}>
        <group position={node.pos}>
            <Sphere args={[0.3, 32, 32]}>
                <meshStandardMaterial 
                    color={node.color} 
                    emissive={node.color} 
                    emissiveIntensity={active ? 2 : 0.2} 
                    transparent 
                    opacity={Math.min(1, (progress - 0.4) * 5)} 
                />
            </Sphere>
            <Text
                position={[0, -0.6, 0]}
                fontSize={0.2}
                color="#64748b"
                fontWeight="bold"
                transparent
                opacity={Math.min(1, (progress - 0.4) * 5)}
            >
                {node.name}
            </Text>
            
            {/* Active Data Pulse Ring */}
            {active && (
                <mesh rotation={[-Math.PI / 2, 0, 0]}>
                    <ringGeometry args={[0.4, 0.45, 32]} />
                    <meshBasicMaterial color={node.color} transparent opacity={0.3} />
                </mesh>
            )}
        </group>
    </Float>
  );
};
