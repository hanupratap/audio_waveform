import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FFMpegWriter, FuncAnimation
from matplotlib.collections import LineCollection

# Config
OUTPUT_FILE = "modern_earnings_viz.mp4"
FPS, DURATION_SEC = 60, 12
TOTAL_FRAMES = FPS * DURATION_SEC
RESOLUTION_DPI, WIDTH, HEIGHT = 250, 16, 9

NUM_BARS = 64
LEFT_MARGIN, RIGHT_MARGIN = 0.35, 0.95

PALETTE = ["#83CDCD", "#A6DAD1", "#7EC6CF", "#5FB9B8", "#48A9A6", "#6BC5C0", "#93D5D0"]
BG_COLOR, TEXT_COLOR = "#FFFFFF", "#555555"

NUM_NODES = 20
NODE_COLOR, EDGE_COLOR = "#AAAAAA", "#CCCCCC"
EDGE_ALPHA, EDGE_THRESHOLD = 0.25, 0.18

# Pre-computed values
rng = np.random.default_rng(42)
x_vals = np.linspace(LEFT_MARGIN, RIGHT_MARGIN, NUM_BARS)
BAR_INDICES = np.arange(NUM_BARS, dtype=float)
BAR_PHASES = rng.uniform(0, 2 * np.pi, NUM_BARS)
BAR_GAINS = rng.uniform(0.7, 1.1, NUM_BARS)
JITTER_BASE = BAR_INDICES * 0.7 + BAR_PHASES

NODE_INDICES = np.arange(NUM_NODES)
initial_node_pos = rng.uniform(0.10, 0.90, (NUM_NODES, 2))
node_sizes = rng.uniform(8, 40, NUM_NODES)
EDGE_THRESHOLD_SQ = EDGE_THRESHOLD ** 2
UPPER_TRI = np.triu(np.ones((NUM_NODES, NUM_NODES), dtype=bool), k=1)

EARNINGS_PHRASES = [
    "Welcome to Apple's fiscal year 2024 Q3 earnings call.",
    "Today's call is hosted by Tim Cook and Luca Maestri.",
    "Revenue came in at $83.7 billion, ahead of guidance.",
    "iPhone demand remained resilient across all regions.",
    "Services posted a new all-time high with over one billion paid subscriptions.",
    "Gross margin expanded by 60 basis points year over year.",
    "We'll now open the line for analyst questions.",
]
NUM_PHRASES = len(EARNINGS_PHRASES)
phrase_positions = np.c_[rng.uniform(0.45, 0.85, NUM_PHRASES), rng.uniform(0.6, 0.9, NUM_PHRASES)]


def generate_wave(loop_phase: float) -> np.ndarray:
    """Generate waveform amplitudes based on loop phase."""
    phase = 2 * np.pi * loop_phase
    center = NUM_BARS / 2
    
    carrier = np.sin(phase * 2 - BAR_INDICES * 0.5 + BAR_PHASES * 0.3)
    modulator = np.clip(np.sin(phase * 6 + BAR_PHASES), 0, 1)
    sub_mod = 0.3 * np.sin(phase * 4 + BAR_PHASES * 1.7)
    jitter = 0.2 * np.sin(phase * 12 + BAR_INDICES * 2.0 + BAR_PHASES)
    envelope = np.exp(-((BAR_INDICES - center) ** 2) / (2 * (NUM_BARS / 4) ** 2))
    
    return np.abs((0.45 * carrier + 0.45 * modulator + 0.1 * sub_mod + jitter) * envelope) * 0.6 * BAR_GAINS


# Scene setup
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Roboto", "Arial", "Helvetica", "DejaVu Sans"],
    "figure.facecolor": BG_COLOR,
    "savefig.facecolor": BG_COLOR,
    "axes.facecolor": BG_COLOR,
})

fig, ax = plt.subplots(figsize=(WIDTH, HEIGHT), dpi=RESOLUTION_DPI)
for obj in (fig.patch, ax):
    obj.set_facecolor(BG_COLOR)
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.axis("off")

# Network graph
edge_collection = LineCollection([], colors=EDGE_COLOR, alpha=EDGE_ALPHA, linewidths=1, zorder=0)
ax.add_collection(edge_collection)
nodes_scatter = ax.scatter(*initial_node_pos.T, s=node_sizes, c=NODE_COLOR, alpha=0.4, zorder=1)

