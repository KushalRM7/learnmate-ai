"""Knowledge Map Engine: prerequisite graphs and readiness recommendations across tracks."""

from typing import Any, Dict, List, Optional


KNOWLEDGE_GRAPHS: Dict[str, Dict[str, Any]] = {
    "Mathematics": {
        "nodes": [
            {"id": "algebra", "label": "Algebra & Equations", "level": "School / PU", "prerequisites": []},
            {"id": "functions", "label": "Functions & Graphs", "level": "School / PU", "prerequisites": ["algebra"]},
            {"id": "limits", "label": "Limits & Continuity", "level": "PU / Engineering", "prerequisites": ["functions"]},
            {"id": "differentiation", "label": "Differentiation (Derivatives)", "level": "PU / Engineering", "prerequisites": ["limits"]},
            {"id": "integration", "label": "Integration", "level": "PU / Engineering", "prerequisites": ["differentiation"]},
        ],
    },
    "Physics": {
        "nodes": [
            {"id": "motion", "label": "Motion & Kinematics", "level": "School / PU", "prerequisites": []},
            {"id": "force", "label": "Force & Inertia", "level": "School / PU", "prerequisites": ["motion"]},
            {"id": "newtons_laws", "label": "Newton's Laws of Motion", "level": "School / PU", "prerequisites": ["force"]},
            {"id": "work_energy", "label": "Work, Power & Energy", "level": "PU / Engineering", "prerequisites": ["newtons_laws"]},
            {"id": "ohms_law", "label": "Current & Ohm's Law", "level": "School / PU", "prerequisites": []},
            {"id": "waves", "label": "Waves & Optics", "level": "PU", "prerequisites": ["motion"]},
        ],
    },
    "Chemistry": {
        "nodes": [
            {"id": "atomic_model", "label": "Atomic Structure", "level": "School / PU", "prerequisites": []},
            {"id": "periodic_trends", "label": "Valence & Periodic Trends", "level": "School / PU", "prerequisites": ["atomic_model"]},
            {"id": "chemical_bonding", "label": "Chemical Bonding & Molecules", "level": "PU", "prerequisites": ["periodic_trends"]},
            {"id": "reactions", "label": "Chemical Reactions & Stoichiometry", "level": "PU", "prerequisites": ["chemical_bonding"]},
        ],
    },
    "Computer Science": {
        "nodes": [
            {"id": "arrays", "label": "Arrays & Complexity", "level": "Degree / Engineering", "prerequisites": []},
            {"id": "sorting", "label": "Sorting Algorithms", "level": "Degree / Engineering", "prerequisites": ["arrays"]},
            {"id": "trees", "label": "Trees & Graph Traversal", "level": "Degree / Engineering", "prerequisites": ["arrays", "sorting"]},
            {"id": "neural_networks", "label": "Neural Networks", "level": "Engineering", "prerequisites": ["arrays"]},
        ],
    },
}


def find_prerequisite_recommendation(topic: str, subject: str = "General") -> Optional[Dict[str, str]]:
    """Return the immediate prerequisite concept when a student struggles with a topic."""
    lowered = topic.lower()
    search_subjects = [subject] if subject in KNOWLEDGE_GRAPHS else list(KNOWLEDGE_GRAPHS.keys())
    for subj in search_subjects:
        nodes = KNOWLEDGE_GRAPHS[subj]["nodes"]
        node_map = {n["id"]: n for n in nodes}
        for node in nodes:
            if any(token in lowered for token in node["label"].lower().split() if len(token) > 3) or node["id"] in lowered:
                prereqs = node.get("prerequisites", [])
                if prereqs:
                    prereq_labels = [node_map[p]["label"] for p in prereqs if p in node_map]
                    if prereq_labels:
                        return {
                            "subject": subj,
                            "current_topic": node["label"],
                            "prerequisite": prereq_labels[0],
                            "message": (
                                f"If you're finding {node['label']} tricky, let's quickly revise "
                                f"{', '.join(prereq_labels)} first — it builds the foundation!"
                            ),
                        }
    return None


def build_student_knowledge_map(mastery_records: List[Any]) -> Dict[str, Any]:
    """Overlay the student's actual ConceptMastery records onto the curriculum knowledge graph."""
    mastery_lookup: Dict[str, float] = {}
    for rec in mastery_records:
        mastery_lookup[rec.topic.lower()] = float(rec.mastery_score)

    tracks: List[Dict[str, Any]] = []
    for subj, graph in KNOWLEDGE_GRAPHS.items():
        enriched_nodes = []
        edges = []
        for node in graph["nodes"]:
            matched_score = None
            for topic_name, score in mastery_lookup.items():
                if node["id"] in topic_name or any(
                    w in topic_name for w in node["label"].lower().split() if len(w) > 3
                ):
                    matched_score = score
                    break

            status = "not_started"
            if matched_score is not None:
                status = "strong" if matched_score >= 75 else ("building" if matched_score >= 45 else "needs_review")

            enriched_nodes.append(
                {
                    "id": node["id"],
                    "label": node["label"],
                    "subject": subj,
                    "level": node["level"],
                    "prerequisites": node["prerequisites"],
                    "mastery_score": round(matched_score, 1) if matched_score is not None else None,
                    "status": status,
                }
            )
            for p in node["prerequisites"]:
                edges.append({"from": p, "to": node["id"]})

        tracks.append({"subject": subj, "nodes": enriched_nodes, "edges": edges})

    return {"tracks": tracks}
