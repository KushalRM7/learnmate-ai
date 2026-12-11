"""Visual Intelligence Engine: maps academic concepts to accurate interactive visuals, D3 graphs, 3D models, and step highlights."""

from typing import Any, Dict, List


VISUAL_LIBRARY: Dict[str, Dict[str, Any]] = {
    "newton_second_law": {
        "visual_key": "newton_second_law",
        "title": "Newton's Second Law Simulator (F = m × a)",
        "subject": "Physics",
        "visual_type": "simulation",
        "description": "Interactive force-mass-acceleration laboratory. Adjust Force (N) and Mass (kg) to see live acceleration a = F / m and vector arrows.",
        "accuracy_note": "Computed dynamically from exact classical mechanics relation a = F / m (assuming frictionless horizontal surface unless friction is noted).",
        "steps": [
            {
                "step_index": 0,
                "label": "Identify Force & Mass",
                "highlight": "force_vector",
                "caption": "An unbalanced net force F pushes on an object of mass m.",
                "preset": {"force": 20, "mass": 4},
            },
            {
                "step_index": 1,
                "label": "Observe Acceleration (a = F/m)",
                "highlight": "acceleration_arrow",
                "caption": "With F = 20 N and m = 4 kg, acceleration is 5 m/s² in the direction of net force.",
                "preset": {"force": 20, "mass": 4},
            },
            {
                "step_index": 2,
                "label": "Double the Mass -> Half Acceleration",
                "highlight": "mass_block",
                "caption": "Increasing mass to 8 kg with the same 20 N force cuts acceleration to 2.5 m/s².",
                "preset": {"force": 20, "mass": 8},
            },
            {
                "step_index": 3,
                "label": "Double the Force -> Double Acceleration",
                "highlight": "motion_track",
                "caption": "Increasing force to 40 N on 4 kg doubles acceleration to 10 m/s².",
                "preset": {"force": 40, "mass": 4},
            },
        ],
        "video_resources": [
            {"title": "Khan Academy — Newton's Second Law of Motion", "url": "https://www.khanacademy.org/science/physics/forces-newtons-laws/newtons-laws-of-motion/v/newton-s-second-law-of-motion", "source": "Khan Academy"},
            {"title": "PhET Interactive Simulation — Forces and Motion: Basics", "url": "https://phet.colorado.edu/en/simulations/forces-and-motion-basics", "source": "PhET Colorado"},
        ],
    },
    "ohms_law_circuit": {
        "visual_key": "ohms_law_circuit",
        "title": "Electric Circuit & Ohm's Law Lab (V = I × R)",
        "subject": "Physics",
        "visual_type": "simulation",
        "description": "Interactive DC circuit showing charge flow speed, voltage source (V), resistance (Ω), and live current I = V / R.",
        "accuracy_note": "Current is calculated directly from Ohm's Law I = V / R for ohmic conductors at constant temperature.",
        "steps": [
            {
                "step_index": 0,
                "label": "Voltage Push",
                "highlight": "battery_source",
                "caption": "The battery creates potential difference V that pushes electrons around the closed loop.",
                "preset": {"voltage": 12, "resistance": 4},
            },
            {
                "step_index": 1,
                "label": "Resistance Opposition",
                "highlight": "resistor_coil",
                "caption": "The resistor R limits charge flow, converting electrical energy into heat or light.",
                "preset": {"voltage": 12, "resistance": 6},
            },
            {
                "step_index": 2,
                "label": "Measure Current (I = V/R)",
                "highlight": "current_flow",
                "caption": "Higher voltage increases current; higher resistance decreases current.",
                "preset": {"voltage": 24, "resistance": 6},
            },
        ],
        "video_resources": [
            {"title": "PhET — Circuit Construction Kit: DC", "url": "https://phet.colorado.edu/en/simulations/circuit-construction-kit-dc", "source": "PhET Colorado"},
            {"title": "Khan Academy — Ohm's Law & Circuits", "url": "https://www.khanacademy.org/science/physics/circuits-topic/circuits-resistance/v/circuits-part-1", "source": "Khan Academy"},
        ],
    },
    "wave_optics": {
        "visual_key": "wave_optics",
        "title": "Wave Motion & Frequency Visualizer",
        "subject": "Physics",
        "visual_type": "graph",
        "description": "Real-time sinusoidal wave plotter y(x, t) = A sin(kx - ωt) showing amplitude, wavelength λ, and frequency f.",
        "accuracy_note": "Plotted from exact wave equation y = A * sin(2πx/λ - ωt).",
        "math_config": {"expression": "A * sin(k * x - w * t)", "default_a": 1.5, "default_k": 1.5},
        "steps": [
            {"step_index": 0, "label": "Amplitude (A)", "highlight": "amplitude_marker", "caption": "Amplitude is the maximum displacement from the equilibrium center line."},
            {"step_index": 1, "label": "Wavelength (λ)", "highlight": "wavelength_span", "caption": "Wavelength is the horizontal distance between two consecutive crests."},
            {"step_index": 2, "label": "Frequency & Speed", "highlight": "wave_curve", "caption": "Wave speed follows v = f × λ."},
        ],
        "video_resources": [
            {"title": "PhET — Wave on a String", "url": "https://phet.colorado.edu/en/simulations/wave-on-a-string", "source": "PhET Colorado"},
        ],
    },
    "calculus_derivative": {
        "visual_key": "calculus_derivative",
        "title": "Interactive Calculus & Tangent Slope Grapher (D3.js)",
        "subject": "Mathematics",
        "visual_type": "graph",
        "description": "Exact D3.js mathematical plotter for f(x) = ax² + bx + c or sin(x), with movable tangent line showing instantaneous derivative f'(x).",
        "accuracy_note": "Curve points and tangent slope f'(x₀) are evaluated analytically from exact algebraic derivatives.",
        "math_config": {"fn_type": "quadratic", "a": 0.5, "b": 0, "c": 0, "x0": 1.5},
        "steps": [
            {"step_index": 0, "label": "Plot the Function f(x)", "highlight": "function_curve", "caption": "Every point (x, f(x)) maps input x to output y on the Cartesian plane."},
            {"step_index": 1, "label": "Secant to Tangent Limit", "highlight": "secant_delta", "caption": "As Δx shrinks toward 0, the secant line turns into the tangent at x₀."},
            {"step_index": 2, "label": "Instantaneous Derivative f'(x₀)", "highlight": "tangent_line", "caption": "The slope of the tangent line equals the exact derivative dy/dx at that point."},
        ],
        "video_resources": [
            {"title": "3Blue1Brown — Essence of Calculus", "url": "https://www.youtube.com/playlist?list=PLZHQObOWTQDMsr9K-rj53DwVRMYO3t5Yr", "source": "3Blue1Brown"},
            {"title": "Khan Academy — Differential Calculus", "url": "https://www.khanacademy.org/math/differential-calculus", "source": "Khan Academy"},
        ],
    },
    "algebra_functions": {
        "visual_key": "algebra_functions",
        "title": "Algebraic Function & Roots Explorer (D3.js)",
        "subject": "Mathematics",
        "visual_type": "graph",
        "description": "Interactive D3.js function plotter allowing students to vary coefficients a, b, c and watch roots, vertex, and slope update live.",
        "accuracy_note": "Vertex (-b/2a, f(-b/2a)) and discriminant Δ = b² - 4ac are computed mathematically in real time.",
        "math_config": {"fn_type": "quadratic", "a": 1, "b": -2, "c": -3, "x0": 1.0},
        "steps": [
            {"step_index": 0, "label": "Shape & Coefficient a", "highlight": "function_curve", "caption": "The sign and magnitude of 'a' control whether the parabola opens upward or downward."},
            {"step_index": 1, "label": "Roots / x-intercepts", "highlight": "roots_points", "caption": "Where the graph crosses the x-axis, f(x) = 0."},
            {"step_index": 2, "label": "Vertex & Symmetry", "highlight": "tangent_line", "caption": "At the vertex, the slope is 0 and the curve reaches its minimum or maximum."},
        ],
        "video_resources": [
            {"title": "Khan Academy — Quadratic Functions & Equations", "url": "https://www.khanacademy.org/math/algebra/x2f8bb11595b61c86:quadratic-functions-equations", "source": "Khan Academy"},
        ],
    },
    "molecular_3d": {
        "visual_key": "molecular_3d",
        "title": "Interactive 3D Molecular & Atomic Explorer (Three.js)",
        "subject": "Chemistry",
        "visual_type": "molecular_3d",
        "description": "Real interactive Three.js 3D viewer! Drag to rotate Water (H₂O, 104.5° bond angle), Carbon Dioxide (CO₂, linear 180°), or Bohr Atomic Orbitals.",
        "accuracy_note": "Geometry uses accurate VSEPR bond angles (H₂O ≈ 104.5°, CO₂ = 180°, CH₄ = 109.5°) and shell electron counts.",
        "steps": [
            {"step_index": 0, "label": "Central Atom & Valence Shell", "highlight": "central_atom", "caption": "The central atom shares valence electrons to achieve a stable octet."},
            {"step_index": 1, "label": "Covalent Electron Sharing", "highlight": "bonds", "caption": "Bonding pairs occupy regions around the central atom."},
            {"step_index": 2, "label": "3D VSEPR Geometry", "highlight": "bond_angle", "caption": "Lone pairs repel bonding pairs, bending H₂O to a 104.5° angle."},
        ],
        "video_resources": [
            {"title": "PhET — Molecule Shapes 3D", "url": "https://phet.colorado.edu/en/simulations/molecule-shapes", "source": "PhET Colorado"},
        ],
    },
    "sorting_algorithms": {
        "visual_key": "sorting_algorithms",
        "title": "Sorting & Data Structure Step Visualizer",
        "subject": "Computer Science",
        "visual_type": "algorithm",
        "description": "Step-by-step animated comparison & swap visualizer for Bubble Sort, Insertion Sort, and Quick Sort partition logic.",
        "accuracy_note": "Every comparison, swap, and sorted boundary matches the exact deterministic algorithm trace.",
        "steps": [
            {"step_index": 0, "label": "Compare Adjacent Pair", "highlight": "compare_bars", "caption": "Two active elements are compared to check if they are out of order."},
            {"step_index": 1, "label": "Swap if Out of Order", "highlight": "swap_action", "caption": "If left > right, swap their indices so the larger value moves right."},
            {"step_index": 2, "label": "Sorted Boundary Grows", "highlight": "sorted_region", "caption": "After each pass, the largest remaining element locks into its final sorted position."},
        ],
        "video_resources": [
            {"title": "VisuAlgo — Sorting Algorithms Visualization", "url": "https://visualgo.net/en/sorting", "source": "VisuAlgo"},
        ],
    },
    "neural_network": {
        "visual_key": "neural_network",
        "title": "Neural Network Forward Pass & Weights Visualizer",
        "subject": "Computer Science",
        "visual_type": "concept_diagram",
        "description": "Interactive multi-layer perceptron diagram showing inputs xᵢ, weights wᵢⱼ, weighted sum Σwᵢxᵢ + b, and activation output.",
        "accuracy_note": "Node activations compute real sigmoid σ(z) = 1 / (1 + e⁻ᶻ) from adjustable input sliders.",
        "steps": [
            {"step_index": 0, "label": "Input Features", "highlight": "input_layer", "caption": "Raw numerical features enter the input layer."},
            {"step_index": 1, "label": "Weighted Sum in Hidden Layer", "highlight": "hidden_layer", "caption": "Each connection multiplies the input by a learned weight and adds bias."},
            {"step_index": 2, "label": "Activation & Output Prediction", "highlight": "output_layer", "caption": "An activation function turns the weighted sum into a prediction score."},
        ],
        "video_resources": [
            {"title": "3Blue1Brown — But what is a neural network?", "url": "https://www.youtube.com/watch?v=aircAruvnKk", "source": "3Blue1Brown"},
        ],
    },
}


