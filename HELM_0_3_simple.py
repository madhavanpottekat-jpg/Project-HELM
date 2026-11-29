import random
import math
MASK = 0xFFFFFFFF
# PERLIN NOISE
GRADIENTS = (
    (1, 0), (-1, 0), (0, 1), (0, -1),
    (0.7071, 0.7071), (-0.7071, 0.7071),
    (0.7071, -0.7071), (-0.7071, -0.7071),
)
# 2D Perlin with unit gradients peaks at about +/- sqrt(2)/2
PERLIN_MAX = 0.7071
def fade(t):
    return 6 * t**5 - 15 * t**4 + 10 * t**3
def lerp(a, b, t):
    return a + (b - a) * t
def gradient(ix, iy, seed):
    # Masked to 32 bits at every step so the bits mix properly
    # and values never grow without bound.
    n = (ix * 374761393 + iy * 668265263 + seed * 1442695041) & MASK
    n = ((n ^ (n >> 13)) * 1274126177) & MASK
    n = n ^ (n >> 16)
    return GRADIENTS[n & 7]
def perlin_noise(x, y, seed=42):
    x0 = math.floor(x)
    y0 = math.floor(y)
    x1 = x0 + 1
    y1 = y0 + 1
    dx = x - x0
    dy = y - y0
    g00 = gradient(x0, y0, seed)
    g10 = gradient(x1, y0, seed)
    g01 = gradient(x0, y1, seed)
    g11 = gradient(x1, y1, seed)
    n00 = g00[0] * dx + g00[1] * dy
    n10 = g10[0] * (dx - 1) + g10[1] * dy
    n01 = g01[0] * dx + g01[1] * (dy - 1)
    n11 = g11[0] * (dx - 1) + g11[1] * (dy - 1)
    u = fade(dx)
    v = fade(dy)
    return lerp(lerp(n00, n10, u), lerp(n01, n11, u), v)
# WORLD CLASS
class World:
    CHUNK_SIZE = 32
    def __init__(self, width=12, height=8, seed=42):
        self.width = width
        self.height = height
        self.day = 1
        self.hour = 0
        self.seed = seed
        self.rng = random.Random(seed)
        # Original HELM 0.1 grid
        self.grid = []
        for y in range(height):
            row = []
            for x in range(width):
                row.append({
                    "water": self.rng.randint(20, 80),
                    "nutrients": self.rng.randint(30, 100),
                    "temperature": self.rng.uniform(15, 22),
                })
            self.grid.append(row)
        # HELM 0.2 chunk storage
        self.chunks = {}
    # ENVIRONMENT
    def sunlight(self):
        angle = (self.hour - 6) / 12 * math.pi
        return max(0, math.sin(angle))
    def update_nutrients(self, grid=None):
        """Diffuse nutrients across any 2D grid of cells.
        Defaults to the original grid. Chunks are diffused on their
        own, so nutrients do not yet flow across chunk borders.
        """
        if grid is None:
            grid = self.grid
        height = len(grid)
        width = len(grid[0])
        changes = [[0.0] * width for _ in range(height)]
        for y in range(height):
            for x in range(width):
                cell = grid[y][x]
                if x < width - 1:
                    neighbour = grid[y][x + 1]
                    transfer = (cell["nutrients"] - neighbour["nutrients"]) * 0.001
                    changes[y][x] -= transfer
                    changes[y][x + 1] += transfer
                if y < height - 1:
                    neighbour = grid[y + 1][x]
                    transfer = (cell["nutrients"] - neighbour["nutrients"]) * 0.001
                    changes[y][x] -= transfer
                    changes[y + 1][x] += transfer
        for y in range(height):
            for x in range(width):
                cell = grid[y][x]
                cell["nutrients"] += changes[y][x] + 0.0001
                cell["nutrients"] = max(0, min(100, cell["nutrients"]))
    def _step_environment(self, grid, sun, raining):
        target_temp = 12 + (16 * sun)
        for row in grid:
            for cell in row:
                cell["temperature"] += (target_temp - cell["temperature"]) * 0.15
                evaporation = sun * 0.35 + max(0, cell["temperature"] - 20) * 0.02
                cell["water"] -= evaporation
                if raining:
                    cell["water"] += self.rng.randint(2, 6)
                cell["water"] = max(0, min(100, cell["water"]))
        self.update_nutrients(grid)
    def tick(self, tick_chunks=True, chunk_keys=None):
        """Advance one hour.
        chunk_keys: optional iterable of (chunk_x, chunk_y) keys. When
        given, only those loaded chunks are simulated (e.g. the ones on
        screen); unloaded or unlisted chunks are skipped. None means all
        loaded chunks.
        """
        self.hour += 1
        if self.hour >= 24:
            self.hour = 0
            self.day += 1
        sun = self.sunlight()
        raining = self.rng.random() < 0.02972
        self._step_environment(self.grid, sun, raining)
        # Cost scales with the number of loaded chunks (1024 cells each).
        # Pass tick_chunks=False to simulate only the original grid.
        if tick_chunks:
            if chunk_keys is None:
                chunks = list(self.chunks.values())
            else:
                chunks = [self.chunks[k] for k in chunk_keys if k in self.chunks]
            for chunk in chunks:
                self._step_environment(chunk, sun, raining)
    # GEOGRAPHY
    def generate_elevation(self, world_x, world_y):
        scale = 0.04
        noise = perlin_noise(world_x * scale, world_y * scale, seed=self.seed)
        # Normalise to the real noise range so elevation spans 0-100
        elevation = (noise / PERLIN_MAX + 1) * 50
        return max(0.0, min(100.0, elevation))
        # CHUNK GENERATION
    def chunk_seed(self, chunk_x, chunk_y):
        # Masked to unsigned 32-bit. random.Random takes abs() of its
        # seed, so raw negative sums could mirror chunks (e.g. seed 0:
        # chunk (1,1) and (-1,-1) were identical).
        return (
            self.seed * 1442695041
            + chunk_x * 73856093
            + chunk_y * 19349663
        ) & MASK
    def generate_chunk(self, chunk_x, chunk_y):
        size = self.CHUNK_SIZE
        rng = random.Random(self.chunk_seed(chunk_x, chunk_y))
        chunk = []
        for y in range(size):
            row = []
            for x in range(size):
                world_x = chunk_x * size + x
                world_y = chunk_y * size + y
                row.append({
                    "water": rng.randint(20, 80),
                    "nutrients": rng.randint(30, 100),
                    "temperature": rng.uniform(15, 22),
                    "elevation": self.generate_elevation(world_x, world_y),
                })
            chunk.append(row)
        return chunk
    def get_chunk(self, chunk_x, chunk_y):
        key = (chunk_x, chunk_y)
        if key not in self.chunks:
            self.chunks[key] = self.generate_chunk(chunk_x, chunk_y)
        return self.chunks[key]
    # VIEWPORT
    def get_viewport(self, camera_x, camera_y, view_width=320, view_height=180):
        """Returns references to the live cell dicts, not copies."""
        size = self.CHUNK_SIZE
        viewport = []
        for screen_y in range(view_height):
            world_y = camera_y + screen_y
            chunk_y, local_y = divmod(world_y, size)
            row = []
            for screen_x in range(view_width):
                world_x = camera_x + screen_x
                chunk_x, local_x = divmod(world_x, size)
                chunk = self.get_chunk(chunk_x, chunk_y)
                row.append(chunk[local_y][local_x])
            viewport.append(row)
        return viewport
