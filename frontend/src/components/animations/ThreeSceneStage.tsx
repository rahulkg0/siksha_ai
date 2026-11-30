"use client";

import React, { useEffect, useRef, useState } from "react";
import * as THREE from "three";

interface Props {
  sceneMode: "moon_phases" | "gravity_orbit" | "solar_system";
  activeHighlights: string[];
  activeStepIndex: number;
  isPlaying: boolean;
  formula?: string | null;
}

const MOON_PHASES = [
  { id: "new", label: "New Moon", step: 1, pct: 0 },
  { id: "crescent", label: "Crescent", step: 2, pct: 25 },
  { id: "quarter", label: "First Quarter", step: 2, pct: 50 },
  { id: "gibbous", label: "Gibbous", step: 3, pct: 75 },
  { id: "full", label: "Full Moon", step: 3, pct: 100 },
];

function MoonPhaseDisc({ pct, active }: { pct: number; active: boolean }) {
  return (
    <svg viewBox="0 0 36 36" className="h-7 w-7" aria-hidden="true">
      <circle
        cx="18"
        cy="18"
        r="14"
        fill="#1E293B"
        stroke={active ? "#D946A8" : "#475569"}
        strokeWidth={active ? 2.5 : 1.5}
      />
      {pct === 25 && <path d="M18 4 A14 14 0 0 1 18 32 A7 14 0 0 0 18 4 Z" fill="#FDE047" />}
      {pct === 50 && <path d="M18 4 A14 14 0 0 1 18 32 Z" fill="#FDE047" />}
      {pct === 75 && <path d="M18 4 A14 14 0 1 1 18 32 A7 14 0 0 1 18 4 Z" fill="#FDE047" />}
      {pct === 100 && <circle cx="18" cy="18" r="13.5" fill="#FDE047" />}
    </svg>
  );
}