# Waveform segments
colors = [PALETTE[i % len(PALETTE)] for i in range(NUM_BARS)]
segments = np.zeros((NUM_BARS, 2, 2))
segments[:, :, 0] = x_vals[:, np.newaxis]
ref_segments = segments.copy()

glow_collection = LineCollection(list(segments), colors="#B7E1E0", linewidths=14, alpha=0.18, capstyle="round", zorder=2)
bar_collection = LineCollection(list(segments), colors=colors, linewidths=5, capstyle="round", zorder=3)
reflect_collection = LineCollection(list(segments), colors=colors, linewidths=5, alpha=0.3, capstyle="round", zorder=4)
for coll in (glow_collection, bar_collection, reflect_collection):
    ax.add_collection(coll)

main_text = ax.text(0.5, 0.8, "", ha="center", va="center", fontsize=11, color=TEXT_COLOR, alpha=0.0, weight="normal", zorder=5)


def update(frame: int):
    loop_phase = (frame % TOTAL_FRAMES) / max(TOTAL_FRAMES - 1, 1)
    
    # Waveform
    jitter_phase = 2 * np.pi * loop_phase * 8 + JITTER_BASE
    amps = np.maximum(generate_wave(loop_phase) + 0.015 * np.sin(jitter_phase) * np.cos(jitter_phase), 0.02)
    half = amps * 0.5
    
    segments[:, 0, 1], segments[:, 1, 1] = 0.5 - half, 0.5 + half
    ref_segments[:, 0, 1] = 0.5 - half - 0.02
    ref_segments[:, 1, 1] = 0.5 - half - 0.02 - amps * 0.4
    
    for coll, segs in [(glow_collection, segments), (bar_collection, segments), (reflect_collection, ref_segments)]:
        coll.set_segments(list(segs))
    
    # Network graph
    t = loop_phase * 2 * np.pi
    offsets = np.c_[0.05 * np.sin(t + NODE_INDICES * 0.5), 0.05 * np.cos(t + NODE_INDICES * 0.3)]
    positions = np.clip(initial_node_pos + offsets, 0.05, 0.95)
    
    dist_sq = np.sum((positions[:, None] - positions[None, :]) ** 2, axis=2)
    i_idx, j_idx = np.where((dist_sq < EDGE_THRESHOLD_SQ) & UPPER_TRI)
    edge_segments = list(np.stack([positions[i_idx], positions[j_idx]], axis=1)) if i_idx.size else []
    edge_collection.set_segments(edge_segments)
    nodes_scatter.set_offsets(positions)
    
    # Text
    phrase_cycle = loop_phase * NUM_PHRASES
    idx, phase_t = int(phrase_cycle) % NUM_PHRASES, phrase_cycle % 1
    
    alpha = phase_t / 0.2 if phase_t < 0.2 else (1 - phase_t) / 0.2 if phase_t > 0.8 else 1.0
    drift_x = 0.02 * np.sin(4 * np.pi * loop_phase + idx)
    drift_y = 0.03 * np.cos(4 * np.pi * loop_phase + idx * 0.3) + (0.02 * (phase_t - 0.7) / 0.3 if phase_t > 0.7 else 0)
    
    main_text.set_position((phrase_positions[idx, 0] + drift_x, phrase_positions[idx, 1] + drift_y))
    main_text.set_text(EARNINGS_PHRASES[idx])
    main_text.set_alpha(alpha * 0.6)
    
    return [edge_collection, nodes_scatter, glow_collection, bar_collection, reflect_collection, main_text]


if __name__ == "__main__":
    print(f"Rendering {TOTAL_FRAMES} frames...")
    writer = FFMpegWriter(fps=FPS, bitrate=8000, codec="libx264", extra_args=["-preset", "fast", "-pix_fmt", "yuv420p"])
    anim = FuncAnimation(fig, update, frames=TOTAL_FRAMES, blit=True)
    anim.save(OUTPUT_FILE, writer=writer, savefig_kwargs={"facecolor": BG_COLOR})
    print(f"Done! Saved to {OUTPUT_FILE}")