# TESTING
if __name__ == "__main__":
    world = World()
    print("PROJECT HELM — VERSION 0.3.2")
    print("============================")
    # Chunk persistence test
    chunk_a = world.get_chunk(0, 0)
    chunk_a[0][0]["water"] = 999
    chunk_b = world.get_chunk(0, 0)
    print("Same chunk object:", chunk_a is chunk_b)
    print("Changes preserved:", chunk_b[0][0]["water"] == 999)
    # Chunk determinism test
    chunk_a = world.generate_chunk(0, 0)
    chunk_b = world.generate_chunk(0, 0)
    print("Same chunk generated twice:", chunk_a == chunk_b)
    chunk_c = world.generate_chunk(1, 0)
    print("Different coordinates produce different chunks:", chunk_a != chunk_c)
    # Seed-0 mirror regression test
    w0 = World(seed=0)
    print(
        "Seed 0 mirrored chunks differ:",
        w0.generate_chunk(1, 1) != w0.generate_chunk(-1, -1),
    )
    # Viewport test
    viewport = world.get_viewport(0, 0)
    print("Viewport height:", len(viewport))
    print("Viewport width:", len(viewport[0]))
    print("Chunks loaded:", len(world.chunks))
    # Elevation test
    print("\nELEVATION TEST")
    ea = world.generate_elevation(31, 10)
    eb = world.generate_elevation(32, 10)
    ec = world.generate_elevation(31, 10)
    print("First elevation:", ea)
    print("Nearby elevation:", eb)
    print("Deterministic:", ea == ec)
    samples = [
        world.generate_elevation(x, y)
        for x in range(0, 400, 7)
        for y in range(0, 400, 7)
    ]
    print("Elevation range:", round(min(samples), 1), "to", round(max(samples), 1))
    # Perlin noise test
    print("\nPERLIN NOISE TEST")
    va = perlin_noise(12.5, 8.3)
    vb = perlin_noise(12.5, 8.3)
    vc = perlin_noise(12.6, 8.3)
    print("First value:", va)
    print("Repeated value:", vb)
    print("Nearby value:", vc)
    print("Deterministic:", va == vb)
    print("Nearby difference:", abs(va - vc))
    # Chunk simulation test (new in 0.3.2)
    print("\nCHUNK TICK TEST")
    chunk = world.get_chunk(2, 2)
    before = chunk[5][5]["temperature"]
    for _ in range(12):
        world.tick()
    print("Chunk cell temperature changed:", chunk[5][5]["temperature"] != before)
    # Original environmental simulation test, on a fresh world with
    # no chunks loaded so the two-year run stays fast
    print("\nENVIRONMENT TEST")
    env = World()
    for _ in range(17520):
        env.tick()
    cells = [cell for row in env.grid for cell in row]
    print("Day:", env.day)
    print("Hour:", env.hour)
    print("Average water:", round(sum(c["water"] for c in cells) / len(cells), 2))
    print("Average nutrients:", round(sum(c["nutrients"] for c in cells) / len(cells), 2))