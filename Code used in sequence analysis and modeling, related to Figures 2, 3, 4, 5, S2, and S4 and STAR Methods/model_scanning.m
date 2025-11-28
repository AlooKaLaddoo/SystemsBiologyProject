(* Reference parameter values *)
params = {
   W -> 0,
   A -> 100,
   DD -> 10,
   kD -> 30,
   kc -> .1,
   kW0 -> .1,
   KW -> 10,
   kuc -> 500,
   kA0 -> 0,
   KA -> 1,
   alpha -> 2,
   nD -> 2,
   k -> .2,
   c0 -> .00002,
   \[Mu]0 -> .375,
   n -> 20,
   tmax -> 40
   };
params2 = DeleteCases[params, (A | W | DD) -> _];

(* General function definitions *)

(* P(x cut post division |y cut pre division)*)
P[x_, y_, n_] := N[Sum[PDF[BinomialDistribution[n, y/n], z]*PDF[HypergeometricDistribution[n, y + z, 2 n], x], {z, 0, n}]]; 

(* growth rate behavior *)
h1[x_, k0_, k_] := k0 + x/(k + x);
h2[x_, k0_, k_] := k0 + k/(k + x);
\[Mu][x_] := \[Mu]0*h1[Weff, kW0, 1]*h2[A/KA, kA0, kAeff] /. {Weff -> W/KW + kc*x, kAeff -> 1 + kuc (n - x)};

(* DAPG induction function *)
f[DD_] := (DD/kD)^nD/(1 + (DD/kD)^nD);



(* Simulation functions *)
parametricmodel[params_, param_] := Module[
   {\[Mu]vec, cvec, PP, S, M, eqns},
   \[Mu]vec = With[{n = (n /. params)}, Table[\[Mu][x], {x, 0, n}]];
   cvec = With[{n = (n /. params)}, Table[c[x][t], {x, 0, n}]];
   PP = With[{n = (n /. params)}, Table[P[x, y, n], {x, 0, n}, {y, 0, n}]];
   S = With[{n = (n /. params)}, Table[If[-1 <= y - x <= 0, Sign[2 (x - y) - 1] (n - y), 0], {x, 0, n}, {y, 0, n}]];
   M = DiagonalMatrix[\[Mu]vec];
   eqns = Thread[D[cvec, t] == (1 - 1/k Total[cvec]) (PP + alpha*f[DD] S) . M . cvec] /. params;
   Return[
      ParametricNDSolveValue[
         Join[eqns, {c[0][0] == c0 /. params}, Thread[(cvec[[2 ;;]] /. t -> 0) == 0]],
         cvec /. t -> (tmax /. params),
         {t, 0, 100}, 
         Join[{A, W, DD}, {param}]
      ]
   ];
];
RunParam[param_, paramval_, defaultparams_, AA_, WW_] := Module[
   {data, params},
   params = DeleteCases[defaultparams, Alternatives @@ Join[{A, W, DD}, {param}] -> _];
   data = Table[
             {AA, WW, 10^logD, paramval, Quiet[Total[#[AA, WW, 10^logD, paramval]]]},
             {logD, Join[{-\[Infinity]}, Range[-1, 3, .1]]}
          ]&@parametricmodel[If[param === n, Append[params, param -> paramval], params], param];
   Return[
      With[{i=Position[#[[;; , 5]], Max[#[[;; , 5]]]][[1, 1]]},
           {param,
            #[[i, 4]],
            #[[i, 1]],
            #[[i, 2]],
            #[[i, 3]],
            #[[i, 5]],
            2*(#[[i, 5]] - (c0 /. params))/(#[[1, 5]] + #[[-1, 5]] - 2 (c0 /. params))}
      ]&@data
   ];
];


(* Define parameter ranges *)
allscanparams = Sort[DeleteCases[params2[[;; , 1]], Alternatives @@ {W, A, DD, tmax, \[Mu]0, c0, k, KW, KA, kD, nD}]];
scanranges = <|Which[
      # === n, # -> Join[Range[30], {40, 50, 100}],
      # === alpha, # -> 10^Range[-1.5, 2, .1],
      # === kA0 || # === kW0, # -> 10^Range[-3, 2, .1],
      # === kc || # === kuc, # -> 10^Range[-3, 3, .1]
      ] & /@ allscanparams|>;
Arange = 10^Join[{-\[Infinity]}, Range[-1, 2, .1]];
Wrange = 10^Join[{-\[Infinity]}, Range[-1, 2, .1]];


(* Run single fitness-curve simulation (DAPG range) *)
(*Example $CommandLine: {"math","-script","simulateparam.nb","4","20","3","2"}*)
inputargs = $CommandLine;
arrayidx = ToExpression[inputargs[[4]]];
idxs = 1 + Append[QuotientRemainder[#[[1]], 32], #[[2]]] &@ QuotientRemainder[#, 32] &@ (arrayidx - 1);
testparam = allscanparams[[idxs[[1]]]];
Aidx = idxs[[2]];
Widx = idxs[[3]];
outdata = RunParam[testparam, #, params2, Arange[[Aidx]], Wrange[[Widx]]] & /@ scanranges[testparam];
Print["Parameter\tparam value\tA\tW\toptimal D\tmaximum yield\tNonmonotonicity"]
Print[StringRiffle[ToString /@ #, "\t"]] & /@ outdata

