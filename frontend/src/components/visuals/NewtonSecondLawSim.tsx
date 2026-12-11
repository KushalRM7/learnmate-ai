import React, { useEffect, useState } from "react";

interface Props {
  activeHighlight?: string | null;
  preset?: Record<string, number>;
  replayTick: number;
}

export const NewtonSecondLawSim: React.FC<Props> = ({ activeHighlight, preset, replayTick }) => {
  const [force, setForce] = useState<number>(preset?.force ?? 20);
  const [mass, setMass] = useState<number>(preset?.mass ?? 4);
  const [position, setPosition] = useState<number>(0);

  useEffect(() => {
    if (preset?.force !== undefined) setForce(preset.force);
    if (preset?.mass !== undefined) setMass(preset.mass);
  }, [preset?.force, preset?.mass]);

  const acceleration = Number((force / Math.max(0.5, mass)).toFixed(2));

  useEffect(() => {
    setPosition(0);
  }, [replayTick, force, mass]);

  useEffect(() => {
    let frameId: number;
    let t = 0;
    const animate = () => {
      t += 0.025;
      // Exact kinematic displacement s = 0.5 * a * t^2 wrapped smoothly across track
      const dist = (0.5 * acceleration * t * t * 14) % 240;
      setPosition(dist);
      frameId = requestAnimationFrame(animate);
    };
    frameId = requestAnimationFrame(animate);
    return () => cancelAnimationFrame(frameId);
  }, [acceleration, replayTick]);

  const arrowLen = Math.min(90, Math.max(20, force * 1.8));
  const blockSize = Math.min(64, Math.max(32, 26 + mass * 2.4));

  return (
    <div className="space-y-4">
      <div className="rounded-xl border border-slate-200 bg-slate-950 p-4 text-white">
        <svg viewBox="0 0 420 170" className="w-full h-44">
          {/* Track */}
          <line
            x1="20"
            y1="125"
            x2="400"
            y2="125"
            stroke={activeHighlight === "motion_track" ? "#38bdf8" : "#475569"}
            strokeWidth={activeHighlight === "motion_track" ? "4" : "3"}
          />
          {[0, 1, 2, 3, 4, 5, 6, 7].map((tick) => (
            <line
              key={tick}
              x1={40 + tick * 50}
              y1="125"
              x2={40 + tick * 50}
              y2="133"
              stroke="#64748b"
              strokeWidth="1.5"
            />
          ))}

          {/* Moving Mass Block */}
          <g transform={`translate(${40 + position}, ${125 - blockSize})`}>
            <rect
              width={blockSize}
              height={blockSize}
              rx="8"
              fill={activeHighlight === "mass_block" ? "#f59e0b" : "#4f46e5"}
              stroke="#e0e7ff"
              strokeWidth="2"
            />
            <text
              x={blockSize / 2}
              y={blockSize / 2 + 4}
              textAnchor="middle"
              fill="#ffffff"
              fontSize="12"
              fontWeight="700"
            >
              {mass} kg
            </text>

            {/* Force Vector Arrow */}
            <line
              x1={blockSize}
              y1={blockSize / 2}
              x2={blockSize + arrowLen}
              y2={blockSize / 2}
              stroke={activeHighlight === "force_vector" ? "#fb7185" : "#22d3ee"}
              strokeWidth="4"
            />
            <polygon
              points={`${blockSize + arrowLen},${blockSize / 2 - 6} ${blockSize + arrowLen + 10},${blockSize / 2} ${blockSize + arrowLen},${blockSize / 2 + 6}`}
              fill={activeHighlight === "force_vector" ? "#fb7185" : "#22d3ee"}
            />
            <text
              x={blockSize + arrowLen / 2}
              y={blockSize / 2 - 10}
              textAnchor="middle"
              fill="#67e8f9"
              fontSize="11"
              fontWeight="600"
            >
              F = {force} N
            </text>

            {/* Acceleration Indicator above block */}
            <text
              x={blockSize / 2}
              y={-12}
              textAnchor="middle"
              fill={activeHighlight === "acceleration_arrow" ? "#4ade80" : "#cbd5e1"}
              fontSize="11"
              fontWeight="700"
            >
              a = {acceleration} m/s²
            </text>
          </g>
        </svg>

        <div className="mt-2 grid grid-cols-3 gap-2 rounded-lg bg-slate-900 p-2.5 text-center text-xs">
          <div>
            <div className="text-slate-400">Net Force (F)</div>
            <div className="font-bold text-cyan-300">{force} N</div>
          </div>
          <div>
            <div className="text-slate-400">Mass (m)</div>
            <div className="font-bold text-amber-300">{mass} kg</div>
          </div>
          <div>
            <div className="text-slate-400">Acceleration (a = F/m)</div>
            <div className="font-bold text-emerald-400">{acceleration} m/s²</div>
          </div>
        </div>
      </div>

      {/* Live Interactive Sliders */}
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        <label className="rounded-xl border border-slate-200 bg-white p-3 text-xs">
          <div className="flex justify-between font-semibold text-slate-700">
            <span>Applied Force (F)</span>
            <span className="text-indigo-600">{force} N</span>
          </div>
          <input
            type="range"
            min="5"
            max="50"
            step="1"
            value={force}
            onChange={(e) => setForce(Number(e.target.value))}
            className="mt-2 w-full accent-indigo-600"
          />
        </label>
        <label className="rounded-xl border border-slate-200 bg-white p-3 text-xs">
          <div className="flex justify-between font-semibold text-slate-700">
            <span>Object Mass (m)</span>
            <span className="text-amber-600">{mass} kg</span>
          </div>
          <input
            type="range"
            min="1"
            max="15"
            step="0.5"
            value={mass}
            onChange={(e) => setMass(Number(e.target.value))}
            className="mt-2 w-full accent-amber-600"
          />
        </label>
      </div>
    </div>
  );
};
