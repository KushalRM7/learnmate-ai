import React, { useEffect, useMemo, useState } from "react";
import { Pause, Play, RotateCcw, SkipForward } from "lucide-react";

interface SortFrame {
  arr: number[];
  compare: [number, number] | null;
  swapped: boolean;
  sortedFrom: number;
  note: string;
}

function generateBubbleSortFrames(initial: number[]): SortFrame[] {
  const arr = [...initial];
  const frames: SortFrame[] = [
    { arr: [...arr], compare: null, swapped: false, sortedFrom: arr.length, note: "Initial unsorted array" },
  ];
  const n = arr.length;
  for (let i = 0; i < n; i++) {
    let anySwap = false;
    for (let j = 0; j < n - i - 1; j++) {
      frames.push({
        arr: [...arr],
        compare: [j, j + 1],
        swapped: false,
        sortedFrom: n - i,
        note: `Compare index ${j} (${arr[j]}) and index ${j + 1} (${arr[j + 1]})`,
      });
      if (arr[j] > arr[j + 1]) {
        const tmp = arr[j];
        arr[j] = arr[j + 1];
        arr[j + 1] = tmp;
        anySwap = true;
        frames.push({
          arr: [...arr],
          compare: [j, j + 1],
          swapped: true,
          sortedFrom: n - i,
          note: `Swapped! ${arr[j + 1]} moves right toward sorted boundary`,
        });
      }
    }
    if (!anySwap) break;
  }
  frames.push({
    arr: [...arr],
    compare: null,
    swapped: false,
    sortedFrom: 0,
    note: "Array is completely sorted!",
  });
  return frames;
}

export const SortingAlgorithmVisualizer: React.FC<{ replayTick: number }> = ({ replayTick }) => {
  const frames = useMemo(() => generateBubbleSortFrames([42, 18, 65, 29, 51, 12]), []);
  const [frameIdx, setFrameIdx] = useState(0);
  const [playing, setPlaying] = useState(false);

  useEffect(() => {
    setFrameIdx(0);
    setPlaying(false);
  }, [replayTick]);

  useEffect(() => {
    if (!playing) return;
    const timer = setInterval(() => {
      setFrameIdx((prev) => {
        if (prev >= frames.length - 1) {
          setPlaying(false);
          return prev;
        }
        return prev + 1;
      });
    }, 650);
    return () => clearInterval(timer);
  }, [playing, frames.length]);

  const current = frames[frameIdx];

  return (
    <div className="space-y-3">
      <div className="rounded-xl border border-slate-200 bg-slate-950 p-4 text-white">
        <div className="flex h-44 items-end justify-center gap-3 px-2">
          {current.arr.map((val, idx) => {
            const isComparing = current.compare && (current.compare[0] === idx || current.compare[1] === idx);
            const isSorted = idx >= current.sortedFrom;
            let barColor = "bg-indigo-500";
            if (isSorted) barColor = "bg-emerald-500";
            if (isComparing) barColor = current.swapped ? "bg-rose-500" : "bg-amber-400";

            return (
              <div key={idx} className="flex flex-1 flex-col items-center gap-1.5">
                <span className="text-xs font-bold text-slate-200">{val}</span>
                <div
                  className={`w-full rounded-t-lg transition-all duration-300 ${barColor}`}
                  style={{ height: `${Math.max(24, val * 1.9)}px` }}
                />
                <span className="text-[10px] text-slate-400">[{idx}]</span>
              </div>
            );
          })}
        </div>
        <div className="mt-3 rounded-lg bg-slate-900 px-3 py-2 text-xs text-cyan-200">
          Step {frameIdx + 1}/{frames.length}: {current.note}
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-2">
        <button
          type="button"
          onClick={() => setPlaying((p) => !p)}
          className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
        >
          {playing ? <Pause className="h-3.5 w-3.5" /> : <Play className="h-3.5 w-3.5" />}
          {playing ? "Pause" : "Auto-Play"}
        </button>
        <button
          type="button"
          onClick={() => setFrameIdx((i) => Math.min(frames.length - 1, i + 1))}
          className="inline-flex items-center gap-1 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
        >
          <SkipForward className="h-3.5 w-3.5" />
          Next Step
        </button>
        <button
          type="button"
          onClick={() => {
            setPlaying(false);
            setFrameIdx(0);
          }}
          className="inline-flex items-center gap-1 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
        >
          <RotateCcw className="h-3.5 w-3.5" />
          Reset
        </button>
      </div>
    </div>
  );
};
