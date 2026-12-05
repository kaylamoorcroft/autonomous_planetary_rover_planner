% time and horizon setup
#const horizon = 30.
#const recharge_gain = 5.
time(0..horizon).

% initial state (T = 0)
%rover_at(X, Y, 0) :- init_at(X, Y).
%sample_at(Sample, X, Y, 0) :- sample_init(Sample, X, Y).
%battery(Percent, 0) :- init_battery(Percent).
%max_battery(Percent):- init_battery(Percent).
%storage(Capacity, 0) :- init_storage(Capacity).

% helpers
% if T is <> comm times
in_comm_window(T) :- comm_window(Start, End), time(T), T >= Start, T <= End.

% actions & choice rule
direction(north; south; east; west).
offset(north, 0, 1; south, 0, -1; east, 1, 0; west, -1, 0).
sample(S) :- sample_at(S, _, _, _).

action(move).
action(transmit_data).
action(wait).
action(collect_sample).
action(analyze_sample).
action(recharge).

1 {
    do(move(Dir), T) : direction(Dir);
    do(collect_sample(S), T) : sample(S);
    do(analyze_sample(S), T) : sample(S);
    do(transmit_data(S), T) : sample(S);
    do(wait, T);
    do(recharge, T)
} 1 :- time(T), T < horizon.


% preconditions
% cannot collect sample if rover not in same column (x) and row(Y) as sample
:- do(collect_sample(S), T), sample_at(S, X1, Y1, T), rover_at(X2, Y2, T), X1 != X2.
:- do(collect_sample(S), T), sample_at(S, X1, Y1, T), rover_at(X2, Y2, T), Y1 != Y2.
% cannot collect sample if have no capacity
:- do(collect_sample(S), T), storage(C, T), C < 1.
% cannot collect sample if already collected
:- do(collect_sample(S), T), collected(S, T).
% cannot move in a direction if the tile is impassable
:- do(move(Dir), T), offset(Dir, DX, DY), rover_at(X, Y, T), terrain(X + DX, Y + DY, impassable).
% cannot move in a direction if the tile is out of bounds for X or Y
:- do(move(Dir), T), offset(Dir, DX, DY), rover_at(X, Y, T), not dim_x(X + DX).
:- do(move(Dir), T), offset(Dir, DX, DY), rover_at(X, Y, T), not dim_y(Y + DY).
% cannot analyze a sample if it isn't collected first
:- do(analyze_sample(S), T), not collected(S, T).
% cannot transmit a sample if it isn't analyzed first
:- do(transmit_data(S), T), not analyzed(S, T).
% cannot move or transmit data if have no communication
:- do(transmit_data(S), T), not in_comm_window(T).
:- do(move(Dir), T), not in_comm_window(T).

% effects
rover_at(X + DX, Y + DY, T+1) :- do(move(Dir), T), offset(Dir, DX, DY), rover_at(X, Y, T).
storage(C-1, T+1) :- do(collect_sample(S), T), storage(C, T).
collected(S, T+1) :- do(collect_sample(S), T).
analyzed(S, T+1) :- do(analyze_sample(S), T).
transmitted(S, T+1) :- do(transmit_data(S), T).
battery(B + recharge_gain, T+1) :- do(recharge, T), battery(B, T), max_battery(Max), B + recharge_gain <= Max.
battery(Max, T+1) :- do(recharge, T), battery(B, T), max_battery(Max), B + recharge_gain > Max.

% battery cost for actions
target_terrain(Terrain, T) :- do(move(Dir), T), offset(Dir, DX, DY), rover_at(X, Y, T), terrain(X + DX, Y + DY, Terrain).
cost(5, T) :- target_terrain(smooth, T).
cost(10, T) :- target_terrain(rough, T).
cost(5, T) :- do(collect_sample(S), T).
cost(5, T) :- do(analyze_sample(S), T).
cost(10, T) :- do(transmit_data(S), T).
cost(1, T) :- do(wait, T).

battery(B - C, T+1) :- battery(B, T), cost(C, T).

% law of inertia
position_changed(T) :- do(move(Dir), T).
capacity_changed(T) :- do(collect_sample(S), T).

rover_at(X, Y, T+1) :- rover_at(X, Y, T), not position_changed(T), time(T), T < horizon.
storage(C, T+1) :- storage(C, T), not capacity_changed(T), time(T), T < horizon.
collected(S, T+1) :- collected(S, T), time(T), T < horizon.
analyzed(S, T+1) :- analyzed(S, T), time(T), T < horizon.
transmitted(S, T+1) :- transmitted(S, T), time(T), T < horizon.
sample_at(S, X, Y, T+1) :- sample_at(S, X, Y, T), not do(collect_sample(S), T), time(T), T < horizon.


% goal check - all samples must be collected, battery cannot die
:- sample(S), not transmitted(S, horizon).
:- battery(B, T), cost(C, T), B < C.

% output formatting 

#show do/2.
#show rover_at/3.
#show storage/2.
#show battery/2.
%#show target_terrain/2.
#show in_comm_window/1.
#show collected/2.
#show analyzed/2.
#show transmitted/2.
#show sample_at/4.

%#show rover_at/3.
%#show battery/1.
%#show storage/1.

