import React, { useEffect, useRef, useState } from "react";
import * as THREE from "three";

interface Props {
  replayTick: number;
}

type ModelChoice = "h2o" | "co2" | "bohr";

export const MolecularThreeViewer: React.FC<Props> = ({ replayTick }) => {
  const mountRef = useRef<HTMLDivElement | null>(null);
  const [model, setModel] = useState<ModelChoice>("h2o");
  const [webglError, setWebglError] = useState(false);

  useEffect(() => {
    const container = mountRef.current;
    if (!container) return;

    let renderer: THREE.WebGLRenderer | null = null;
    try {
      renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    } catch {
      setWebglError(true);
      return;
    }

    const width = container.clientWidth || 380;
    const height = 240;
    renderer.setSize(width, height);
    container.innerHTML = "";
    container.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 100);
    camera.position.set(0, 0.6, 5.5);

    const ambient = new THREE.AmbientLight(0xffffff, 0.85);
    scene.add(ambient);
    const dirLight = new THREE.DirectionalLight(0xffffff, 1.1);
    dirLight.position.set(4, 6, 5);
    scene.add(dirLight);

    const group = new THREE.Group();
    scene.add(group);

    const makeSphere = (radius: number, color: number, pos: [number, number, number]) => {
      const geo = new THREE.SphereGeometry(radius, 28, 28);
      const mat = new THREE.MeshStandardMaterial({ color, roughness: 0.25, metalness: 0.1 });
      const mesh = new THREE.Mesh(geo, mat);
      mesh.position.set(...pos);
      return mesh;
    };

    const makeBond = (p1: THREE.Vector3, p2: THREE.Vector3) => {
      const dist = p1.distanceTo(p2);
      const geo = new THREE.CylinderGeometry(0.11, 0.11, dist, 16);
      const mat = new THREE.MeshStandardMaterial({ color: 0xcbd5e1, roughness: 0.4 });
      const cyl = new THREE.Mesh(geo, mat);
      cyl.position.copy(p1).add(p2).multiplyScalar(0.5);
      cyl.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), p2.clone().sub(p1).normalize());
      return cyl;
    };

    const electrons: { mesh: THREE.Mesh; radius: number; speed: number; angle: number }[] = [];

    if (model === "h2o") {
      // Water molecule: Oxygen center + two Hydrogens at 104.5 degrees
      const oPos = new THREE.Vector3(0, 0.2, 0);
      const halfAngle = (104.5 / 2) * (Math.PI / 180);
      const bondLen = 1.65;
      const h1Pos = new THREE.Vector3(-Math.sin(halfAngle) * bondLen, 0.2 - Math.cos(halfAngle) * bondLen, 0);
      const h2Pos = new THREE.Vector3(Math.sin(halfAngle) * bondLen, 0.2 - Math.cos(halfAngle) * bondLen, 0);

      group.add(makeSphere(0.68, 0xef4444, [oPos.x, oPos.y, oPos.z]));
      group.add(makeSphere(0.4, 0xf8fafc, [h1Pos.x, h1Pos.y, h1Pos.z]));
      group.add(makeSphere(0.4, 0xf8fafc, [h2Pos.x, h2Pos.y, h2Pos.z]));
      group.add(makeBond(oPos, h1Pos));
      group.add(makeBond(oPos, h2Pos));
    } else if (model === "co2") {
      // Linear CO2: 180 degrees
      const cPos = new THREE.Vector3(0, 0, 0);
      const o1Pos = new THREE.Vector3(-1.8, 0, 0);
      const o2Pos = new THREE.Vector3(1.8, 0, 0);
      group.add(makeSphere(0.58, 0x475569, [0, 0, 0]));
      group.add(makeSphere(0.62, 0xef4444, [-1.8, 0, 0]));
      group.add(makeSphere(0.62, 0xef4444, [1.8, 0, 0]));
      group.add(makeBond(cPos, o1Pos));
      group.add(makeBond(cPos, o2Pos));
    } else {
      // Bohr Atom Model (Carbon: 2 inner, 4 valence electrons)
      group.add(makeSphere(0.45, 0xf59e0b, [0, 0, 0]));
      [1.2, 2.0].forEach((r, idx) => {
        const ringGeo = new THREE.TorusGeometry(r, 0.025, 12, 64);
        const ringMat = new THREE.MeshBasicMaterial({ color: 0x38bdf8 });
        const ring = new THREE.Mesh(ringGeo, ringMat);
        group.add(ring);

        const count = idx === 0 ? 2 : 4;
        for (let i = 0; i < count; i++) {
          const eMesh = makeSphere(0.14, 0x22d3ee, [r, 0, 0]);
          group.add(eMesh);
          electrons.push({
            mesh: eMesh,
            radius: r,
            speed: idx === 0 ? 0.03 : 0.018,
            angle: (i / count) * Math.PI * 2,
          });
        }
      });
    }

    let dragging = false;
    let prevX = 0;
    let prevY = 0;
    const dom = renderer.domElement;
    const onDown = (e: PointerEvent) => {
      dragging = true;
      prevX = e.clientX;
      prevY = e.clientY;
    };
    const onMove = (e: PointerEvent) => {
      if (!dragging) return;
      group.rotation.y += (e.clientX - prevX) * 0.01;
      group.rotation.x += (e.clientY - prevY) * 0.01;
      prevX = e.clientX;
      prevY = e.clientY;
    };
    const onUp = () => {
      dragging = false;
    };
    dom.addEventListener("pointerdown", onDown);
    window.addEventListener("pointermove", onMove);
    window.addEventListener("pointerup", onUp);

    let raf: number;
    const animate = () => {
      if (!dragging) {
        group.rotation.y += 0.006;
      }
      for (const el of electrons) {
        el.angle += el.speed;
        el.mesh.position.set(Math.cos(el.angle) * el.radius, Math.sin(el.angle) * el.radius, 0);
      }
      renderer?.render(scene, camera);
      raf = requestAnimationFrame(animate);
    };
    raf = requestAnimationFrame(animate);

    return () => {
      cancelAnimationFrame(raf);
      dom.removeEventListener("pointerdown", onDown);
      window.removeEventListener("pointermove", onMove);
      window.removeEventListener("pointerup", onUp);
      renderer?.dispose();
    };
  }, [model, replayTick]);

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap gap-2">
        {(
          [
            { id: "h2o", label: "Water H₂O (104.5° Bent)" },
            { id: "co2", label: "Carbon Dioxide CO₂ (180° Linear)" },
            { id: "bohr", label: "Bohr Carbon Atom (2, 4 Shells)" },
          ] as const
        ).map((item) => (
          <button
            key={item.id}
            type="button"
            onClick={() => setModel(item.id)}
            className={`rounded-lg px-2.5 py-1.5 text-xs font-semibold transition ${
              model === item.id
                ? "bg-indigo-600 text-white"
                : "bg-slate-100 text-slate-700 hover:bg-slate-200"
            }`}
          >
            {item.label}
          </button>
        ))}
      </div>

      <div className="relative rounded-xl border border-slate-200 bg-slate-950 p-2">
        {webglError ? (
          <div className="flex h-60 items-center justify-center text-xs text-slate-300">
            WebGL 3D context unavailable on this browser; showing molecular summary: H₂O has 104.5° VSEPR bent geometry.
          </div>
        ) : (
          <div ref={mountRef} className="h-60 w-full cursor-grab active:cursor-grabbing" />
        )}
        <div className="px-2 pb-1 text-center text-[11px] text-slate-400">
          Drag with mouse or touch to rotate 3D model · Red = Oxygen, White = Hydrogen, Grey = Carbon
        </div>
      </div>
    </div>
  );
};
