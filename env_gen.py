import json
import random

class RoverEnvironment:
    def __init__(self, spec_source):
        # Accept either a pre-built dictionary OR a JSON file path string
        if isinstance(spec_source, dict):
            self.spec = spec_source
        else:
            with open(spec_source, 'r') as f:
                self.spec = json.load(f)
            
        self.width = self.spec["map"]["width"]
        self.height = self.spec["map"]["height"]

    @classmethod
    def from_random(cls, width, height, num_samples, obstacle_ratio, default_terrain="smooth", max_battery=100, max_storage=3, seed=None):
        random.seed(seed)

        rover_start = (0,0)
        rough_terrain_cells = []
        impassable_cells = []
        samples = []

        occupied = {rover_start}

        # populate samples
        for i in range(num_samples):
            while True:
                x = random.randint(0, width - 1)
                y = random.randint(0, height - 1)
                if (x, y) not in occupied:
                    occupied.add((x, y))
                    samples.append({
                        "id": f"sample{i}",
                        "x": x,
                        "y": y
                    })
                    break

        # generate obstacles
        for x in range(width):
            for y in range(height):
                prob = random.random()
                if (x,y) not in occupied and prob < obstacle_ratio:
                    # if there is an obstacle, 60% chance it is rough terrain
                    if prob < 0.6 * obstacle_ratio:
                        rough_terrain_cells.append([x,y])
                    else:
                        impassable_cells.append([x,y])

        # assemble and return dict
        mission_spec = {
            "mission_id": "random_mission",
            "map": {
                "width": width,
                "height": height,
                "default_terrain": default_terrain,
                "rough_terrain_cells": rough_terrain_cells,
                "impassable_cells": impassable_cells
            },
            "objects": {
                "samples": samples,
                "comm_windows": []
            },
            "rover_initial_state": {
                "start_x": 0,
                "start_y": 0,
                "max_battery": max_battery,
                "max_storage": max_storage
            }
        }

        return cls(mission_spec)

    def to_asp_facts(self) -> str:
        """
        Converts the Python map representation into concrete Answer Set Programming facts.
        This string will be passed directly into Clingo.
        """
        facts = []
        facts.append(f"% --- Generated Map Dimensions ({self.width}x{self.height}) ---")
        facts.append(f"dim_x(0..{self.width - 1}).")
        facts.append(f"dim_y(0..{self.height - 1}).")
        
        # Pull sets for rapid lookup
        rough_cells = set(tuple(c) for c in self.spec["map"]["rough_terrain_cells"])
        impassable_cells = set(tuple(c) for c in self.spec["map"]["impassable_cells"])
        
        facts.append("\n% --- Terrain Layout ---")
        for x in range(self.width):
            for y in range(self.height):
                if (x, y) in impassable_cells:
                    facts.append(f"terrain({x},{y}, impassable).")
                elif (x, y) in rough_cells:
                    facts.append(f"terrain({x},{y}, rough).")
                else:
                    facts.append(f"terrain({x},{y}, smooth).")
                    
        facts.append("\n% --- Scientific Objectives & Features ---")
        for s in self.spec["objects"]["samples"]:
            facts.append(f"sample_init({s['id']}, {s['x']}, {s['y']}).")
            
        facts.append("\n% --- Communication Schedule ---")
        for window in self.spec["objects"]["comm_windows"]:
            # e.g., comm_window(2, 6).
            facts.append(f"comm_window({window['start_time']}, {window['end_time']}).")
            
        facts.append("\n% --- Initial Rover Assets ---")
        init = self.spec["rover_initial_state"]
        facts.append(f"init_at({init['start_x']}, {init['start_y']}).")
        facts.append(f"init_battery({init['max_battery']}).")
        facts.append(f"init_storage({init['max_storage']}).")
        
        return "\n".join(facts)

if __name__ == "__main__":
    # Call your new factory method instead of loading mission.json
    # env = RoverEnvironment.from_random(
    #     width=5, 
    #     height=5, 
    #     num_samples=2, 
    #     obstacle_ratio=0.2, 
    #     seed=42
    # )
    env = RoverEnvironment('mission.json')
    asp_facts_string = env.to_asp_facts()
    filename = "facts.lp"
    with open(filename, "w", encoding="utf-8") as file:
        file.write(asp_facts_string)

    print(f"Facts written to {filename}")
