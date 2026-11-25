% 1. TIME & HORIZON SETUP
%#const horizon = 2.
time(0..horizon).

% 2. INITIAL STATE (T = 0)
light_status(off, 0).

% 3. ACTIONS & CHOICE RULE
action(flip_on).
action(flip_off).
action(wait). % Added a second action so you can watch inertia work!

1 { do(A, T) : action(A) } 1 :- time(T), T < horizon.

% 4. PRECONDITIONS (Integrity constraints that reject invalid actions)
% Cannot flip_on if the light is already on
:- do(flip_on, T), light_status(on, T).
% Cannot flip_off if the light is already off
:- do(flip_off, T), light_status(off, T).

% 5. DIRECT EFFECTS
light_status(on, T+1)  :- do(flip_on, T), time(T).
light_status(off, T+1) :- do(flip_off, T), time(T).

% 6. LAW OF INERTIA
status_changed(T) :- do(flip_on, T).
status_changed(T) :- do(flip_off, T).

light_status(S, T+1) :- light_status(S, T), not status_changed(T), time(T), T < horizon.

% 7. GOAL CHECK (At the end of the horizon, the light must be on)
goal_reached :- light_status(on, horizon).
:- not goal_reached.

% 8. OUTPUT FORMATTING
#show do/2.
#show light_status/2.
