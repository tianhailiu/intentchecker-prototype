(set-option :produce-models true)
(set-logic NRA)

; S, arrays of length 2: is there a valid input for which no result satisfies all requirements?
; sat: the specification is inconsistent; unsat: it is consistent
(declare-const s_0 Real)
(declare-const s_1 Real)
(declare-const d_0 Real)
(declare-const d_1 Real)

; precondition P1: s > 0
(assert (and (< 0.0 s_0) (< 0.0 s_1)))

; no result satisfies R1, R2, R3, R4, R5
(assert (forall ((v_0 Real) (v_1 Real) (w_0 Real) (w_1 Real) (y Real))
  (not (and (= y (+ (* w_0 d_0) (* w_1 d_1)))
            (= 1.0 (+ w_0 w_1))
            (= v_0
               (ite (< (/ 1.0 (* s_0 s_0))
                       (* 4.0
                          (ite (< (/ 1.0 (* s_1 s_1)) (/ 1.0 (* s_0 s_0)))
                               (/ 1.0 (* s_1 s_1))
                               (/ 1.0 (* s_0 s_0)))))
                    (/ 1.0 (* s_0 s_0))
                    (* 4.0
                       (ite (< (/ 1.0 (* s_1 s_1)) (/ 1.0 (* s_0 s_0)))
                            (/ 1.0 (* s_1 s_1))
                            (/ 1.0 (* s_0 s_0))))))
            (= v_1
               (ite (< (/ 1.0 (* s_1 s_1))
                       (* 4.0
                          (ite (< (/ 1.0 (* s_1 s_1)) (/ 1.0 (* s_0 s_0)))
                               (/ 1.0 (* s_1 s_1))
                               (/ 1.0 (* s_0 s_0)))))
                    (/ 1.0 (* s_1 s_1))
                    (* 4.0
                       (ite (< (/ 1.0 (* s_1 s_1)) (/ 1.0 (* s_0 s_0)))
                            (/ 1.0 (* s_1 s_1))
                            (/ 1.0 (* s_0 s_0))))))
            (distinct (* s_0 s_0) 0.0)
            (distinct (* s_1 s_1) 0.0)
            (= w_0 (/ v_0 (+ v_0 v_1)))
            (= w_1 (/ v_1 (+ v_0 v_1)))
            (distinct (+ v_0 v_1) 0.0)
            (<= (ite (> w_1 w_0) w_1 w_0) (* 4.0 (ite (< w_1 w_0) w_1 w_0)))))))

(check-sat) ; answer: unsat
