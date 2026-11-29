import matplotlib.pyplot as plt
import numpy as np
from matplotlib.widgets import Button
from HELM_0_3_simple import World
# CREATE WORLD
world = World()
# VIEWPORT SETTINGS
VIEW_WIDTH = 320
VIEW_HEIGHT = 180
zoom_level = 1.0
camera_x = 0
camera_y = 0
# SIMULATION SETTINGS
current_interval = 200
paused = False
ticks = 0
# MOUSE DRAGGING
dragging = False
drag_start = None
camera_start = None
drag_axes = None
# CREATE FIGURE
fig, axes = plt.subplots(1, 3, figsize=(19, 9))
fig.suptitle(
    "PROJECT HELM — World Explorer",
    fontsize=16
)
# INITIAL VIEWPORT
viewport = world.get_viewport(
    camera_x,
    camera_y,
    VIEW_WIDTH,
    VIEW_HEIGHT
)
water = np.array([
    [cell["water"] for cell in row]
    for row in viewport
])
nutrients = np.array([
    [cell["nutrients"] for cell in row]
    for row in viewport
])
elevation = np.array([
    [cell["elevation"] for cell in row]
    for row in viewport
])
# MAP GENERATION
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
elevation_map = axes[2].imshow(
    elevation,
    cmap="terrain",
    vmin=0,
    vmax=100,
    interpolation="nearest"
)
# AXIS CONFIGURATION
axes[0].set_title("Water levels")
axes[1].set_title("Nutrient levels")
axes[2].set_title("Elevation")
for ax in axes:
    ax.set_xlim(-0.5, VIEW_WIDTH - 0.5)
    ax.set_ylim(VIEW_HEIGHT - 0.5, -0.5)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("World X coordinate")
    ax.set_ylabel("World Y coordinate")
# Colour bars
fig.colorbar(
    water_map,
    ax=axes[0],
    label="Water"
)
fig.colorbar(
    nutrient_map,
    ax=axes[1],
    label="Nutrients"
)
fig.colorbar(
    elevation_map,
    ax=axes[2],
    label="Elevation"
)
# STATISTICS
stats = fig.text(
    0.5,
    0.02,
    "",
    ha="center"
)
# UPDATE VIEWPORT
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
    elevation = np.array([
        [cell["elevation"] for cell in row]
        for row in viewport
    ])
    # Update maps
    water_map.set_data(water)
    nutrient_map.set_data(nutrients)
    elevation_map.set_data(elevation)
    # Resize image boundaries
    for image in [
        water_map,
        nutrient_map,
        elevation_map
    ]:
        image.set_extent((
            -0.5,
            view_width - 0.5,
            view_height - 0.5,
            -0.5
        ))
    # Update axes
    for ax in axes:
        ax.set_xlim(-0.5, view_width - 0.5)
        ax.set_ylim(view_height - 0.5, -0.5)
        tick_spacing = max(
            32,
            round(32 / zoom_level / 32) * 32
        )
        ax.set_xticks(
            range(0, view_width, tick_spacing)
        )
        ax.set_yticks(
            range(0, view_height, tick_spacing)
        )
    # Update statistics
    tick_rate = 1000 / current_interval
    stats.set_text(
        f"Camera: ({camera_x}, {camera_y})"
        f" | Zoom: {zoom_level:.2f}x"
        f" | Water: {water.mean():.2f}"
        f" | Nutrients: {nutrients.mean():.2f}"
        f" | Elevation: {elevation.mean():.2f}"
        f" | Loaded chunks: {len(world.chunks)}"
        f" | Ticks: {ticks}"
        f" | Rate: {tick_rate:.2f} ticks/s"
    )
    fig.canvas.draw_idle()
# MOUSE PRESS
def on_press(event):
    global dragging, drag_start
    global camera_start, drag_axes
    if event.inaxes not in axes:
        return
    if event.button != 1:
        return
    dragging = True
    drag_start = (event.x, event.y)
    camera_start = (camera_x, camera_y)
    drag_axes = event.inaxes
# MOUSE MOVEMENT
def on_motion(event):
    global camera_x, camera_y
    if not dragging:
        return
    if event.x is None or event.y is None:
        return
    dx = event.x - drag_start[0]
    dy = event.y - drag_start[1]
    bbox = drag_axes.get_window_extent()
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
    update()
# MOUSE RELEASE
def on_release(event):
    global dragging, drag_axes
    dragging = False
    drag_axes = None
# ZOOM
def on_scroll(event):
    global zoom_level, camera_x, camera_y
    if event.inaxes not in axes:
        return
    old_width = round(VIEW_WIDTH / zoom_level)
    old_height = round(VIEW_HEIGHT / zoom_level)
    # Preserve viewport centre
    centre_x = camera_x + old_width / 2
    centre_y = camera_y + old_height / 2
    if event.button == "up":
        zoom_level = min(
            4.0,
            zoom_level * 1.25
        )
    elif event.button == "down":
        zoom_level = max(
            0.25,
            zoom_level / 1.25
        )
    new_width = round(VIEW_WIDTH / zoom_level)
    new_height = round(VIEW_HEIGHT / zoom_level)
    camera_x = round(centre_x - new_width / 2)
    camera_y = round(centre_y - new_height / 2)
    update()
# CONNECT MOUSE EVENTS
fig.canvas.mpl_connect(
    "button_press_event",
    on_press
)
fig.canvas.mpl_connect(
    "motion_notify_event",
    on_motion
)
fig.canvas.mpl_connect(
    "button_release_event",
    on_release
)
fig.canvas.mpl_connect(
    "scroll_event",
    on_scroll
)
# BUTTON LAYOUT
plt.subplots_adjust(bottom=0.22)
pause_ax = fig.add_axes([0.35, 0.06, 0.15, 0.07])
slower_ax = fig.add_axes([0.52, 0.06, 0.15, 0.07])
faster_ax = fig.add_axes([0.69, 0.06, 0.15, 0.07])
pause_button = Button(pause_ax, "Pause")
slower_button = Button(slower_ax, "Slower")
faster_button = Button(faster_ax, "Faster")
# GUI TIMER
timer = fig.canvas.new_timer(
    interval=current_interval
)
def timer_update():
    global ticks
    # Advances the original HELM 0.1 simulation.
    # Chunk-world environmental updates are not connected yet.
    world.tick()
    ticks += 1
    update()
timer.add_callback(timer_update)
# PAUSE CONTROL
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
# SPEED CONTROLS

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
# INITIAL DISPLAY
update()
timer.start()
plt.show()