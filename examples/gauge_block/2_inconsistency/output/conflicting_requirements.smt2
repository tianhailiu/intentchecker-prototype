(set-option :produce-models true)
(set-logic QF_NRA)

; S: can these requirements hold together for this input?
; unsat: they conflict
(declare-const d_0 Real)
(declare-const d_1 Real)
(declare-const s_0 Real)
(declare-const s_1 Real)
(declare-const w_0 Real)
(declare-const w_1 Real)

; concrete input
(assert (and (= 10.0 d_0) (= 30.0 d_1) (= 10.0 s_0) (= 30.0 s_1)))

; R3: w == (1 / s**2) / sum(1 / s**2)
(assert (and (= w_0 (/ (/ 1.0 (* s_0 s_0)) (+ (/ 1.0 (* s_0 s_0)) (/ 1.0 (* s_1 s_1)))))
     (= w_1 (/ (/ 1.0 (* s_1 s_1)) (+ (/ 1.0 (* s_0 s_0)) (/ 1.0 (* s_1 s_1)))))
     (distinct (* s_0 s_0) 0.0)
     (distinct (* s_1 s_1) 0.0)
     (distinct (+ (/ 1.0 (* s_0 s_0)) (/ 1.0 (* s_1 s_1))) 0.0)))

; R4: max(w) <= 2 * min(w)
(assert (<= (ite (> w_1 w_0) w_1 w_0) (* 2.0 (ite (< w_1 w_0) w_1 w_0))))

(check-sat) ; answer: unsat
