% Datalog facts from CSV data files
:- use_module(library(lists)).  % max_list/2, min_list/2
:- dynamic holds/4.

holds(g1, [139.0, 30.0], 2.1409658539E10, 2.1409658637E10).
holds(g1, [835.0, 897.0], 11.0, 107.0).
holds(g1, [666.0, 415.0], 6.177901256E9, 6.177901329E9).
holds(g1, [935.0, 251.0], 4.2694563755E10, 4.2694563831E10).
holds(g1, [695.0, 180.0], 4.5879861635E10, 4.5879861715E10).
holds(g1, [700.0, 345.0], 4.5633081776E10, 4.563308186E10).
holds(g2, [270.0, 86.0], 3.5343654122E10, 3.5343654209E10).
holds(g2, [682.0, 613.0], 5.0354068468E10, 5.0354068536E10).
holds(g2, [30.0, 139.0], 2.1409658544E10, 2.1409658632E10).
holds(g2, [92.0, 996.0], 4.8865700915E10, 4.8865701E10).
holds(g2, [862.0, 649.0], 4.9372091287E10, 4.9372091357E10).
holds(g2, [814.0, 803.0], 2.6714884069E10, 2.6714884153E10).
holds(g2, [251.0, 935.0], 4.2694563739E10, 4.2694563824E10).
holds(g2, [897.0, 835.0], 0.0, 95.0).
holds(g2, [781.0, 323.0], 4.2736817557E10, 4.273681764E10).
holds(g2, [970.0, 255.0], 3.5387858118E10, 3.5387858198E10).
holds(g2, [122.0, 573.0], 6.886818527E9, 6.886818617E9).
holds(g2, [345.0, 700.0], 4.5633081773E10, 4.5633081866E10).
holds(g2, [559.0, 814.0], 3.2644207079E10, 3.2644207187E10).
holds(g2, [647.0, 151.0], 2.665927171E10, 2.6659271775E10).
holds(g2, [415.0, 666.0], 6.177901256E9, 6.177901325E9).
holds(g3, [613.0, 682.0], 5.0354068449E10, 5.0354068555E10).
holds(g3, [151.0, 647.0], 2.6659271707E10, 2.6659271782E10).
holds(g3, [139.0, 30.0], 2.140965855E10, 2.1409658648E10).
holds(g3, [352.0, 226.0], 9.52869352E9, 9.528693623E9).
holds(g3, [935.0, 251.0], 4.2694563748E10, 4.2694563846E10).
holds(g3, [700.0, 345.0], 4.5633081781E10, 4.5633081874E10).
holds(g3, [164.0, 810.0], 2.7089919368E10, 2.7089919449E10).
holds(g3, [996.0, 92.0], 4.8865700892E10, 4.8865701001E10).
holds(g4, [935.0, 251.0], 4.2694563738E10, 4.2694563842E10).
holds(g4, [996.0, 92.0], 4.8865700883E10, 4.8865701013E10).
holds(g4, [139.0, 30.0], 2.1409658545E10, 2.1409658645E10).
holds(g4, [164.0, 810.0], 2.7089919379E10, 2.7089919446E10).
holds(g4, [700.0, 345.0], 4.5633081783E10, 4.5633081878E10).
holds(g4, [613.0, 682.0], 5.0354068453E10, 5.0354068557E10).
holds(g4, [352.0, 226.0], 9.528693517E9, 9.52869362E9).
holds(g4, [151.0, 647.0], 2.6659271711E10, 2.6659271783E10).

% Prolog rules from DatalogMTL program file
non_empty_interval(Start, End) :-
    End - Start >= 0.

intersection_of_intervals(Starts, Ends, Start, End) :-
    max_list(Starts, Start),
    min_list(Ends,   End),
    non_empty_interval(Start, End).

select_one_shifted_bound(lit(P, Args, DS, DE), SShift, EShift) :-
    holds(P, Args, S, E),
    SShift is S - DS,
    EShift is E - DE.

body_intersection_per_tuple(Lits, Start, End) :-
    maplist(select_one_shifted_bound, Lits, StartsSel, EndsSel),
    intersection_of_intervals(StartsSel, EndsSel, Start, End).

% Coalesce two strictly overlapping intervals of the SAME predicate and args
% into a single larger interval that covers their union.
holds(P, Args, Start, End) :+
    holds(P, Args, S1, E1),
    holds(P, Args, S2, E2),
    S1 =< S2,                                
    OverlapStart is max(S1, S2),
    OverlapEnd   is min(E1, E2),
    OverlapEnd - OverlapStart > 0,
    Start is min(S1, S2),
    End   is max(E1, E2).

% Rule 1: g5(N0,N1) :- Diamondplus[0,3] g9(N0,N1).
holds(g5, [N0, N1], Start, End) :+
    Lits = [lit(g9, [N0, N1], 3, 0)],
    body_intersection_per_tuple(Lits, Start, End).

% Rule 2: g6(N0,N1) :- g9(N0,N1).
holds(g6, [N0, N1], Start, End) :+
    Lits = [lit(g9, [N0, N1], 0, 0)],
    body_intersection_per_tuple(Lits, Start, End).

% Rule 3: g7(N0,N1) :- g3(N0,N1), g4(N0,N1).
holds(g7, [N0, N1], Start, End) :+
    Lits = [lit(g3, [N0, N1], 0, 0), lit(g4, [N0, N1], 0, 0)],
    body_intersection_per_tuple(Lits, Start, End).

% Rule 4: g8(N0,N1) :- g1(N0,N1).
holds(g8, [N0, N1], Start, End) :+
    Lits = [lit(g1, [N0, N1], 0, 0)],
    body_intersection_per_tuple(Lits, Start, End).

% Rule 5: g8(N0,N1) :- g7(N0,N1).
holds(g8, [N0, N1], Start, End) :+
    Lits = [lit(g7, [N0, N1], 0, 0)],
    body_intersection_per_tuple(Lits, Start, End).

% Rule 6: g9(N0,N1) :- g11(N1,N0).
holds(g9, [N0, N1], Start, End) :+
    Lits = [lit(g11, [N1, N0], 0, 0)],
    body_intersection_per_tuple(Lits, Start, End).

% Rule 7: g9(N0,N1) :- g8(N1,N0).
holds(g9, [N0, N1], Start, End) :+
    Lits = [lit(g8, [N1, N0], 0, 0)],
    body_intersection_per_tuple(Lits, Start, End).

% Rule 8: g11(N0,N1) :- Boxminus[1,3] g2(N1,N0).
holds(g11, [N0, N1], Start, End) :+
    Lits = [lit(g2, [N1, N0], -3, -1)],
    body_intersection_per_tuple(Lits, Start, End).

% Sample query to retrieve all holds facts
true :+ holds(_, _, _, _).
