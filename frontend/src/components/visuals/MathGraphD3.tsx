import React, { useEffect, useRef, useState } from "react";
import * as d3 from "d3";

interface Props {
  visualKey: string;
  activeHighlight?: string | null;
  replayTick: number;
}

export const MathGraphD3: React.FC<Props> = ({ visualKey, activeHighlight, replayTick }) => {
  const svgRef = useRef<SVGSVGElement | null>(null);
  const isWave = visualKey === "wave_optics";

  const [a, setA] = useState<number>(isWave ? 1.5 : 0.5);
  const [b, setB] = useState<number>(isWave ? 1.5 : 0);
  const [c, setC] = useState<number>(0);
  const [x0, setX0] = useState<number>(1.5);
  const [deltaX, setDeltaX] = useState<number>(1.2);

  useEffect(() => {
    setA(isWave ? 1.5 : 0.5);
    setB(isWave ? 1.5 : 0);
    setC(0);
    setX0(1.5);
  }, [isWave, replayTick]);

  const evalFn = (x: number) => (isWave ? a * Math.sin(b * x) : a * x * x + b * x + c);
  const evalDeriv = (x: number) => (isWave ? a * b * Math.cos(b * x) : 2 * a * x + b);

  useEffect(() => {
    const svgEl = svgRef.current;
    if (!svgEl) return;

    const width = 440;
    const height = 260;
    const margin = { top: 18, right: 20, bottom: 28, left: 36 };

    const svg = d3.select(svgEl);
    svg.selectAll("*").remove();

    const xScale = d3.scaleLinear().domain([-5, 5]).range([margin.left, width - margin.right]);
    const yScale = d3.scaleLinear().domain([-5, 5]).range([height - margin.bottom, margin.top]);

    // Gridlines
    const xGrid = d3.axisBottom(xScale).ticks(10).tickSize(-(height - margin.top - margin.bottom)).tickFormat(() => "");
    const yGrid = d3.axisLeft(yScale).ticks(10).tickSize(-(width - margin.left - margin.right)).tickFormat(() => "");

    svg
      .append("g")
      .attr("transform", `translate(0,${height - margin.bottom})`)
      .attr("opacity", 0.14)
      .call(xGrid);
    svg
      .append("g")
      .attr("transform", `translate(${margin.left},0)`)
      .attr("opacity", 0.14)
      .call(yGrid);

    // Axes centered at origin
    svg
      .append("line")
      .attr("x1", margin.left)
      .attr("x2", width - margin.right)
      .attr("y1", yScale(0))
      .attr("y2", yScale(0))
      .attr("stroke", "#64748b")
      .attr("stroke-width", 1.5);

    svg
      .append("line")
      .attr("x1", xScale(0))
      .attr("x2", xScale(0))
      .attr("y1", margin.top)
      .attr("y2", height - margin.bottom)
      .attr("stroke", "#64748b")
      .attr("stroke-width", 1.5);

    // Tick labels
    svg
      .append("g")
      .attr("transform", `translate(0,${height - margin.bottom})`)
      .style("font-size", "10px")
      .style("color", "#94a3b8")
      .call(d3.axisBottom(xScale).ticks(5));
    svg
      .append("g")
      .attr("transform", `translate(${margin.left},0)`)
      .style("font-size", "10px")
      .style("color", "#94a3b8")
      .call(d3.axisLeft(yScale).ticks(5));

    // Curve data
    const pts: [number, number][] = d3.range(-5, 5.05, 0.08).map((x) => [x, evalFn(x)]);
    const lineGen = d3
      .line<[number, number]>()
      .defined((d) => d[1] >= -6 && d[1] <= 6)
      .x((d) => xScale(d[0]))
      .y((d) => yScale(d[1]));

    svg
      .append("path")
      .datum(pts)
      .attr("fill", "none")
      .attr("stroke", activeHighlight === "function_curve" || activeHighlight === "wave_curve" ? "#38bdf8" : "#818cf8")
      .attr("stroke-width", 3)
      .attr("d", lineGen);

    if (!isWave) {
      const y0 = evalFn(x0);
      const slope = evalDeriv(x0);

      // Secant line if active or deltaX > 0.1
      const x1 = x0 + deltaX;
      const y1 = evalFn(x1);
      svg
        .append("line")
        .attr("x1", xScale(x0))
        .attr("y1", yScale(y0))
        .attr("x2", xScale(x1))
        .attr("y2", yScale(y1))
        .attr("stroke", activeHighlight === "secant_delta" ? "#f59e0b" : "#94a3b8")
        .attr("stroke-dasharray", "4,4")
        .attr("stroke-width", 2);

      svg.append("circle").attr("cx", xScale(x1)).attr("cy", yScale(y1)).attr("r", 4).attr("fill", "#f59e0b");

      // Tangent line at x0
      const tx1 = x0 - 2.2;
      const tx2 = x0 + 2.2;
      svg
        .append("line")
        .attr("x1", xScale(tx1))
        .attr("y1", yScale(y0 + slope * (tx1 - x0)))
        .attr("x2", xScale(tx2))
        .attr("y2", yScale(y0 + slope * (tx2 - x0)))
        .attr("stroke", activeHighlight === "tangent_line" ? "#34d399" : "#10b981")
        .attr("stroke-width", 2.5);

      svg.append("circle").attr("cx", xScale(x0)).attr("cy", yScale(y0)).attr("r", 5.5).attr("fill", "#34d399");
    } else {
      // Amplitude marker
      svg
        .append("line")
        .attr("x1", xScale(Math.PI / (2 * Math.max(0.4, b))))
        .attr("x2", xScale(Math.PI / (2 * Math.max(0.4, b))))
        .attr("y1", yScale(0))
        .attr("y2", yScale(a))
        .attr("stroke", activeHighlight === "amplitude_marker" ? "#fb7185" : "#f43f5e")
        .attr("stroke-width", 2.5);
    }
  }, [a, b, c, x0, deltaX, activeHighlight, isWave]);

  const y0Val = evalFn(x0).toFixed(2);
  const slopeVal = evalDeriv(x0).toFixed(2);

  return (
    <div className="space-y-3">
      <div className="rounded-xl border border-slate-200 bg-slate-950 p-3 text-white">
        <svg ref={svgRef} viewBox="0 0 440 260" className="w-full h-56" />
        <div className="mt-2 flex flex-wrap items-center justify-between gap-2 rounded-lg bg-slate-900 px-3 py-2 text-xs">
          {isWave ? (
            <>
              <span className="text-indigo-300 font-semibold">
                y(x) = {a} · sin({b}x)
              </span>
              <span className="text-emerald-300">
                Wavelength λ ≈ {( (2 * Math.PI) / Math.max(0.2, b) ).toFixed(2)} units
              </span>
            </>
          ) : (
            <>
              <span className="text-indigo-300 font-semibold">
                f(x) = {a}x² {b >= 0 ? "+" : "-"} {Math.abs(b)}x {c >= 0 ? "+" : "-"} {Math.abs(c)}
              </span>
              <span className="text-emerald-300 font-semibold">
                At x₀ = {x0}: f({x0}) = {y0Val} | Slope f&apos;({x0}) = {slopeVal}
              </span>
            </>
          )}
        </div>
      </div>

      <div className="grid grid-cols-2 gap-2.5 text-xs">
        <label className="rounded-xl border border-slate-200 bg-white p-2.5">
          <div className="flex justify-between font-semibold text-slate-700">
            <span>{isWave ? "Amplitude (A)" : "Coeff a"}</span>
            <span className="text-indigo-600">{a}</span>
          </div>
          <input
            type="range"
            min={isWave ? "0.5" : "-2"}
            max={isWave ? "4" : "2"}
            step="0.25"
            value={a}
            onChange={(e) => setA(Number(e.target.value))}
            className="mt-1.5 w-full accent-indigo-600"
          />
        </label>

        <label className="rounded-xl border border-slate-200 bg-white p-2.5">
          <div className="flex justify-between font-semibold text-slate-700">
            <span>{isWave ? "Wave Number (k)" : "Tangent Point x₀"}</span>
            <span className="text-emerald-600">{isWave ? b : x0}</span>
          </div>
          <input
            type="range"
            min={isWave ? "0.5" : "-3.5"}
            max="3.5"
            step="0.25"
            value={isWave ? b : x0}
            onChange={(e) => (isWave ? setB(Number(e.target.value)) : setX0(Number(e.target.value)))}
            className="mt-1.5 w-full accent-emerald-600"
          />
        </label>

        {!isWave && (
          <>
            <label className="rounded-xl border border-slate-200 bg-white p-2.5">
              <div className="flex justify-between font-semibold text-slate-700">
                <span>Secant Step Δx</span>
                <span className="text-amber-600">{deltaX}</span>
              </div>
              <input
                type="range"
                min="0.1"
                max="2.5"
                step="0.1"
                value={deltaX}
                onChange={(e) => setDeltaX(Number(e.target.value))}
                className="mt-1.5 w-full accent-amber-600"
              />
            </label>
            <label className="rounded-xl border border-slate-200 bg-white p-2.5">
              <div className="flex justify-between font-semibold text-slate-700">
                <span>Vertical Shift c</span>
                <span className="text-slate-600">{c}</span>
              </div>
              <input
                type="range"
                min="-3"
                max="3"
                step="0.5"
                value={c}
                onChange={(e) => setC(Number(e.target.value))}
                className="mt-1.5 w-full accent-slate-600"
              />
            </label>
          </>
        )}
      </div>
    </div>
  );
};
