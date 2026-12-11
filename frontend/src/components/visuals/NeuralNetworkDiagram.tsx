import React, { useState } from "react";

interface Props {
  activeHighlight?: string | null;
}

const sigmoid = (z: number) => 1 / (1 + Math.exp(-z));

export const NeuralNetworkDiagram: React.FC<Props> = ({ activeHighlight }) => {
  const [x1, setX1] = useState(0.8);
  const [x2, setX2] = useState(0.4);
  const [w1, setW1] = useState(1.2);
  const [w2, setW2] = useState(-0.6);

  const h1 = sigmoid(x1 * w1 + x2 * w2 + 0.1);
  const h2 = sigmoid(x1 * 0.5 + x2 * 1.1 - 0.2);
  const output = sigmoid(h1 * 1.4 + h2 * 0.9 - 0.5);

  return (
    <div className="space-y-3">
      <div className="rounded-xl border border-slate-200 bg-slate-950 p-4 text-white">
        <svg viewBox="0 0 420 190" className="w-full h-44">
          {/* Connections */}
          <line x1="80" y1="55" x2="205" y2="55" stroke="#38bdf8" strokeWidth={Math.max(1.5, Math.abs(w1) * 2.2)} opacity="0.7" />
          <line x1="80" y1="135" x2="205" y2="55" stroke="#fb7185" strokeWidth={Math.max(1.5, Math.abs(w2) * 2.2)} opacity="0.7" />
          <line x1="80" y1="55" x2="205" y2="135" stroke="#64748b" strokeWidth="1.5" opacity="0.6" />
          <line x1="80" y1="135" x2="205" y2="135" stroke="#64748b" strokeWidth="2" opacity="0.6" />
          <line x1="205" y1="55" x2="340" y2="95" stroke="#34d399" strokeWidth="2.5" opacity="0.85" />
          <line x1="205" y1="135" x2="340" y2="95" stroke="#34d399" strokeWidth="2" opacity="0.75" />

          {/* Input Nodes */}
          <g>
            <circle cx="80" cy="55" r="22" fill={activeHighlight === "input_layer" ? "#0284c7" : "#1e293b"} stroke="#38bdf8" strokeWidth="2.5" />
            <text x="80" y="59" textAnchor="middle" fill="#fff" fontSize="11" fontWeight="700">x₁={x1}</text>
            <circle cx="80" cy="135" r="22" fill={activeHighlight === "input_layer" ? "#0284c7" : "#1e293b"} stroke="#38bdf8" strokeWidth="2.5" />
            <text x="80" y="139" textAnchor="middle" fill="#fff" fontSize="11" fontWeight="700">x₂={x2}</text>
          </g>

          {/* Hidden Nodes */}
          <g>
            <circle cx="205" cy="55" r="22" fill={activeHighlight === "hidden_layer" ? "#7c3aed" : "#1e293b"} stroke="#a78bfa" strokeWidth="2.5" />
            <text x="205" y="59" textAnchor="middle" fill="#fff" fontSize="11" fontWeight="700">{h1.toFixed(2)}</text>
            <circle cx="205" cy="135" r="22" fill={activeHighlight === "hidden_layer" ? "#7c3aed" : "#1e293b"} stroke="#a78bfa" strokeWidth="2.5" />
            <text x="205" y="139" textAnchor="middle" fill="#fff" fontSize="11" fontWeight="700">{h2.toFixed(2)}</text>
          </g>

          {/* Output Node */}
          <g>
            <circle cx="340" cy="95" r="26" fill={activeHighlight === "output_layer" ? "#059669" : "#1e293b"} stroke="#34d399" strokeWidth="3" />
            <text x="340" y="92" textAnchor="middle" fill="#6ee7b7" fontSize="10">ŷ</text>
            <text x="340" y="106" textAnchor="middle" fill="#fff" fontSize="12" fontWeight="700">{output.toFixed(2)}</text>
          </g>
        </svg>
        <div className="text-center text-xs text-slate-300">
          Live Forward Pass: σ(w₁x₁ + w₂x₂ + b) → Output Probability = <strong className="text-emerald-400">{(output * 100).toFixed(1)}%</strong>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-2.5 text-xs">
        <label className="rounded-xl border border-slate-200 bg-white p-2.5">
          <div className="flex justify-between font-semibold"><span>Input x₁</span><span>{x1}</span></div>
          <input type="range" min="0" max="1" step="0.1" value={x1} onChange={(e) => setX1(Number(e.target.value))} className="mt-1 w-full accent-indigo-600" />
        </label>
        <label className="rounded-xl border border-slate-200 bg-white p-2.5">
          <div className="flex justify-between font-semibold"><span>Input x₂</span><span>{x2}</span></div>
          <input type="range" min="0" max="1" step="0.1" value={x2} onChange={(e) => setX2(Number(e.target.value))} className="mt-1 w-full accent-indigo-600" />
        </label>
        <label className="rounded-xl border border-slate-200 bg-white p-2.5">
          <div className="flex justify-between font-semibold"><span>Weight w₁</span><span>{w1}</span></div>
          <input type="range" min="-2" max="2" step="0.2" value={w1} onChange={(e) => setW1(Number(e.target.value))} className="mt-1 w-full accent-sky-600" />
        </label>
        <label className="rounded-xl border border-slate-200 bg-white p-2.5">
          <div className="flex justify-between font-semibold"><span>Weight w₂</span><span>{w2}</span></div>
          <input type="range" min="-2" max="2" step="0.2" value={w2} onChange={(e) => setW2(Number(e.target.value))} className="mt-1 w-full accent-rose-600" />
        </label>
      </div>
    </div>
  );
};
