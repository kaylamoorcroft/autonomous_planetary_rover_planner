% --- Generated Map Dimensions (5x5) ---
dim_x(0..4).
dim_y(0..4).

% --- Terrain Layout ---
terrain(0,0, smooth).
terrain(0,1, smooth).
terrain(0,2, smooth).
terrain(0,3, rough).
terrain(0,4, smooth).
terrain(1,0, rough).
terrain(1,1, smooth).
terrain(1,2, smooth).
terrain(1,3, rough).
terrain(1,4, impassable).
terrain(2,0, smooth).
terrain(2,1, smooth).
terrain(2,2, smooth).
terrain(2,3, smooth).
terrain(2,4, smooth).
terrain(3,0, rough).
terrain(3,1, smooth).
terrain(3,2, smooth).
terrain(3,3, smooth).
terrain(3,4, impassable).
terrain(4,0, smooth).
terrain(4,1, smooth).
terrain(4,2, rough).
terrain(4,3, rough).
terrain(4,4, smooth).

% --- Scientific Objectives & Features ---
sample_init(sample0, 2, 1).
sample_init(sample1, 1, 1).

% --- Communication Schedule ---

% --- Initial Rover Assets ---
init_at(0, 0).
init_battery(100).
init_storage(3).