% --- Generated Map Dimensions (5x5) ---
dim_x(0..4).
dim_y(0..4).

% --- Terrain Layout ---
terrain(0, 0, smooth).
terrain(0, 1, smooth).
terrain(0, 2, rough).
terrain(0, 3, smooth).
terrain(0, 4, smooth).
terrain(1, 0, smooth).
terrain(1, 1, smooth).
terrain(1, 2, rough).
terrain(1, 3, smooth).
terrain(1, 4, smooth).
terrain(2, 0, smooth).
terrain(2, 1, impassable).
terrain(2, 2, rough).
terrain(2, 3, impassable).
terrain(2, 4, smooth).
terrain(3, 0, smooth).
terrain(3, 1, smooth).
terrain(3, 2, rough).
terrain(3, 3, smooth).
terrain(3, 4, smooth).
terrain(4, 0, smooth).
terrain(4, 1, smooth).
terrain(4, 2, smooth).
terrain(4, 3, smooth).
terrain(4, 4, smooth).

% --- Scientific Objectives & Features ---
sample_init(sample_alpha, 0, 4).
sample_init(sample_beta, 4, 0).

% --- Communication Schedule ---
comm_window(2, 8).
comm_window(10, 14).
comm_window(16, 20).
comm_window(24, 30).

% --- Initial Rover Assets ---
max_battery(100).
max_storage(3).
battery(100, 0).
storage(3, 0).
rover_at(0, 0, 0).
comm_window(2, 8).
comm_window(10, 14).
comm_window(16, 20).
comm_window(24, 30).
sample(sample_alpha).
sample_at(sample_alpha, 0, 4, 0).
sample(sample_beta).
sample_at(sample_beta, 4, 0, 0).