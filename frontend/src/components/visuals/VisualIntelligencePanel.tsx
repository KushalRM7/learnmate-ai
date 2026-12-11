import React, { useState } from "react";
import { ExternalLink, PlayCircle, RotateCcw, Sparkles } from "lucide-react";
import type { VisualPayload } from "../../types";
import { MathGraphD3 } from "./MathGraphD3";
import { MolecularThreeViewer } from "./MolecularThreeViewer";
import { NeuralNetworkDiagram } from "./NeuralNetworkDiagram";
import { NewtonSecondLawSim } from "./NewtonSecondLawSim";
import { OhmsLawCircuitSim } from "./OhmsLawCircuitSim";
import { SortingAlgorithmVisualizer } from "./SortingAlgorithmVisualizer";

interface Props {
  visual: VisualPayload;
  activeStepIndex: number;
  onSelectStep: (index: number) => void;
}

export const VisualIntelligencePanel: React.FC<Props> = ({
  visual,
  activeStepIndex,
  onSelectStep,
}) => {
  const [replayTick, setReplayTick] = useState(0);

  const steps = visual.steps || [];
  const currentStep = steps[activeStepIndex] || steps[0];
  const highlight = currentStep?.highlight || null;
  const preset = currentStep?.preset;

  const renderVisual = () => {
    switch (visual.visual_key) {
      case "newton_second_law":
        return <NewtonSecondLawSim activeHighlight={highlight} preset={preset} replayTick={replayTick} />;
      case "ohms_law_circuit":
        return <OhmsLawCircuitSim activeHighlight={highlight} preset={preset} replayTick={replayTick} />;
      case "calculus_derivative":
      case "algebra_functions":
      case "wave_optics":
        return <MathGraphD3 visualKey={visual.visual_key} activeHighlight={highlight} replayTick={replayTick} />;
      case "molecular_3d":
        return <MolecularThreeViewer replayTick={replayTick} />;
      case "sorting_algorithms":
        return <SortingAlgorithmVisualizer replayTick={replayTick} />;
      case "neural_network":
        return <NeuralNetworkDiagram activeHighlight={highlight} />;
      default:
        return <NewtonSecondLawSim activeHighlight={highlight} preset={preset} replayTick={replayTick} />;
    }
  };

  return (
    <div className="flex h-full flex-col rounded-2xl border border-slate-200 bg-white p-4 shadow-sm sm:p-5">
      <div className="flex flex-wrap items-start justify-between gap-2 border-b border-slate-100 pb-3">
        <div>
          <div className="inline-flex items-center gap-1.5 rounded-full bg-indigo-50 px-2.5 py-0.5 text-[11px] font-bold text-indigo-700">
            <Sparkles className="h-3 w-3" />
            Visual Intelligence · {visual.subject}
          </div>
          <h3 className="mt-1 text-base font-bold text-slate-900">{visual.title}</h3>
          <p className="text-xs text-slate-500">{visual.description}</p>
        </div>
        <button
          type="button"
          onClick={() => {
            onSelectStep(0);
            setReplayTick((t) => t + 1);
          }}
          className="inline-flex items-center gap-1 rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-100"
        >
          <RotateCcw className="h-3.5 w-3.5" />
          Replay
        </button>
      </div>

      {/* Synchronized Visual Steps */}
      {steps.length > 0 && (
        <div className="my-3 space-y-2">
          <div className="flex flex-wrap gap-1.5">
            {steps.map((step, idx) => (
              <button
                key={step.step_index}
                type="button"
                onClick={() => onSelectStep(idx)}
                className={`rounded-lg px-2.5 py-1 text-xs font-semibold transition ${
                  idx === activeStepIndex
                    ? "bg-indigo-600 text-white shadow-sm"
                    : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                }`}
              >
                Step {idx + 1}: {step.label}
              </button>
            ))}
          </div>
          {currentStep && (
            <div className="rounded-xl border border-indigo-100 bg-indigo-50/70 px-3 py-2 text-xs text-indigo-950">
              <strong>Visual Sync:</strong> {currentStep.caption}
            </div>
          )}
        </div>
      )}

      {/* Interactive Renderer */}
      <div className="flex-1">{renderVisual()}</div>

      {/* Scientific / Mathematical Accuracy Notice */}
      {visual.accuracy_note && (
        <div className="mt-3 rounded-xl border border-emerald-100 bg-emerald-50/70 px-3 py-2 text-[11px] text-emerald-900">
          <strong>Accuracy:</strong> {visual.accuracy_note}
        </div>
      )}

      {/* Legitimate Educational Video Resources */}
      {visual.video_resources && visual.video_resources.length > 0 && (
        <div className="mt-3 border-t border-slate-100 pt-3">
          <div className="mb-1.5 flex items-center gap-1.5 text-xs font-bold text-slate-700">
            <PlayCircle className="h-4 w-4 text-teal-600" />
            Curated Visual & Video Resources
          </div>
          <div className="flex flex-wrap gap-2">
            {visual.video_resources.map((vid, idx) => (
              <a
                key={idx}
                href={vid.url}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1 rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:border-indigo-300 hover:text-indigo-700"
              >
                <span>{vid.title}</span>
                <ExternalLink className="h-3 w-3" />
              </a>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
