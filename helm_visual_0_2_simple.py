import matplotlib.pyplot as plt
import numpy as np
from matplotlib.widgets import Button
from HELM_0_2_simple import World
# Create world
world = World()
# Viewport dimensions
VIEW_WIDTH = 320
VIEW_HEIGHT = 180
zoom_level = 1.0
# Camera position
camera_x = 0
camera_y = 0
# Simulation settings
current_interval = 200
paused = False
# Mouse dragging
dragging = False
drag_start = None
camera_start = None
# Create figure
fig, axes = plt.subplots(1, 2, figsize=(16, 9))
fig.suptitle("PROJECT HELM — World Explorer", fontsize=16)
# Initial viewport
viewport = world.get_viewport(
    camera_x, camera_y,
    VIEW_WIDTH, VIEW_HEIGHT
)
water = np.array([
    [cell["water"] for cell in row]
    for row in viewport
])
nutrients = np.array([
    [cell["nutrients"] for cell in row]
    for row in viewport
])
water_map = axes[0].imshow(
    water,
    cmap="Blues",
    vmin=0,
    vmax=100,
    interpolation="nearest"
)
nutrient_map = axes[1].imshow(
    nutrients,
    cmap="Greens",
    vmin=0,
    vmax=100,
    interpolation="nearest"
)
for ax in axes:
    ax.set_xlim(-0.5, VIEW_WIDTH - 0.5)
    ax.set_ylim(VIEW_HEIGHT - 0.5, -0.5)
ax.set_aspect("equal", adjustable="box")
axes[0].set_title("Water levels")
axes[1].set_title("Nutrient levels")
for ax in axes:
    ax.set_xlabel("World X coordinate")
    ax.set_ylabel("World Y coordinate")
fig.colorbar(water_map, ax=axes[0], label="Water")
fig.colorbar(nutrient_map, ax=axes[1], label="Nutrients")
stats = fig.text(0.5, 0.02, "", ha="center")
# Update viewport
def update():
    global camera_x, camera_y
    view_width = round(VIEW_WIDTH / zoom_level)
    view_height = round(VIEW_HEIGHT / zoom_level)
    viewport = world.get_viewport(
        camera_x,
        camera_y,
        view_width,
        view_height
    )
    water = np.array([
        [cell["water"] for cell in row]
        for row in viewport
    ])
    nutrients = np.array([
        [cell["nutrients"] for cell in row]
        for row in viewport
    ])
    water_map.set_data(water)
    nutrient_map.set_data(nutrients)
    # Resize the image boundaries to match the new viewport
    for image in [water_map, nutrient_map]:
        image.set_extent((
            -0.5,
            view_width - 0.5,
            view_height - 0.5,
            -0.5
        ))
    for ax in axes:
        ax.set_xlim(-0.5, view_width - 0.5)
        ax.set_ylim(view_height - 0.5, -0.5)
        tick_spacing = max(32, round(32 / zoom_level / 32) * 32)
        ax.set_xticks(range(0, view_width, tick_spacing))
        ax.set_yticks(range(0, view_height, tick_spacing))
    stats.set_text(
        f"Camera: ({camera_x}, {camera_y})"
        f" | Zoom: {zoom_level:.2f}x"
        f" | Water: {water.mean():.2f}"
        f" | Nutrients: {nutrients.mean():.2f}"
        f" | Loaded chunks: {len(world.chunks)}"
    )
    fig.canvas.draw_idle()
# Mouse press
def on_press(event):
    global dragging, drag_start, camera_start
    if event.inaxes not in axes:
        return
    if event.button != 1:
        return
    dragging = True
    drag_start = (event.x, event.y)
    camera_start = (camera_x, camera_y)
# Mouse movement
def on_motion(event):
    global camera_x, camera_y
    if not dragging:
        return
    if event.x is None or event.y is None:
        return
    dx = event.x - drag_start[0]
    dy = event.y - drag_start[1]
    bbox = axes[0].get_window_extent()
    if bbox.width == 0 or bbox.height == 0:
        return
    view_width = round(VIEW_WIDTH / zoom_level)
    view_height = round(VIEW_HEIGHT / zoom_level)
    camera_x = camera_start[0] - round(
        dx / bbox.width * view_width
    )
    camera_y = camera_start[1] + round(
        dy / bbox.height * view_height
)
    # Update both maps
    water = np.array([
        [cell["water"] for cell in row]
        for row in viewport
    ])
    nutrients = np.array([
        [cell["nutrients"] for cell in row]
        for row in viewport
    ])
    water_map.set_data(water)
    nutrient_map.set_data(nutrients)
    fig.canvas.draw_idle()
# Mouse release
def on_release(event):
    global dragging
    dragging = False
def on_scroll(event):
    global zoom_level, camera_x, camera_y
    if event.inaxes not in axes:
        return
    old_width = round(VIEW_WIDTH / zoom_level)
    old_height = round(VIEW_HEIGHT / zoom_level)
    # Find the centre of the current viewport
    centre_x = camera_x + old_width / 2
    centre_y = camera_y + old_height / 2
    if event.button == "up":
        zoom_level = min(4.0, zoom_level * 1.25)
    elif event.button == "down":
        zoom_level = max(0.25, zoom_level / 1.25)
    new_width = round(VIEW_WIDTH / zoom_level)
    new_height = round(VIEW_HEIGHT / zoom_level)
    # Preserve the centre while changing viewport size
    camera_x = round(centre_x - new_width / 2)
    camera_y = round(centre_y - new_height / 2)
    update()
# Connect mouse events
fig.canvas.mpl_connect(
    "button_press_event", on_press
)
fig.canvas.mpl_connect(
    "motion_notify_event", on_motion
)
fig.canvas.mpl_connect(
    "button_release_event", on_release
)
fig.canvas.mpl_connect(
    "scroll_event", on_scroll
)
# Button layout
plt.subplots_adjust(bottom=0.22)
pause_ax = fig.add_axes([0.35, 0.06, 0.15, 0.07])
slower_ax = fig.add_axes([0.52, 0.06, 0.15, 0.07])
faster_ax = fig.add_axes([0.69, 0.06, 0.15, 0.07])
pause_button = Button(pause_ax, "Pause")
slower_button = Button(slower_ax, "Slower")
faster_button = Button(faster_ax, "Faster")
# GUI timer
timer = fig.canvas.new_timer(
    interval=current_interval
)
def timer_update():
    # Advances the original HELM 1.1 simulation.
    # Chunk-world environmental updates are not connected yet.
    world.tick()
    update()
timer.add_callback(timer_update)
# Pause control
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
# Speed controls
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
# Initial display
update()
timer.start()
plt.show()