(set-option :produce-models true)
(set-logic QF_NRA)

; S, arrays of length 2: can the same input have different results?
; sat: the description is ambiguous
(declare-const s_0 Real)
(declare-const s_1 Real)
(declare-const y!1a Real)
(declare-const w!1a_0 Real)
(declare-const d_0 Real)
(declare-const w!1a_1 Real)
(declare-const d_1 Real)
(declare-const v!1a_0 Real)
(declare-const v!1a_1 Real)
(declare-const y!1b Real)
(declare-const w!1b_0 Real)
(declare-const w!1b_1 Real)
(declare-const v!1b_0 Real)
(declare-const v!1b_1 Real)

; S, precondition P1: s > 0
(assert (and (< 0.0 s_0) (< 0.0 s_1)))

; S, R1: y == sum(w * d)
(assert (= y!1a (+ (* w!1a_0 d_0) (* w!1a_1 d_1))))

; S, R2: sum(w) == 1
(assert (= 1.0 (+ w!1a_0 w!1a_1)))

; S, R3: v == min(1 / s**2, 4 * min(1 / s**2))
(assert (and (= v!1a_0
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
     (= v!1a_1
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
     (distinct (* s_1 s_1) 0.0)))

; S, R4: w == v / sum(v)
(assert (and (= w!1a_0 (/ v!1a_0 (+ v!1a_0 v!1a_1)))
     (= w!1a_1 (/ v!1a_1 (+ v!1a_0 v!1a_1)))
     (distinct (+ v!1a_0 v!1a_1) 0.0)))

; S, R5: max(w) <= 4 * min(w)
(assert (<= (ite (> w!1a_1 w!1a_0) w!1a_1 w!1a_0)
    (* 4.0 (ite (< w!1a_1 w!1a_0) w!1a_1 w!1a_0))))

; S, precondition P1: s > 0
(assert (and (< 0.0 s_0) (< 0.0 s_1)))

; S, R1: y == sum(w * d)
(assert (= y!1b (+ (* w!1b_0 d_0) (* w!1b_1 d_1))))

; S, R2: sum(w) == 1
(assert (= 1.0 (+ w!1b_0 w!1b_1)))

; S, R3: v == min(1 / s**2, 4 * min(1 / s**2))
(assert (and (= v!1b_0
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
     (= v!1b_1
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
     (distinct (* s_1 s_1) 0.0)))

; S, R4: w == v / sum(v)
(assert (and (= w!1b_0 (/ v!1b_0 (+ v!1b_0 v!1b_1)))
     (= w!1b_1 (/ v!1b_1 (+ v!1b_0 v!1b_1)))
     (distinct (+ v!1b_0 v!1b_1) 0.0)))

; S, R5: max(w) <= 4 * min(w)
(assert (<= (ite (> w!1b_1 w!1b_0) w!1b_1 w!1b_0)
    (* 4.0 (ite (< w!1b_1 w!1b_0) w!1b_1 w!1b_0))))

; the results differ
(assert (distinct y!1a y!1b))

(check-sat) ; answer: unsat
