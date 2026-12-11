import React, { useEffect, useState } from "react";

interface Props {
  activeHighlight?: string | null;
  preset?: Record<string, number>;
  replayTick: number;
}

export const OhmsLawCircuitSim: React.FC<Props> = ({ activeHighlight, preset, replayTick }) => {
  const [voltage, setVoltage] = useState<number>(preset?.voltage ?? 12);
  const [resistance, setResistance] = useState<number>(preset?.resistance ?? 4);
  const [phase, setPhase] = useState<number>(0);

  useEffect(() => {
    if (preset?.voltage !== undefined) setVoltage(preset.voltage);
    if (preset?.resistance !== undefined) setResistance(preset.resistance);
  }, [preset?.voltage, preset?.resistance]);

  const current = Number((voltage / Math.max(1, resistance)).toFixed(2));
  const power = Number((voltage * current).toFixed(1));

  useEffect(() => {
    let raf: number;
    const loop = () => {
      setPhase((prev) => (prev + Math.min(4, current * 0.45)) % 400);
      raf = requestAnimationFrame(loop);
    };
    raf = requestAnimationFrame(loop);
    return () => cancelAnimationFrame(raf);
  }, [current, replayTick]);

  // Compute electron dots along rectangular loop (60,35) -> (360,35) -> (360,145) -> (60,145)
  const getPointOnLoop = (d: number) => {
    const p = ((d % 820) + 820) % 820;
    if (p < 300) return { x: 60 + p, y: 35 };
    if (p < 410) return { x: 360, y: 35 + (p - 300) };
    if (p < 710) return { x: 360 - (p - 410), y: 145 };
    return { x: 60, y: 145 - (p - 710) };
  };

  const dots = Array.from({ length: 12 }, (_, i) => getPointOnLoop(phase * 2.05 + i * 68));

  return (
    <div className="space-y-4">
      <div className="rounded-xl border border-slate-200 bg-slate-950 p-4 text-white">
        <svg viewBox="0 0 420 180" className="w-full h-44">
          {/* Circuit Loop Wire */}
          <rect
            x="60"
            y="35"
            width="300"
            height="110"
            rx="10"
            fill="none"
            stroke={activeHighlight === "current_flow" ? "#22d3ee" : "#475569"}
            strokeWidth="4"
          />

          {/* Battery (Left side) */}
          <g transform="translate(36, 70)">
            <rect
              x="0"
              y="0"
              width="48"
              height="40"
              rx="8"
              fill={activeHighlight === "battery_source" ? "#0ea5e9" : "#1e293b"}
              stroke="#38bdf8"
              strokeWidth="2"
            />
            <text x="24" y="18" textAnchor="middle" fill="#fff" fontSize="11" fontWeight="700">
              {voltage} V
            </text>
            <text x="24" y="32" textAnchor="middle" fill="#bae6fd" fontSize="9">
              Battery
            </text>
          </g>

          {/* Resistor (Top center) */}
          <g transform="translate(155, 17)">
            <rect
              x="0"
              y="0"
              width="110"
              height="36"
              rx="8"
              fill={activeHighlight === "resistor_coil" ? "#ea580c" : "#1e293b"}
              stroke="#fb923c"
              strokeWidth="2"
            />
            <text x="55" y="16" textAnchor="middle" fill="#fff" fontSize="11" fontWeight="700">
              Resistor {resistance} Ω
            </text>
            <text x="55" y="29" textAnchor="middle" fill="#fed7aa" fontSize="9">
              Heat: {power} W
            </text>
          </g>

          {/* Ammeter (Bottom center) */}
          <g transform="translate(160, 127)">
            <rect x="0" y="0" width="100" height="36" rx="18" fill="#064e3b" stroke="#34d399" strokeWidth="2" />
            <text x="50" y="22" textAnchor="middle" fill="#6ee7b7" fontSize="12" fontWeight="700">
              I = {current} A
            </text>
          </g>

          {/* Moving charge carriers */}
          {dots.map((pt, idx) => (
            <circle key={idx} cx={pt.x} cy={pt.y} r="4.5" fill="#fde047" />
          ))}
        </svg>

        <div className="mt-2 grid grid-cols-3 gap-2 rounded-lg bg-slate-900 p-2.5 text-center text-xs">
          <div>
            <div className="text-slate-400">Voltage (V)</div>
            <div className="font-bold text-sky-300">{voltage} V</div>
          </div>
          <div>
            <div className="text-slate-400">Resistance (R)</div>
            <div className="font-bold text-orange-300">{resistance} Ω</div>
          </div>
          <div>
            <div className="text-slate-400">Current (I = V/R)</div>
            <div className="font-bold text-emerald-400">{current} A</div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        <label className="rounded-xl border border-slate-200 bg-white p-3 text-xs">
          <div className="flex justify-between font-semibold text-slate-700">
            <span>Voltage (V)</span>
            <span className="text-sky-600">{voltage} V</span>
          </div>
          <input
            type="range"
            min="2"
            max="24"
            step="1"
            value={voltage}
            onChange={(e) => setVoltage(Number(e.target.value))}
            className="mt-2 w-full accent-sky-600"
          />
        </label>
        <label className="rounded-xl border border-slate-200 bg-white p-3 text-xs">
          <div className="flex justify-between font-semibold text-slate-700">
            <span>Resistance (R)</span>
            <span className="text-orange-600">{resistance} Ω</span>
          </div>
          <input
            type="range"
            min="1"
            max="12"
            step="1"
            value={resistance}
            onChange={(e) => setResistance(Number(e.target.value))}
            className="mt-2 w-full accent-orange-600"
          />
        </label>
      </div>
    </div>
  );
};
