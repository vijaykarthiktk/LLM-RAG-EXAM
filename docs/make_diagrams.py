"""Generate architecture + ontology diagrams (matplotlib) for the PDF/README."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from pathlib import Path

OUT = Path(__file__).resolve().parent / "screenshots"


def box(ax, x, y, w, h, title, sub, fc="#e0f2fe", ec="#0369a1"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.03",
                                fc=fc, ec=ec, lw=1.6))
    ax.text(x + w/2, y + h - 0.09, title, ha="center", va="top", fontsize=9.5, weight="bold")
    ax.text(x + w/2, y + h - 0.20, sub, ha="center", va="top", fontsize=7.3, color="#334155")


def arrow(ax, p1, p2):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=13, color="#0f172a", lw=1.4))


def architecture():
    fig, ax = plt.subplots(figsize=(11, 5.2)); ax.set_xlim(0, 11); ax.set_ylim(0, 5.2); ax.axis("off")
    ax.text(5.5, 5.05, "Palantir Foundry Analyst Agent — Architecture", ha="center", fontsize=14, weight="bold")
    box(ax, 0.2, 3.3, 1.9, 1.1, "Business user", "Streamlit / CLI\nquestion + role")
    box(ax, 2.5, 3.3, 2.1, 1.1, "LangGraph agent", "parse → identify → plan\n→ execute → format → review", "#fef3c7", "#b45309")
    box(ax, 5.0, 3.3, 2.0, 1.1, "MCP server", "6 read-only tools\nontology · datasets · query", "#dcfce7", "#15803d")
    box(ax, 7.4, 3.3, 1.7, 1.1, "Foundry store", "ontology.json\ndatasets.json + 7 CSVs", "#e0e7ff", "#4338ca")
    box(ax, 9.4, 3.3, 1.4, 1.1, "Audit log", "audit_log.jsonl\nevery decision", "#ffe4e6", "#be123c")
    box(ax, 2.5, 1.2, 2.1, 1.1, "Pydantic AI types", "AnalystAnswer\nQuery · DataLineage", "#f3e8ff", "#7e22ce")
    box(ax, 5.0, 1.2, 2.0, 1.1, "Guardrails", "access scope · no-mutation\nlineage mandatory", "#ffe4e6", "#be123c")
    box(ax, 7.4, 1.2, 1.7, 1.1, "Human analyst", "Approve / Reject\ngate before business use", "#dcfce7", "#15803d")
    box(ax, 9.4, 1.2, 1.4, 1.1, "Eval harness", "10 Q ground truth\n10/10 pass", "#e0f2fe", "#0369a1")
    for a, b in [((2.1, 3.85), (2.5, 3.85)), ((4.6, 3.85), (5.0, 3.85)), ((7.0, 3.85), (7.4, 3.85)),
                 ((4.6, 3.3), (5.8, 2.3)), ((7.0, 1.75), (7.4, 1.75)), ((5.0, 3.3), (3.6, 2.3)),
                 ((9.1, 3.3), (10.1, 2.3)), ((10.1, 3.3), (10.1, 2.3))]:
        arrow(ax, a, b)
    ax.text(5.5, 0.55, "Every answer = AnalystAnswer(question, answer, result, data_lineage, caveats, confidence)  •  Refusals are typed answers too, and are audit-logged.",
            ha="center", fontsize=8.5, style="italic", color="#475569")
    fig.tight_layout(); fig.savefig(OUT / "diagram_architecture.png", dpi=220, bbox_inches="tight"); plt.close(fig)


def ontology():
    fig, ax = plt.subplots(figsize=(11, 4.6)); ax.set_xlim(0, 11); ax.set_ylim(0, 4.6); ax.axis("off")
    ax.text(5.5, 4.45, "Sample Foundry Ontology — objects & links (the reasoning layer)", ha="center", fontsize=13, weight="bold")
    box(ax, 0.3, 2.6, 2.0, 1.0, "Supplier", "S01…S06 • risk_tier")
    box(ax, 3.3, 2.6, 2.2, 1.0, "PurchaseOrder", "PO-1001…1008 • status=open")
    box(ax, 6.5, 2.6, 2.0, 1.0, "Shipment", "SH-01…07 • blocked_at_port")
    box(ax, 9.0, 2.6, 1.7, 1.0, "Port", "PORT-LB strike ⚠", "#fee2e2", "#b91c1c")
    box(ax, 3.3, 0.7, 2.2, 1.0, "Inventory", "on_hand vs reorder_point")
    box(ax, 6.5, 0.7, 2.3, 1.0, "AlternativeSourcing", "backup supplier + capacity", "#dcfce7", "#15803d")
    box(ax, 9.0, 0.7, 1.7, 1.0, "Pricing (locked)", "finance only", "#f3e8ff", "#7e22ce")
    for a, b, lab in [((2.3, 3.1), (3.3, 3.1), "supplies"), ((5.5, 3.1), (6.5, 3.1), "shipped_via"),
                      ((8.5, 3.1), (9.0, 3.1), "arrives_at"), ((4.4, 2.6), (4.4, 1.7), "item"),
                      ((5.5, 1.2), (6.5, 1.2), "has_backup"), ((2.3, 2.8), (9.0, 2.8), "primary_port")]:
        arrow(ax, a, b)
        ax.text((a[0]+b[0])/2, a[1]+0.12, lab, ha="center", fontsize=7.5, style="italic", color="#334155")
    ax.text(5.5, 0.25, "Headline reasoning: Port(strike) → Shipment(blocked) → PO(open) → Supplier(exposed) → AlternativeSourcing(backup) → Inventory(buffer?)",
            ha="center", fontsize=8.5, style="italic", color="#475569")
    fig.tight_layout(); fig.savefig(OUT / "diagram_ontology.png", dpi=220, bbox_inches="tight"); plt.close(fig)


if __name__ == "__main__":
    architecture(); ontology(); print("diagrams ->", OUT)
