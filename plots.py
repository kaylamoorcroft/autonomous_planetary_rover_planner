import matplotlib.pyplot as plt
import numpy as np

def plot_replan_comparison(world, orig_timeline, new_timeline, event_t, blocked_cell, filename="replan_comparison.png"):
    fig, axes = plt.subplots(1, 2, figsize=(11, 5), dpi=300)
    titles = [f"1. Original Plan (Horizon = {len(orig_timeline)-1})",
              f"2. Replanned Detour (Event at T={event_t})"]

    # Map terrain strings to integers for clean background coloring
    terrain_code = {"smooth": 0, "rough": 1, "impassable": 2}
    grid = np.zeros((world["max_y"], world["max_x"]))
    for (x, y), t_type in world["terrain_map"].items():
        grid[y, x] = terrain_code[t_type]

    # On the left panel, show the terrain BEFORE blocked_cell became impassable
    grid_before = grid.copy()
    bx, by = blocked_cell
    grid_before[by, bx] = 0  # smooth/passable before the rockslide

    orig_path = [orig_timeline[t]["position"] for t in sorted(orig_timeline)]
    executed_prefix = orig_path[:event_t + 1]
    replanned_suffix = [new_timeline[t]["position"] for t in sorted(new_timeline)]

    for idx, ax in enumerate(axes):
        bg = grid_before if idx == 0 else grid
        # Light grey = smooth, tan = rough, dark almost black = impassable
        cmap = plt.matplotlib.colors.ListedColormap(["#f2f2f2", "#d9c29c", "#333333"])
        ax.imshow(bg, cmap=cmap, origin="lower", vmin=0, vmax=2)

        # Draw gridlines and cell coordinates
        ax.set_xticks(range(world["max_x"]))
        ax.set_yticks(range(world["max_y"]))
        ax.set_xticks(np.arange(-0.5, world["max_x"], 1), minor=True)
        ax.set_yticks(np.arange(-0.5, world["max_y"], 1), minor=True)
        ax.grid(which="minor", color="#bbbbbb", linestyle="-", linewidth=0.8)
        ax.tick_params(which="minor", bottom=False, left=False)

        # Plot initial sample locations
        for (sx, sy), s_name in orig_timeline[0]["sample_loc"].items():
            ax.scatter(sx, sy, marker="*", s=220, color="gold", edgecolor="black", zorder=5, label="Sample" if (sx, sy) == list(orig_timeline[0]["sample_loc"].keys())[0] else "")

        if idx == 0:
            # Left Panel: Full original trajectory
            xs, ys = zip(*orig_path)
            ax.plot(xs, ys, linestyle="--", marker="o", color="#1f77b4", linewidth=2, markersize=5, label="Original Path", zorder=4)
            ax.scatter(xs[0], ys[0], marker="s", s=120, color="green", edgecolor="black", zorder=6, label="Start (0,0)")
        else:
            # Right Panel: Executed prefix + Abandoned old suffix + New detour
            px, py = zip(*executed_prefix)
            ax.plot(px, py, linestyle="-", marker="o", color="#1f77b4", linewidth=2.2, markersize=5, label="Executed (T=0..event)", zorder=4)

            old_rem_x, old_rem_y = zip(*orig_path[event_t:])
            ax.plot(old_rem_x, old_rem_y, linestyle=":", color="red", alpha=0.6, linewidth=1.8, label="Invalidated Path", zorder=3)

            nx, ny = zip(*replanned_suffix)
            ax.plot(nx, ny, linestyle="-", marker="o", color="#2ca02c", linewidth=2.5, markersize=5, label="Replanned Detour", zorder=5)

            # Highlight event position & new rockslide
            ax.scatter(px[-1], py[-1], marker="D", s=130, color="orange", edgecolor="black", zorder=6, label=f"Event Pos (T={event_t})")
            ax.scatter(bx, by, marker="X", s=220, color="red", edgecolor="white", linewidth=1.2, zorder=7, label="New Obstacle")

        ax.set_title(titles[idx], fontsize=11, fontweight="bold", pad=10)
        ax.set_xlabel("X Coordinate")
        ax.set_ylabel("Y Coordinate")
        ax.legend(loc="upper right", fontsize=7.5, framealpha=0.9)

    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    print(f"Saved comparison figure to {filename}")

