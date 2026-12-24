(set-option :produce-models true)
(set-logic NRA)

; S3 (weights 1/s^2), arrays of length 2: is there a valid input for which no result satisfies all requirements?
; sat: the specification is inconsistent; unsat: it is consistent
(declare-const s_0 Real)
(declare-const s_1 Real)
(declare-const d_0 Real)
(declare-const d_1 Real)

; precondition P1: s > 0
(assert (and (< 0.0 s_0) (< 0.0 s_1)))

; no result satisfies R1, R2, R3
(assert (forall ((w_0 Real) (w_1 Real) (y Real))
  (not (and (= y (+ (* w_0 d_0) (* w_1 d_1)))
            (= 1.0 (+ w_0 w_1))
            (= w_0
               (/ (/ 1.0 (* s_0 s_0))
                  (+ (/ 1.0 (* s_0 s_0)) (/ 1.0 (* s_1 s_1)))))
            (= w_1
               (/ (/ 1.0 (* s_1 s_1))
                  (+ (/ 1.0 (* s_0 s_0)) (/ 1.0 (* s_1 s_1)))))
            (distinct (* s_0 s_0) 0.0)
            (distinct (* s_1 s_1) 0.0)
            (distinct (+ (/ 1.0 (* s_0 s_0)) (/ 1.0 (* s_1 s_1))) 0.0)))))

(check-sat) ; answer: unsat
