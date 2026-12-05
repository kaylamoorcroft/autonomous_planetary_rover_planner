% --- Generated Map Dimensions (8x8) ---
dim_x(0..7).
dim_y(0..7).

% --- Terrain Layout ---
terrain(0, 0, smooth).
terrain(0, 1, impassable).
terrain(0, 2, smooth).
terrain(0, 3, smooth).
terrain(0, 4, smooth).
terrain(0, 5, rough).
terrain(0, 6, smooth).
terrain(0, 7, smooth).
terrain(1, 0, rough).
terrain(1, 1, smooth).
terrain(1, 2, smooth).
terrain(1, 3, smooth).
terrain(1, 4, smooth).
terrain(1, 5, rough).
terrain(1, 6, impassable).
terrain(1, 7, smooth).
terrain(2, 0, smooth).
terrain(2, 1, smooth).
terrain(2, 2, smooth).
terrain(2, 3, rough).
terrain(2, 4, rough).
terrain(2, 5, smooth).
terrain(2, 6, impassable).
terrain(2, 7, smooth).
terrain(3, 0, smooth).
terrain(3, 1, smooth).
terrain(3, 2, rough).
terrain(3, 3, rough).
terrain(3, 4, smooth).
terrain(3, 5, smooth).
terrain(3, 6, smooth).
terrain(3, 7, smooth).
terrain(4, 0, smooth).
terrain(4, 1, smooth).
terrain(4, 2, impassable).
terrain(4, 3, smooth).
terrain(4, 4, impassable).
terrain(4, 5, smooth).
terrain(4, 6, smooth).
terrain(4, 7, smooth).
terrain(5, 0, impassable).
terrain(5, 1, smooth).
terrain(5, 2, smooth).
terrain(5, 3, smooth).
terrain(5, 4, smooth).
terrain(5, 5, smooth).
terrain(5, 6, smooth).
terrain(5, 7, smooth).
terrain(6, 0, smooth).
terrain(6, 1, impassable).
terrain(6, 2, rough).
terrain(6, 3, smooth).
terrain(6, 4, smooth).
terrain(6, 5, smooth).
terrain(6, 6, smooth).
terrain(6, 7, smooth).
terrain(7, 0, smooth).
terrain(7, 1, smooth).
terrain(7, 2, smooth).
terrain(7, 3, impassable).
terrain(7, 4, smooth).
terrain(7, 5, smooth).
terrain(7, 6, smooth).
terrain(7, 7, smooth).

% --- Scientific Objectives & Features ---
sample_init(sample0, 4, 7).
sample_init(sample1, 2, 1).

% --- Communication Schedule ---
comm_window(2, 9).
comm_window(13, 21).
comm_window(25, 31).
comm_window(34, 39).
comm_window(43, 47).
comm_window(51, 59).
comm_window(62, 68).
comm_window(71, 78).
comm_window(82, 87).
comm_window(91, 99).
comm_window(101, 108).
comm_window(111, 119).
comm_window(123, 128).

% --- Initial Rover Assets ---
max_battery(200).
max_storage(3).
battery(138, 0).
storage(2, 0).
rover_at(2, 5, 0).
comm_window(2, 10).
comm_window(14, 20).
comm_window(23, 28).
comm_window(32, 36).
comm_window(40, 48).
comm_window(51, 57).
comm_window(60, 67).
comm_window(71, 76).
comm_window(80, 88).
comm_window(90, 97).
comm_window(100, 108).
comm_window(112, 117).
sample(sample0).
sample_at(sample0, 4, 7, 0).
sample(sample1).
collected(sample1, 0).
analyzed(sample1, 0).