def select_visual_for_topic(topic: str, subject: str = "General") -> Dict[str, Any]:
    """Deterministically map a topic/subject to the most accurate interactive visual template."""
    text = f"{topic} {subject}".lower()

    if any(k in text for k in ("newton", "force", "acceleration", "motion", "inertia", "f = ma", "f=ma", "mechanics")):
        return VISUAL_LIBRARY["newton_second_law"]
    if any(k in text for k in ("ohm", "circuit", "voltage", "current", "resistor", "electric")):
        return VISUAL_LIBRARY["ohms_law_circuit"]
    if any(k in text for k in ("wave", "optics", "frequency", "wavelength", "sine", "oscillation", "sound", "light")):
        return VISUAL_LIBRARY["wave_optics"]
    if any(k in text for k in ("derivative", "calculus", "differentiat", "tangent", "limit", "integral", "rate of change")):
        return VISUAL_LIBRARY["calculus_derivative"]
    if any(k in text for k in ("algebra", "quadratic", "parabola", "function", "polynomial", "equation", "graph")):
        return VISUAL_LIBRARY["algebra_functions"]
    if any(k in text for k in ("molecule", "atom", "bohr", "bond", "chemistry", "water", "h2o", "co2", "reaction", "periodic")):
        return VISUAL_LIBRARY["molecular_3d"]
    if any(k in text for k in ("sort", "bubble", "merge", "quick", "algorithm", "array", "data structure", "binary search", "tree")):
        return VISUAL_LIBRARY["sorting_algorithms"]
    if any(k in text for k in ("neural", "deep learning", "perceptron", "machine learning", "ai", "gradient")):
        return VISUAL_LIBRARY["neural_network"]

    # Smart subject fallback
    subj = subject.lower()
    if "math" in subj:
        return VISUAL_LIBRARY["algebra_functions"]
    if "chem" in subj:
        return VISUAL_LIBRARY["molecular_3d"]
    if "comp" in subj or "cs" in subj or "program" in subj:
        return VISUAL_LIBRARY["sorting_algorithms"]
    return VISUAL_LIBRARY["newton_second_law"]
