import React, { useMemo, useRef, Suspense } from 'react';
import { useFrame } from '@react-three/fiber';
import { Html } from '@react-three/drei';
import * as THREE from 'three';
import { RobotModel } from './RobotModel';

// ─── PRE-ALLOCATED VECTORS (PERFORMANCE) ───
// Reused every frame to avoid GC pressure from `new THREE.Vector3()` allocations
const _cameraTarget = new THREE.Vector3();
const _adjustedLookAt = new THREE.Vector3();

// ─── CINEMATIC CAMERA ───
// Computes target camera position based on scroll progress.
// Writes into the pre-allocated `_cameraTarget` vector instead of creating a new one.
function getCameraTarget(progress, isMobile) {
  const p = progress;

  // Base values: pull further back on mobile due to portrait aspect ratio
  let x = 0;
  let y = isMobile ? 1.0 : 1.2;
  const baseZ = isMobile ? 8.5 : 5.5; 
  let z = baseZ;

  if (p <= 0.15) {
    const t = p / 0.15;
    z = THREE.MathUtils.lerp(baseZ, baseZ - 0.5, t);
  } else if (p <= 0.3) {
    const t = (p - 0.15) / 0.15;
    z = baseZ - 0.5;
    x = THREE.MathUtils.lerp(0, isMobile ? 0.2 : 0.5, t);
  } else if (p <= 0.5) {
    const t = (p - 0.3) / 0.2;
    z = baseZ - 0.5;
    x = THREE.MathUtils.lerp(isMobile ? 0.2 : 0.5, isMobile ? -0.2 : -0.5, t);
  } else if (p <= 0.7) {
    const t = (p - 0.5) / 0.2;
    x = THREE.MathUtils.lerp(isMobile ? -0.2 : -0.5, 0, t);
    z = THREE.MathUtils.lerp(baseZ - 0.5, isMobile ? 7 : 4.2, t);
  } else if (p <= 0.9) {
    const t = (p - 0.7) / 0.2;
    z = isMobile ? 7 : 4.2;
    y = THREE.MathUtils.lerp(isMobile ? 1.0 : 1.2, isMobile ? 1.2 : 1.5, t);
  } else {
    const t = (p - 0.9) / 0.1;
    x = 0;
    y = THREE.MathUtils.lerp(isMobile ? 1.2 : 1.5, isMobile ? 1.0 : 1.2, t);
    z = THREE.MathUtils.lerp(isMobile ? 7 : 4.2, baseZ, t);
  }

  // Write into pre-allocated vector (zero allocation)
  _cameraTarget.set(x, y, z);
}

const CinematicCamera = ({ progressRef, isMobile }) => {
  const lookBaseX = 0;
  const lookBaseY = 1;
  const lookBaseZ = 0;

  useFrame(({ camera, viewport }, delta) => {
    // Read from ref directly (no React re-render needed)
    const progress = progressRef.current;
    getCameraTarget(progress, isMobile);

    // Base offset: on desktop, shift the whole camera system right
    const hOffset = isMobile ? 0 : viewport.width * 0.2;
    
    // Faster lambda (5 vs 3) for crisper, more responsive camera movement
    const lambda = 5;
    camera.position.x = THREE.MathUtils.damp(camera.position.x, _cameraTarget.x + hOffset, lambda, delta);
    camera.position.y = THREE.MathUtils.damp(camera.position.y, _cameraTarget.y, lambda, delta);
    camera.position.z = THREE.MathUtils.damp(camera.position.z, _cameraTarget.z, lambda, delta);
    
    // Reuse pre-allocated look-at vector (no .clone())
    _adjustedLookAt.set(lookBaseX + hOffset, lookBaseY, lookBaseZ);
    camera.lookAt(_adjustedLookAt);
  });

  return null;
};

export const RobotScene = ({ progressRef, isMobile }) => {
  return (
    <>
      {/* Cinematic camera — reads from ref, zero re-renders */}
      <CinematicCamera progressRef={progressRef} isMobile={isMobile} />

      {/* Clean lighting for white UI */}
      <ambientLight intensity={0.7} />
      <directionalLight position={[3, 5, 3]} intensity={1.2} />
      <pointLight position={[0, 1, 1]} intensity={3} color="#93c5fd" />

      {/* Robot system */}
      <group position={isMobile ? [0, 0.5, 0] : [0, 0, 0]}>
        <Suspense
          fallback={
            <Html center>
              <div className="flex flex-col items-center gap-4 w-64">
                <div className="w-12 h-12 border-4 border-blue-600 border-t-transparent rounded-full animate-spin" />
                <span className="text-blue-600 font-black uppercase tracking-widest text-[10px] whitespace-nowrap">
                  Initializing AI Agent...
                </span>
              </div>
            </Html>
          }
        >
          <RobotModel progressRef={progressRef} />
        </Suspense>

        {/* Narrative data effects — use progressRef for zero-allocation reads */}
        <DataFlowController progressRef={progressRef} />
        <NeuralNetworkController progressRef={progressRef} />
      </group>
    </>
  );
};