def plot_unsat_map(env, reason_label="UNSATISFIABLE Mission", filename="unsat_map.png"):
    fig, ax = plt.subplots(figsize=(5.5, 5.5), dpi=300)

    # 0 = smooth, 1 = rough, 2 = impassable
    grid = np.zeros((env.height, env.width))
    for (x, y) in env.rough_cells:
        grid[y, x] = 1
    for (x, y) in env.impassable_cells:
        grid[y, x] = 2

    cmap = plt.matplotlib.colors.ListedColormap(["#f2f2f2", "#d9c29c", "#333333"])
    ax.imshow(grid, cmap=cmap, origin="lower", vmin=0, vmax=2)

    # Gridlines & ticks
    ax.set_xticks(range(env.width))
    ax.set_yticks(range(env.height))
    ax.set_xticks(np.arange(-0.5, env.width, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, env.height, 1), minor=True)
    ax.grid(which="minor", color="#bbbbbb", linestyle="-", linewidth=0.8)
    ax.tick_params(which="minor", bottom=False, left=False)

    # Plot Rover Position
    rx, ry = env.current_pos
    ax.scatter(rx, ry, marker="s", s=160, color="#d62728", edgecolor="black", zorder=5, label=f"Rover ({rx},{ry})")

    # Plot Uncollected Samples
    first_sample = True
    for name, info in env.samples.items():
        if info["status"] == "on_ground":
            sx, sy = info["pos"]
            ax.scatter(
                sx, sy, marker="*", s=240, color="gold", edgecolor="black", zorder=6,
                label="Target Sample" if first_sample else ""
            )
            first_sample = False

    # Add Legend entries for terrain colors
    from matplotlib.patches import Patch
    handles, _ = ax.get_legend_handles_labels()
    legend_handles = handles + [
        Patch(facecolor="#f2f2f2", edgecolor="#bbbbbb", label="Smooth"),
        Patch(facecolor="#d9c29c", edgecolor="#bbbbbb", label="Rough"),
        Patch(facecolor="#333333", edgecolor="#bbbbbb", label="Impassable"),
    ]
    ax.legend(handles=legend_handles, loc="upper right", fontsize=7.5, framealpha=0.92)

    # Title with key resource constraints for your presentation slide
    windows_str = ", ".join(f"[{s},{e}]" for s, e in env.comm_windows) or "None"
    ax.set_title(
        f"{reason_label}\nBattery: {env.current_battery}% | Comm Windows: {windows_str}",
        fontsize=10.5, fontweight="bold", color="#b00020", pad=10
    )
    ax.set_xlabel("X Coordinate")
    ax.set_ylabel("Y Coordinate")

    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.close(fig)
    print(f"📊 Saved UNSAT map plot to {filename}")

def plot_scalability_results(
    grid_labels,
    init_times,
    replan_times,
    init_horizons,
    replan_horizons,
    init_success,
    replan_success,
    filename="scalability_benchmark.png"
):
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(15.5, 4.8), dpi=300)
    x = np.arange(len(grid_labels))
    width = 0.36

    # --- Panel 1: Planning vs. Replanning Solve Time ---
    r1 = ax1.bar(x - width/2, init_times, width, label="Initial Plan", color="#1f77b4", edgecolor="black", linewidth=0.7)
    r2 = ax1.bar(x + width/2, replan_times, width, label="Replan (Post-Event)", color="#2ca02c", edgecolor="black", linewidth=0.7)

    ax1.set_title("1. Solve Time Scaling", fontsize=11, fontweight="bold", pad=10)
    ax1.set_xlabel("Grid Size & Samples", fontsize=9.5)
    ax1.set_ylabel("Mean Solve Time (s)", fontsize=9.5)
    ax1.set_xticks(x)
    ax1.set_xticklabels(grid_labels, fontsize=8.5)
    ax1.grid(axis="y", linestyle="--", alpha=0.5)
    ax1.set_ylim(0, max(init_times) * 1.18)
    ax1.legend(framealpha=0.95, fontsize=8.5)

    for rect in list(r1) + list(r2):
        h = rect.get_height()
        ax1.annotate(f"{h:.2f}s", xy=(rect.get_x() + rect.get_width()/2, h),
                     xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=7.5)

    # --- Panel 2: Plan Horizon (Timesteps Solved) ---
    h1 = ax2.bar(x - width/2, init_horizons, width, label="Initial Horizon (h)", color="#6baed6", edgecolor="black", linewidth=0.7)
    h2 = ax2.bar(x + width/2, replan_horizons, width, label="Replan Horizon (h)", color="#74c476", edgecolor="black", linewidth=0.7)

    ax2.set_title("2. Mean Plan Length (Horizon)", fontsize=11, fontweight="bold", pad=10)
    ax2.set_xlabel("Grid Size & Samples", fontsize=9.5)
    ax2.set_ylabel("Plan Length (Timesteps)", fontsize=9.5)
    ax2.set_xticks(x)
    ax2.set_xticklabels(grid_labels, fontsize=8.5)
    ax2.grid(axis="y", linestyle="--", alpha=0.5)
    ax2.set_ylim(0, max(init_horizons) * 1.18)
    ax2.legend(framealpha=0.95, fontsize=8.5)

    for rect in list(h1) + list(h2):
        val = rect.get_height()
        ax2.annotate(f"{val:.1f}", xy=(rect.get_x() + rect.get_width()/2, val),
                     xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=7.5)

    # --- Panel 3: Mission & Replanning Success Rate ---
    ax3.plot(x, init_success, marker="o", linewidth=2.2, markersize=7, color="#1f77b4", label="Initial Success (%)")
    ax3.plot(x, replan_success, marker="s", linestyle="--", linewidth=2.2, markersize=7, color="#ff7f0e", label="Replan Recovery (%)")

    ax3.set_title("3. Mission & Recovery Rate", fontsize=11, fontweight="bold", pad=10)
    ax3.set_xlabel("Grid Size & Samples", fontsize=9.5)
    ax3.set_ylabel("Success Rate (%)", fontsize=9.5)
    ax3.set_xticks(x)
    ax3.set_xticklabels(grid_labels, fontsize=8.5)
    ax3.set_ylim(0, 112)
    ax3.grid(True, linestyle="--", alpha=0.5)
    ax3.legend(loc="lower left", framealpha=0.95, fontsize=8.5)

    for i, (v1, v2) in enumerate(zip(init_success, replan_success)):
        ax3.annotate(f"{v1:.0f}%", (x[i], v1), xytext=(0, 6), textcoords="offset points", ha="center", fontsize=8, color="#1f77b4", fontweight="bold")
        ax3.annotate(f"{v2:.0f}%", (x[i], v2), xytext=(0, -13), textcoords="offset points", ha="center", fontsize=8, color="#d95f02", fontweight="bold")

    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.close(fig)
    print(f"📈 Saved 3-panel scalability benchmark chart to {filename}")
