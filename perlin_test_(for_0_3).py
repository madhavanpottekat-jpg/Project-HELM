import matplotlib.pyplot as plt
import numpy as np

from HELM_0_3_simple import perlin_noise

WIDTH = 320
HEIGHT = 180
SCALE = 0.04

noise_map = np.zeros((HEIGHT, WIDTH))

for y in range(HEIGHT):
    for x in range(WIDTH):
        noise_map[y, x] = perlin_noise(
            x * SCALE,
            y * SCALE,
            seed=42
        )

plt.figure(figsize=(16, 9))

plt.imshow(
    noise_map,
    cmap="gray",
    interpolation="nearest"
)

plt.colorbar(label="Perlin noise value")
plt.title("HELM 0.3.1 — Perlin Noise Test")
plt.show()