// ─── CONDITIONAL RENDERERS (read from ref inside useFrame) ───
// These components always mount but conditionally show/hide via opacity,
// avoiding React mount/unmount overhead during scroll.

const DataFlowController = ({ progressRef }) => {
  const inRef = useRef();
  const outRef = useRef();
  
  return (
    <>
      <DataFlow ref={inRef} progressRef={progressRef} direction="in" />
      <DataFlow ref={outRef} progressRef={progressRef} direction="out" />
    </>
  );
};

const NeuralNetworkController = ({ progressRef }) => {
  return <NeuralNetwork progressRef={progressRef} />;
};

// --- DATA EFFECTS ---
const DataFlow = React.forwardRef(({ progressRef, direction }, ref) => {
  const count = 100; // Reduced from 150 for better performance
  const points = useMemo(() => {
    const pos = new Float32Array(count * 3);
    for (let i = 0; i < count; i++) {
      const dist = 5 + Math.random() * 5;
      const angle = Math.random() * Math.PI * 2;
      pos[i * 3] = Math.cos(angle) * dist;
      pos[i * 3 + 1] = Math.sin(angle) * dist;
      pos[i * 3 + 2] = (Math.random() - 0.5) * 5;
    }
    return pos;
  }, []);

  const meshRef = useRef();
  const matRef = useRef();

  useFrame(() => {
    if (!meshRef.current || !matRef.current) return;
    const progress = progressRef.current;
    
    // Determine visibility based on progress (avoiding React mount/unmount)
    const isVisible = direction === 'in' 
      ? (progress > 0.16 && progress < 0.35)
      : (progress > 0.44 && progress < 0.7);
    
    matRef.current.opacity = isVisible ? 0.4 : 0;
    if (!isVisible) return; // Skip computation when invisible

    const pos = meshRef.current.geometry.attributes.position.array;
    for (let i = 0; i < count; i++) {
      const i3 = i * 3;
      if (direction === 'in') {
        pos[i3] *= 0.98;
        pos[i3 + 1] *= 0.98;
        pos[i3 + 2] *= 0.98;
        if (Math.abs(pos[i3]) < 0.1) {
          const dist = 10 + Math.random() * 5;
          const angle = Math.random() * Math.PI * 2;
          pos[i3] = Math.cos(angle) * dist;
          pos[i3 + 1] = Math.sin(angle) * dist;
          pos[i3 + 2] = (Math.random() - 0.5) * 5;
        }
      } else {
        pos[i3] *= 1.02;
        pos[i3 + 1] *= 1.02;
        pos[i3 + 2] *= 1.02;
        if (Math.abs(pos[i3]) > 15) {
          pos[i3] = (Math.random() - 0.5) * 0.5;
          pos[i3 + 1] = (Math.random() - 0.5) * 0.5;
          pos[i3 + 2] = (Math.random() - 0.5) * 0.5;
        }
      }
    }
    meshRef.current.geometry.attributes.position.needsUpdate = true;
  });

  return (
    <points ref={meshRef}>
      <bufferGeometry>
        <bufferAttribute
          attach="attributes-position"
          count={count}
          array={points}
          itemSize={3}
        />
      </bufferGeometry>
      <pointsMaterial
        ref={matRef}
        size={0.06}
        color="#2563eb"
        transparent
        opacity={0}
        blending={THREE.AdditiveBlending}
      />
    </points>
  );
});

const NeuralNetwork = ({ progressRef }) => {
  const meshRef = useRef();
  const matRef = useRef();
  
  useFrame(() => {
    if (!meshRef.current || !matRef.current) return;
    const progress = progressRef.current;
    
    const isVisible = progress > 0.25 && progress < 0.9;
    if (!isVisible) {
      matRef.current.opacity = 0;
      return;
    }
    
    const opacity = Math.min(1, (progress - 0.25) * 4);
    matRef.current.opacity = opacity * 0.1;
    meshRef.current.rotation.z += 0.003;
  });

  return (
    <group ref={meshRef} position={[0, 0, -1]}>
      <mesh rotation={[Math.PI / 2, 0, 0]}>
        <ringGeometry args={[3, 3.02, 64]} />
        <meshBasicMaterial
          ref={matRef}
          color="#2563eb"
          transparent
          opacity={0}
          side={THREE.DoubleSide}
        />
      </mesh>
    </group>
  );
};
