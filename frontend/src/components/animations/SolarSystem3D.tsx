"use client";

import React, { useEffect, useRef, useState } from "react";
import * as THREE from "three";

interface Props {
  activeHighlights: string[];
  isPlaying: boolean;
  formula?: string | null;
}

const PLANET_SPECS = [
  { name: "Mercury", radius: 0.35, dist: 3.2, speed: 1.7, color: 0xa8a29e },
  { name: "Venus", radius: 0.52, dist: 4.5, speed: 1.2, color: 0xfbbf24 },
  { name: "Earth", radius: 0.58, dist: 6.1, speed: 0.9, color: 0x38bdf8 },
  { name: "Mars", radius: 0.44, dist: 7.7, speed: 0.72, color: 0xf97316 },
  { name: "Jupiter", radius: 1.05, dist: 10.2, speed: 0.42, color: 0xd97706 },
  { name: "Saturn", radius: 0.88, dist: 12.8, speed: 0.3, color: 0xfde68a },
];

export function SolarSystem3D({ activeHighlights, isPlaying, formula }: Props) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const [webglError, setWebglError] = useState(false);
  const isPlayingRef = useRef(isPlaying);
  isPlayingRef.current = isPlaying;

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    let renderer: THREE.WebGLRenderer | null = null;
    let rafId = 0;

    try {
      const width = container.clientWidth || 580;
      const height = 340;
      const scene = new THREE.Scene();
      scene.background = new THREE.Color(0x090d24);

      const camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 100);
      camera.position.set(0, 12, 19);
      camera.lookAt(0, 0, 0);

      renderer = new THREE.WebGLRenderer({ antialias: true });
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      renderer.setSize(width, height);
      container.innerHTML = "";
      container.appendChild(renderer.domElement);

      const ambient = new THREE.AmbientLight(0xffffff, 0.65);
      const point = new THREE.PointLight(0xfde047, 2.5, 60);
      scene.add(ambient, point);

      const geometries: THREE.BufferGeometry[] = [];
      const materials: THREE.Material[] = [];

      // Sun
      const sunGeo = new THREE.SphereGeometry(1.7, 32, 32);
      const sunMat = new THREE.MeshBasicMaterial({ color: 0xf59e0b });
      geometries.push(sunGeo);
      materials.push(sunMat);
      scene.add(new THREE.Mesh(sunGeo, sunMat));

      const planetMeshes: Array<{ mesh: THREE.Mesh; dist: number; speed: number; angle: number }> = [];

      PLANET_SPECS.forEach((p, idx) => {
        const ringGeo = new THREE.RingGeometry(p.dist - 0.03, p.dist + 0.03, 64);
        const ringMat = new THREE.MeshBasicMaterial({
          color: 0x334155,
          side: THREE.DoubleSide,
        });
        geometries.push(ringGeo);
        materials.push(ringMat);
        const ring = new THREE.Mesh(ringGeo, ringMat);
        ring.rotation.x = Math.PI / 2;
        scene.add(ring);

        const pGeo = new THREE.SphereGeometry(p.radius, 24, 24);
        const pMat = new THREE.MeshStandardMaterial({ color: p.color, roughness: 0.6 });
        geometries.push(pGeo);
        materials.push(pMat);
        const mesh = new THREE.Mesh(pGeo, pMat);
        scene.add(mesh);

        planetMeshes.push({ mesh, dist: p.dist, speed: p.speed, angle: idx * 1.1 });
      });

      let lastTime = performance.now();
      const renderLoop = (now: number) => {
        const dt = Math.min(0.05, (now - lastTime) / 1000);
        lastTime = now;

        if (isPlayingRef.current && !document.hidden) {
          for (const item of planetMeshes) {
            item.angle += item.speed * dt;
            item.mesh.position.set(
              Math.cos(item.angle) * item.dist,
              0,
              Math.sin(item.angle) * item.dist
            );
          }
        } else {
          for (const item of planetMeshes) {
            item.mesh.position.set(
              Math.cos(item.angle) * item.dist,
              0,
              Math.sin(item.angle) * item.dist
            );
          }
        }

        renderer?.render(scene, camera);
        rafId = window.requestAnimationFrame(renderLoop);
      };
      rafId = window.requestAnimationFrame(renderLoop);

      return () => {
        window.cancelAnimationFrame(rafId);
        geometries.forEach((g) => g.dispose());
        materials.forEach((m) => m.dispose());
        renderer?.dispose();
      };
    } catch {
      setWebglError(true);
      return undefined;
    }
  }, []);

  if (webglError) {
    return (
      <div className="flex w-full flex-col items-center">
        <svg
          viewBox="0 0 600 280"
          className="h-auto w-full max-w-2xl rounded-2xl border-2 border-indigo-300 bg-slate-950"
          role="img"
          aria-label="Solar system fallback orbital diagram"
        >
          <circle cx="80" cy="140" r="36" fill="#F59E0B" />
          <text x="80" y="192" textAnchor="middle" className="fill-amber-300 text-xs font-bold">
            Sun
          </text>
          {[150, 210, 275, 340, 420, 505].map((x, idx) => (
            <g key={x}>
              <circle
                cx={x}
                cy="140"
                r={idx === 2 ? 14 : idx === 4 ? 22 : 10}
                fill={idx === 2 ? "#38BDF8" : idx === 3 ? "#F97316" : "#CBD5E1"}
              />
              <text x={x} y="182" textAnchor="middle" className="fill-slate-200 text-[11px] font-bold">
                {PLANET_SPECS[idx]?.name}
              </text>
            </g>
          ))}
        </svg>
        {formula ? (
          <div className="mt-3 rounded-xl border border-indigo-200 bg-indigo-50 px-4 py-2 text-sm font-extrabold text-indigo-950">
            {formula}
          </div>
        ) : null}
      </div>
    );
  }

  return (
    <div className="flex w-full flex-col items-center gap-3">
      <div
        ref={containerRef}
        className="w-full max-w-2xl overflow-hidden rounded-2xl border-2 border-indigo-300 bg-slate-950"
        style={{ minHeight: 340 }}
        aria-label="Interactive 3D Solar System orbits visualization"
      />
      <div className="flex flex-wrap justify-center gap-2 text-xs font-bold text-slate-700">
        <span className="rounded-full bg-amber-100 px-3 py-1 text-amber-900">
          Sun ({activeHighlights.includes("sun-core") ? "Highlighted" : "Center"})
        </span>
        <span className="rounded-full bg-sky-100 px-3 py-1 text-sky-900">
          Earth = 3rd Planet
        </span>
        <span className="rounded-full bg-indigo-100 px-3 py-1 text-indigo-900">
          Three.js 3D Orbits
        </span>
      </div>
      {formula ? (
        <div className="rounded-xl border border-indigo-200 bg-indigo-50 px-4 py-2 text-sm font-extrabold text-indigo-950">
          {formula}
        </div>
      ) : null}
    </div>
  );
}
