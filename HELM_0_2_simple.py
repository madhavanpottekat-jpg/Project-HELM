import random
import math
class World:
    def __init__(self, width=12, height=8, seed=42):
        self.width = width
        self.height = height
        # World time
        self.day = 1
        self.hour = 0
        # Random seed and generator
        self.seed = seed
        self.rng = random.Random(seed)
        # Original HELM 0.1 grid
        self.grid = []
        for y in range(height):
            row = []
            for x in range(width):
                cell = {
                    "water": self.rng.randint(20, 80),
                    "nutrients": self.rng.randint(30, 100),
                    "temperature": self.rng.uniform(15, 22)
                }
                row.append(cell)
            self.grid.append(row)
        # Chunk storage for HELM 0.2
        self.chunks = {}
    def sunlight(self):
        angle = (self.hour - 6) / 12 * math.pi
        return max(0, math.sin(angle))
    def update_nutrients(self):
        changes = [
            [0.0 for x in range(self.width)]
            for y in range(self.height)
        ]
        for y in range(self.height):
            for x in range(self.width):
                cell = self.grid[y][x]
                if x < self.width - 1:
                    neighbour = self.grid[y][x + 1]
                    difference = (
                        cell["nutrients"]
                        - neighbour["nutrients"]
                    )
                    transfer = difference * 0.001
                    changes[y][x] -= transfer
                    changes[y][x + 1] += transfer
                if y < self.height - 1:
                    neighbour = self.grid[y + 1][x]
                    difference = (
                        cell["nutrients"]
                        - neighbour["nutrients"]
                    )
                    transfer = difference * 0.001
                    changes[y][x] -= transfer
                    changes[y + 1][x] += transfer
        for y in range(self.height):
            for x in range(self.width):
                cell = self.grid[y][x]
                cell["nutrients"] += changes[y][x]
                cell["nutrients"] += 0.0001
                cell["nutrients"] = max(
                    0, min(100, cell["nutrients"])
                )
    def tick(self):
        self.hour += 1
        if self.hour >= 24:
            self.hour = 0
            self.day += 1
        sun = self.sunlight()
        raining = self.rng.random() < 0.02972
        for row in self.grid:
            for cell in row:
                target_temp = 12 + (16 * sun)
                cell["temperature"] += (
                    target_temp - cell["temperature"]
                ) * 0.15
                evaporation = (
                    sun * 0.35
                    + max(0, cell["temperature"] - 20) * 0.02
                )
                cell["water"] -= evaporation
                if raining:
                    cell["water"] += self.rng.randint(2, 6)
                cell["water"] = max(
                    0, min(100, cell["water"])
                )
        self.update_nutrients()
    def generate_chunk(self, chunk_x, chunk_y):
        chunk_seed = (
            self.seed
            + chunk_x * 73856093
            + chunk_y * 19349663
        )
        rng = random.Random(chunk_seed)
        chunk = []
        for y in range(32):
            row = []
            for x in range(32):
                cell = {
                    "water": rng.randint(20, 80),
                    "nutrients": rng.randint(30, 100),
                    "temperature": rng.uniform(15, 22)
                }
                row.append(cell)
            chunk.append(row)
        return chunk
    def get_chunk(self, chunk_x, chunk_y):
        key = (chunk_x, chunk_y)
        if key not in self.chunks:
            self.chunks[key] = self.generate_chunk(
                chunk_x, chunk_y
            )
        return self.chunks[key]
    def get_viewport(
        self,
        camera_x,
        camera_y,
        view_width=320,
        view_height=180
    ):
        viewport = []
        loaded_chunks = {}
        for screen_y in range(view_height):
            world_y = camera_y + screen_y
            chunk_y = world_y // 32
            local_y = world_y % 32
            row = []
            for screen_x in range(view_width):
                world_x = camera_x + screen_x
                chunk_x = world_x // 32
                local_x = world_x % 32
                key = (chunk_x, chunk_y)
                if key not in loaded_chunks:
                    loaded_chunks[key] = self.get_chunk(
                        chunk_x, chunk_y
                    )
                chunk = loaded_chunks[key]
                cell = chunk[local_y][local_x]
                row.append(cell)
            viewport.append(row)
        return viewport
if __name__ == "__main__":
    world = World()
    chunk_a = world.get_chunk(0, 0)
    # Change one cell
    chunk_a[0][0]["water"] = 999
    # Retrieve the same chunk again
    chunk_b = world.get_chunk(0, 0)
    print("Same chunk object:", chunk_a is chunk_b)
    print("Changes preserved:", chunk_b[0][0]["water"] == 999)    
    chunk_a = world.generate_chunk(0, 0)
    chunk_b = world.generate_chunk(0, 0)
    print("Same chunk generated twice:", chunk_a == chunk_b)
    chunk_c = world.generate_chunk(1, 0)
    print("Different coordinates produce different chunks:", chunk_a != chunk_c)
    world.show = lambda: None  # No automatic text output during imports.
    for _ in range(17520):
        world.tick()
    cells = [
        cell
        for row in world.grid
        for cell in row
    ]
    print("PROJECT HELM")
    print(f"Day: {world.day} | Hour: {world.hour:02d}:00")
    print(f"Average water: {sum(c['water'] for c in cells) / len(cells):.2f}")
    print(f"Average nutrients: {sum(c['nutrients'] for c in cells) / len(cells):.2f}")