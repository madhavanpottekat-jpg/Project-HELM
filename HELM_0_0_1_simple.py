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
    # Calculate sunlight based on the time of day
    def sunlight(self):
        angle = (self.hour - 6) / 12 * math.pi
        return max(0, math.sin(angle))
    # Advance the simulation by one hour
    def tick(self):
        self.hour += 1
        if self.hour >= 24:
            self.hour = 0
            self.day += 1
        sun = self.sunlight()
        self.update_nutrients()
        # Determine whether it rains
        raining = self.rng.random() < 0.0297
        for row in self.grid:
            for cell in row:
                # Temperature gradually approaches the
                # temperature expected from sunlight
                target_temp = 12 + (16 * sun)
                cell["temperature"] += (
                    target_temp - cell["temperature"]
                ) * 0.15
                # Water evaporates
                evaporation = (
                    sun * 0.35
                    + max(0, cell["temperature"] - 20) * 0.02
                )
                cell["water"] -= evaporation
                # Rain replenishes water
                if raining:
                    cell["water"] += self.rng.randint(2, 6)
                # Keep water within realistic model limits
                cell["water"] = max(
                    0, min(100, cell["water"])
                )
    # Display the environment
    def show(self):
        print("\n========== PROJECT HELM ==========")
        print(f"Day: {self.day} | Hour: {self.hour:02d}:00")
        print("\nEnvironmental map:")
        for row in self.grid:
            line = ""
            for cell in row:
                water = cell["water"]
                if water < 20:
                    line += ". "
                elif water < 45:
                    line += ": "
                elif water < 70:
                    line += "+ "
                else:
                    line += "~ "
            print(line)
        # Calculate average environmental conditions
        cells = [
            cell
            for row in self.grid
            for cell in row
        ]
        avg_temp = sum(
            cell["temperature"] for cell in cells
        ) / len(cells)
        avg_water = sum(
            cell["water"] for cell in cells
        ) / len(cells)
        avg_nutrients = sum(
            cell["nutrients"] for cell in cells
        ) / len(cells)
        print("\nEnvironmental statistics:")
        print(f"Average temperature: {avg_temp:.2f} C")
        print(f"Average water: {avg_water:.2f}")
        print(f"Average nutrients: {avg_nutrients:.2f}")
        print("\nMap legend:")
        print(". = Dry")
        print(": = Damp")
        print("+ = Moist")
        print("~ = Wet")
    def update_nutrients(self):
        changes = [
            [0.0 for x in range(self.width)]
            for y in range(self.height)
        ]
        # Nutrient diffusion between neighbouring cells
        for y in range(self.height):
            for x in range(self.width):
                cell = self.grid[y][x]
                # Check the cell to the right
                if x < self.width - 1:
                    neighbour = self.grid[y][x + 1]
                    difference = (
                        cell["nutrients"] - neighbour["nutrients"]
                    )
                    transfer = difference * 0.001
                    changes[y][x] -= transfer
                    changes[y][x + 1] += transfer
                # Check the cell below
                if y < self.height - 1:
                    neighbour = self.grid[y + 1][x]
                    difference = (
                        cell["nutrients"] - neighbour["nutrients"]
                    )
                    transfer = difference * 0.001
                    changes[y][x] -= transfer
                    changes[y + 1][x] += transfer
        # Apply changes and slow mineral replenishment
        for y in range(self.height):
            for x in range(self.width):
                cell = self.grid[y][x]
                cell["nutrients"] += changes[y][x]
                cell["nutrients"] += 0.0001
                cell["nutrients"] = max(
                    0, min(100, cell["nutrients"])
                )
# Create the world
world = World()
# Display its initial state
world.show()
# Simulate 24 hours
for _ in range(17520):
    world.tick()
# Display the updated world
world.show()