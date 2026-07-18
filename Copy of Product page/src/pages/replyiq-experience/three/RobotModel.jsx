import React, { useRef, useEffect } from 'react';
import { useGLTF, useAnimations, Center } from '@react-three/drei';
import { useFrame } from '@react-three/fiber';
import * as THREE from 'three';

export const RobotModel = ({ progressRef }) => {
  const group = useRef();
  const motionGroup = useRef();

  // STEP 1: Load model with built-in animations
  const { scene, animations } = useGLTF('/models/robot_playground.glb');
  const { actions, names, mixer } = useAnimations(animations, group);

  // Set up animation — paused, NO autoplay
  useEffect(() => {
    if (!actions || names.length === 0) return;

    const action = actions[names[0]];
    if (!action) return;

    // Clamp the action so it freezes at boundaries instead of looping
    action.setLoop(THREE.LoopOnce);
    action.clampWhenFinished = true;
    action.play();
    action.paused = true; // DO NOT auto-advance — scroll controls time
  }, [actions, names]);

  // Scroll-driven animation time + smooth scene offsets (frame-rate independent)
  useFrame((state, delta) => {
    if (!actions || names.length === 0) return;

    const action = actions[names[0]];
    if (!action) return;

    // Read progress from ref (zero React re-renders)
    const progress = progressRef.current;

    // ─── SCROLL → ANIMATION TIME (smooth damp) ───
    const clip = action.getClip();
    const targetTime = progress * clip.duration;
    action.time = THREE.MathUtils.damp(action.time, targetTime, 4, delta);

    // Force mixer to evaluate at the manually-set time (0 = no auto-advance)
    mixer.update(0);

    // ─── SUBTLE SCENE-BASED OFFSETS ───
    if (!motionGroup.current) return;

    let targetPosY = 0;
    let targetRotX = 0;
    let targetRotY = 0;
    let targetScale = 0.9;

    if (progress < 0.08) {
      targetPosY = Math.sin(state.clock.elapsedTime) * 0.02;
    } else if (progress < 0.16) {
      targetRotY = 0.1;
    } else if (progress < 0.25) {
      targetRotY = 0.15;
    } else if (progress < 0.35) {
      targetScale = 0.9 + Math.sin(state.clock.elapsedTime * 0.8) * 0.015;
    } else if (progress < 0.44) {
      targetPosY = 0.06;
      targetRotX = -0.03;
    }

    targetScale = THREE.MathUtils.clamp(targetScale, 0.6, 1.5);

    // ─── IDLE BREATHING MOVEMENT ───
    targetPosY += Math.sin(state.clock.elapsedTime * 2) * 0.015;
    targetScale += Math.sin(state.clock.elapsedTime * 2 + Math.PI) * 0.005;

    // Frame-rate independent damping (lambda=5 → crisper response)
    const lambda = 5;
    motionGroup.current.position.y = THREE.MathUtils.damp(motionGroup.current.position.y, targetPosY, lambda, delta);
    motionGroup.current.rotation.x = THREE.MathUtils.damp(motionGroup.current.rotation.x, targetRotX, lambda, delta);
    motionGroup.current.rotation.y = THREE.MathUtils.damp(motionGroup.current.rotation.y, targetRotY, lambda, delta);
    const s = THREE.MathUtils.damp(motionGroup.current.scale.x, targetScale, lambda, delta);
    motionGroup.current.scale.setScalar(s);
  });

  return (
    <Center position={[0, 1, 0]}>
      <group ref={motionGroup}>
        <group ref={group}>
          <primitive object={scene} />
        </group>
      </group>
    </Center>
  );
};

// Preload
useGLTF.preload('/models/robot_playground.glb');

