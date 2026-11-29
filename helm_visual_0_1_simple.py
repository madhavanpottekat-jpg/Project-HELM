import matplotlib.pyplot as plt
import numpy as np
from matplotlib.widgets import Button
from HELM_0_1_simple import World
# Create world
world = World()
# Simulation settings
current_interval = 200
paused = False
# Create figure
fig, axes = plt.subplots(1, 2, figsize=(12, 6))
fig.suptitle("PROJECT HELM — Live Environment", fontsize=16)
water_map = axes[0].imshow(
    np.zeros((world.height, world.width)),
    cmap="Blues",
    vmin=0,
    vmax=100,
    interpolation="nearest"
)
nutrient_map = axes[1].imshow(
    np.zeros((world.height, world.width)),
    cmap="Greens",
    vmin=0,
    vmax=100,
    interpolation="nearest"
)
axes[0].set_title("Water levels")
axes[1].set_title("Nutrient levels")
for ax in axes:
    ax.set_xticks(range(world.width))
    ax.set_yticks(range(world.height))
    ax.set_xlabel("X coordinate")
    ax.set_ylabel("Y coordinate")
fig.colorbar(water_map, ax=axes[0], label="Water")
fig.colorbar(nutrient_map, ax=axes[1], label="Nutrients")
stats = fig.text(0.5, 0.02, "", ha="center")
# Update simulation and visuals
def update():
    world.tick()
    water = np.array([
        [cell["water"] for cell in row]
        for row in world.grid
    ])
    nutrients = np.array([
        [cell["nutrients"] for cell in row]
        for row in world.grid
    ])
    temp = np.array([
        [cell["temperature"] for cell in row]
        for row in world.grid
    ])
    water_map.set_data(water)
    nutrient_map.set_data(nutrients)
    stats.set_text(
        f"Day {world.day} | Hour {world.hour:02d}:00"
        f" | Water: {water.mean():.2f}"
        f" | Nutrients: {nutrients.mean():.2f}"
        f" | Water min: {water.min():.2f}"
        f" | Water max: {water.max():.2f}"
        f" | Temp avg: {temp.mean():.2f}°C"
    )
    fig.canvas.draw_idle()
# Button layout
plt.subplots_adjust(bottom=0.22)
pause_ax = fig.add_axes([0.35, 0.06, 0.15, 0.07])
slower_ax = fig.add_axes([0.52, 0.06, 0.15, 0.07])
faster_ax = fig.add_axes([0.69, 0.06, 0.15, 0.07])
pause_button = Button(pause_ax, "Pause")
slower_button = Button(slower_ax, "Slower")
faster_button = Button(faster_ax, "Faster")
# GUI timer
timer = fig.canvas.new_timer(interval=current_interval)
timer.add_callback(update)
def toggle_pause(event):
    global paused
    if paused:
        timer.start()
        pause_button.label.set_text("Pause")
        paused = False
    else:
        timer.stop()
        pause_button.label.set_text("Resume")
        paused = True
def change_speed(amount):
    global current_interval
    current_interval = max(
        20,
        min(2000, current_interval + amount)
    )
    timer.stop()
    timer.interval = current_interval
    if not paused:
        timer.start()
def slower(event):
    change_speed(200)
def faster(event):
    change_speed(-50)
pause_button.on_clicked(toggle_pause)
slower_button.on_clicked(slower)
faster_button.on_clicked(faster)
# Start timer only after everything is ready
timer.start()
plt.tight_layout(rect=[0, 0.15, 1, 0.95])
plt.show()