export function ThreeSceneStage({
  sceneMode,
  activeStepIndex,
  isPlaying,
  formula,
}: Props) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const [webglError, setWebglError] = useState(false);
  const isPlayingRef = useRef(isPlaying);
  const stepRef = useRef(activeStepIndex);
  isPlayingRef.current = isPlaying;
  stepRef.current = activeStepIndex;

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    let renderer: THREE.WebGLRenderer | null = null;
    let rafId = 0;

    try {
      const width = container.clientWidth || 620;
      const height = 320;
      const scene = new THREE.Scene();
      scene.background = new THREE.Color(0x090d24);

      const camera = new THREE.PerspectiveCamera(44, width / height, 0.1, 120);
      camera.position.set(0, 9.5, 16);
      camera.lookAt(0, 0, 0);

      renderer = new THREE.WebGLRenderer({ antialias: true });
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      renderer.setSize(width, height);
      container.innerHTML = "";
      container.appendChild(renderer.domElement);

      const geometries: THREE.BufferGeometry[] = [];
      const materials: THREE.Material[] = [];

      const ambient = new THREE.AmbientLight(0xffffff, sceneMode === "moon_phases" ? 0.25 : 0.65);
      scene.add(ambient);

      if (sceneMode === "moon_phases") {
        // Sunlight directional beam from left (-X) illuminating 50% of Moon
        const sunLight = new THREE.DirectionalLight(0xfffbeb, 3.0);
        sunLight.position.set(-14, 2, 0);
        scene.add(sunLight);

        const sunGeo = new THREE.SphereGeometry(1.55, 28, 28);
        const sunMat = new THREE.MeshBasicMaterial({ color: 0xf59e0b });
        geometries.push(sunGeo);
        materials.push(sunMat);
        const sunMesh = new THREE.Mesh(sunGeo, sunMat);
        sunMesh.position.set(-8.5, 0, 0);
        scene.add(sunMesh);

        // Earth at orbital center
        const earthGeo = new THREE.SphereGeometry(1.45, 32, 32);
        const earthMat = new THREE.MeshStandardMaterial({ color: 0x2563eb, roughness: 0.55 });
        geometries.push(earthGeo);
        materials.push(earthMat);
        const earth = new THREE.Mesh(earthGeo, earthMat);
        earth.position.set(1.5, 0, 0);
        scene.add(earth);

        // Moon Orbit Ring
        const ringGeo = new THREE.RingGeometry(4.15, 4.25, 64);
        const ringMat = new THREE.MeshBasicMaterial({ color: 0x783ceb, side: THREE.DoubleSide });
        geometries.push(ringGeo);
        materials.push(ringMat);
        const orbitRing = new THREE.Mesh(ringGeo, ringMat);
        orbitRing.rotation.x = Math.PI / 2;
        orbitRing.position.set(1.5, 0, 0);
        scene.add(orbitRing);

        // Orbiting Moon
        const moonGeo = new THREE.SphereGeometry(0.68, 28, 28);
        const moonMat = new THREE.MeshStandardMaterial({ color: 0xf1f5f9, roughness: 0.85 });
        geometries.push(moonGeo);
        materials.push(moonMat);
        const moon = new THREE.Mesh(moonGeo, moonMat);
        scene.add(moon);

        let angle = Math.PI;
        let last = performance.now();
        const loop = (now: number) => {
          const dt = Math.min(0.05, (now - last) / 1000);
          last = now;
          if (isPlayingRef.current && !document.hidden) {
            angle += dt * 0.65;
            earth.rotation.y += dt * 0.5;
          } else {
            const stepAngles = [Math.PI * 0.85, Math.PI, Math.PI * 1.45, 0];
            angle = stepAngles[stepRef.current % stepAngles.length] ?? Math.PI;
          }
          moon.position.set(1.5 + Math.cos(angle) * 4.2, 0, Math.sin(angle) * 4.2);
          renderer?.render(scene, camera);
          rafId = window.requestAnimationFrame(loop);
        };
        rafId = window.requestAnimationFrame(loop);
      } else {
        const pLight = new THREE.PointLight(0xffffff, 2.2, 50);
        pLight.position.set(8, 10, 10);
        scene.add(pLight);

        const earthGeo = new THREE.SphereGeometry(2.2, 32, 32);
        const earthMat = new THREE.MeshStandardMaterial({ color: 0x2563eb, roughness: 0.5 });
        geometries.push(earthGeo);
        materials.push(earthMat);
        const earth = new THREE.Mesh(earthGeo, earthMat);
        scene.add(earth);

        [3.6, 5.1, 6.6].forEach((r) => {
          const rGeo = new THREE.RingGeometry(r - 0.03, r + 0.03, 64);
          const rMat = new THREE.MeshBasicMaterial({ color: 0x783ceb, side: THREE.DoubleSide });
          geometries.push(rGeo);
          materials.push(rMat);
          const ring = new THREE.Mesh(rGeo, rMat);
          ring.rotation.x = Math.PI / 2;
          scene.add(ring);
        });

        const satGeo = new THREE.SphereGeometry(0.45, 20, 20);
        const satMat = new THREE.MeshStandardMaterial({ color: 0xf97316, roughness: 0.4 });
        geometries.push(satGeo);
        materials.push(satMat);
        const sat = new THREE.Mesh(satGeo, satMat);
        scene.add(sat);

        let orbitAngle = 0;
        let last = performance.now();
        const loop = (now: number) => {
          const dt = Math.min(0.05, (now - last) / 1000);
          last = now;
          if (isPlayingRef.current && !document.hidden) {
            orbitAngle += dt * 1.1;
            earth.rotation.y += dt * 0.45;
          }
          sat.position.set(Math.cos(orbitAngle) * 5.1, Math.sin(orbitAngle * 0.5) * 0.8, Math.sin(orbitAngle) * 5.1);
          renderer?.render(scene, camera);
          rafId = window.requestAnimationFrame(loop);
        };
        rafId = window.requestAnimationFrame(loop);
      }

      return () => {
        window.cancelAnimationFrame(rafId);
        geometries.forEach((g) => g.dispose());
        materials.forEach((m) => m.dispose());
        renderer?.dispose();
      };
    } catch {
      setWebglError(true);
    }
  }, [sceneMode]);

  return (
    <div className="flex flex-col gap-3">
      {webglError ? (
        <div className="rounded-xl border border-indigo-200 bg-slate-900 p-6 text-center text-white">
          <p className="text-sm font-bold">
            {sceneMode === "moon_phases"
              ? "Sun illuminates 50% of Moon while Earth observes changing orbital angles."
              : "Earth's gravity pulls all mass radially inward at 9.8 m/s²."}
          </p>
        </div>
      ) : (
        <div className="relative overflow-hidden rounded-xl border border-slate-700 bg-[#090d24]">
          <div
            ref={containerRef}
            className="w-full"
            aria-label={`Interactive 3D simulation for ${sceneMode}`}
          />
          {sceneMode === "moon_phases" ? (
            <div className="pointer-events-none absolute left-3 top-3 flex flex-wrap gap-1.5">
              <span className="rounded-md bg-amber-500/90 px-2 py-0.5 text-[10px] font-bold text-slate-950">
                Sun (Light Rays →)
              </span>
              <span className="rounded-md bg-blue-600/90 px-2 py-0.5 text-[10px] font-bold text-white">
                Earth (Observer)
              </span>
              <span className="rounded-md bg-slate-200/90 px-2 py-0.5 text-[10px] font-bold text-slate-950">
                Moon (Orbiting 29.5d)
              </span>
            </div>
          ) : null}
        </div>
      )}

      {sceneMode === "moon_phases" ? (
        <div className="grid grid-cols-5 gap-1.5 rounded-xl border border-slate-200 bg-slate-50 p-2.5">
          {MOON_PHASES.map((ph) => {
            const isActive = activeStepIndex === ph.step || (activeStepIndex === 0 && ph.id === "new");
            return (
              <div
                key={ph.id}
                className={`flex flex-col items-center gap-1 rounded-lg border p-1.5 text-center transition ${
                  isActive ? "border-[#783CEB] bg-violet-50 shadow-xs" : "border-slate-200 bg-white"
                }`}
              >
                <MoonPhaseDisc pct={ph.pct} active={isActive} />
                <span className="text-[10px] font-bold text-[#15172B]">{ph.label}</span>
              </div>
            );
          })}
        </div>
      ) : null}

      {formula ? (
        <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-indigo-200 bg-indigo-50 px-3.5 py-2 text-xs font-bold text-indigo-950">
          <span>
            {sceneMode === "moon_phases"
              ? "Sun lights 50% of Moon → Earth views New, Crescent, Quarter, Gibbous & Full phases"
              : "Earth's Gravity pulls all mass toward its center (g = 9.8 m/s²)"}
          </span>
          <span className="rounded-md bg-indigo-600 px-2.5 py-0.5 text-[11px] font-bold text-white">
            {formula}
          </span>
        </div>
      ) : null}
    </div>
  );
}
