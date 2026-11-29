import random
import math
class World:
    def __init__(self, width=12, height=8, seed=42):
        self.width = width
        self.height = height
        self.day = 1
        self.hour = 0
        self.rng = random.Random(seed)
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
if __name__ == "__main__":
    world = World()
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

