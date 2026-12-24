(set-option :produce-models true)
(set-logic QF_NRA)

(push 1)
; corrected_code.py:reference_value, arrays of length 2, path 1: can the code violate the specification?
; sat: yes, unsat: no
(declare-const s_0 Real)
(declare-const s_1 Real)
(declare-const y Real)
(declare-const w_0 Real)
(declare-const d_0 Real)
(declare-const w_1 Real)
(declare-const d_1 Real)
(declare-const v_0 Real)
(declare-const v_1 Real)
(declare-const code!result Real)

; precondition P1: s > 0
(assert (and (< 0.0 s_0) (< 0.0 s_1)))

; branches taken by the code, including divisions by a nonzero number
(assert (and (not (= (* s_0 s_0) 0.0))
     (not (= (* s_1 s_1) 0.0))
     (<= (/ 1.0 (* s_0 s_0)) (/ 1.0 (* s_1 s_1)))
     (<= (/ 1.0 (* s_0 s_0)) (* 4.0 (/ 1.0 (* s_0 s_0))))
     (<= (/ 1.0 (* s_1 s_1)) (* 4.0 (/ 1.0 (* s_0 s_0))))
     (not (= 0.0 (+ (/ 1.0 (* s_0 s_0)) (/ 1.0 (* s_1 s_1)))))
     (not (= (+ (/ 1.0 (* s_0 s_0)) (/ 1.0 (* s_1 s_1))) 0.0))))

; R1: y == sum(w * d)
(assert (= y (+ (* w_0 d_0) (* w_1 d_1))))

; R2: sum(w) == 1
(assert (= 1.0 (+ w_0 w_1)))

; R3: v == min(1 / s**2, 4 * min(1 / s**2))
(assert (and (= v_0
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
     (distinct (* s_1 s_1) 0.0)))

; R4: w == v / sum(v)
(assert (and (= w_0 (/ v_0 (+ v_0 v_1)))
     (= w_1 (/ v_1 (+ v_0 v_1)))
     (distinct (+ v_0 v_1) 0.0)))

; R5: max(w) <= 4 * min(w)
(assert (<= (ite (> w_1 w_0) w_1 w_0) (* 4.0 (ite (< w_1 w_0) w_1 w_0))))

; result of the code
(assert (= code!result
   (/ (+ (* d_0 (/ 1.0 (* s_0 s_0))) (* d_1 (/ 1.0 (* s_1 s_1))))
      (+ (/ 1.0 (* s_0 s_0)) (/ 1.0 (* s_1 s_1))))))

; the code differs from the specification
(assert (distinct code!result y))

(check-sat) ; answer: unsat
(pop 1)

(push 1)
; corrected_code.py:reference_value, arrays of length 2, path 2: can the code violate the specification?
; sat: yes, unsat: no
(declare-const s_0 Real)
(declare-const s_1 Real)
(declare-const y Real)
(declare-const w_0 Real)
(declare-const d_0 Real)
(declare-const w_1 Real)
(declare-const d_1 Real)
(declare-const v_0 Real)
(declare-const v_1 Real)
(declare-const code!result Real)

; precondition P1: s > 0
(assert (and (< 0.0 s_0) (< 0.0 s_1)))

; branches taken by the code, including divisions by a nonzero number
(assert (and (not (= (* s_0 s_0) 0.0))
     (not (= (* s_1 s_1) 0.0))
     (<= (/ 1.0 (* s_0 s_0)) (/ 1.0 (* s_1 s_1)))
     (<= (/ 1.0 (* s_0 s_0)) (* 4.0 (/ 1.0 (* s_0 s_0))))
     (not (<= (/ 1.0 (* s_1 s_1)) (* 4.0 (/ 1.0 (* s_0 s_0)))))
     (not (= 0.0 (+ (/ 1.0 (* s_0 s_0)) (* 4.0 (/ 1.0 (* s_0 s_0))))))
     (not (= (+ (/ 1.0 (* s_0 s_0)) (* 4.0 (/ 1.0 (* s_0 s_0)))) 0.0))))

; R1: y == sum(w * d)
(assert (= y (+ (* w_0 d_0) (* w_1 d_1))))

; R2: sum(w) == 1
(assert (= 1.0 (+ w_0 w_1)))

; R3: v == min(1 / s**2, 4 * min(1 / s**2))
(assert (and (= v_0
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
     (distinct (* s_1 s_1) 0.0)))

; R4: w == v / sum(v)
(assert (and (= w_0 (/ v_0 (+ v_0 v_1)))
     (= w_1 (/ v_1 (+ v_0 v_1)))
     (distinct (+ v_0 v_1) 0.0)))

; R5: max(w) <= 4 * min(w)
(assert (<= (ite (> w_1 w_0) w_1 w_0) (* 4.0 (ite (< w_1 w_0) w_1 w_0))))

; result of the code
(assert (= code!result
   (/ (+ (* d_0 (/ 1.0 (* s_0 s_0))) (* d_1 (* 4.0 (/ 1.0 (* s_0 s_0)))))
      (+ (/ 1.0 (* s_0 s_0)) (* 4.0 (/ 1.0 (* s_0 s_0)))))))

; the code differs from the specification
(assert (distinct code!result y))

(check-sat) ; answer: unsat
(pop 1)

(push 1)
; corrected_code.py:reference_value, arrays of length 2, path 3: can the code violate the specification?
; sat: yes, unsat: no
(declare-const s_0 Real)
(declare-const s_1 Real)
(declare-const y Real)
(declare-const w_0 Real)
(declare-const d_0 Real)
(declare-const w_1 Real)
(declare-const d_1 Real)
(declare-const v_0 Real)
(declare-const v_1 Real)
(declare-const code!result Real)

; precondition P1: s > 0
(assert (and (< 0.0 s_0) (< 0.0 s_1)))

; branches taken by the code, including divisions by a nonzero number
(assert (and (not (= (* s_0 s_0) 0.0))
     (not (= (* s_1 s_1) 0.0))
     (not (<= (/ 1.0 (* s_0 s_0)) (/ 1.0 (* s_1 s_1))))
     (<= (/ 1.0 (* s_0 s_0)) (* 4.0 (/ 1.0 (* s_1 s_1))))
     (<= (/ 1.0 (* s_1 s_1)) (* 4.0 (/ 1.0 (* s_1 s_1))))
     (not (= 0.0 (+ (/ 1.0 (* s_0 s_0)) (/ 1.0 (* s_1 s_1)))))
     (not (= (+ (/ 1.0 (* s_0 s_0)) (/ 1.0 (* s_1 s_1))) 0.0))))

; R1: y == sum(w * d)
(assert (= y (+ (* w_0 d_0) (* w_1 d_1))))

; R2: sum(w) == 1
(assert (= 1.0 (+ w_0 w_1)))

; R3: v == min(1 / s**2, 4 * min(1 / s**2))
(assert (and (= v_0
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
     (distinct (* s_1 s_1) 0.0)))

; R4: w == v / sum(v)
(assert (and (= w_0 (/ v_0 (+ v_0 v_1)))
     (= w_1 (/ v_1 (+ v_0 v_1)))
     (distinct (+ v_0 v_1) 0.0)))

; R5: max(w) <= 4 * min(w)
(assert (<= (ite (> w_1 w_0) w_1 w_0) (* 4.0 (ite (< w_1 w_0) w_1 w_0))))

; result of the code
(assert (= code!result
   (/ (+ (* d_0 (/ 1.0 (* s_0 s_0))) (* d_1 (/ 1.0 (* s_1 s_1))))
      (+ (/ 1.0 (* s_0 s_0)) (/ 1.0 (* s_1 s_1))))))

; the code differs from the specification
(assert (distinct code!result y))

(check-sat) ; answer: unsat
(pop 1)

(push 1)
; corrected_code.py:reference_value, arrays of length 2, path 4: can the code violate the specification?
; sat: yes, unsat: no
(declare-const s_0 Real)
(declare-const s_1 Real)
(declare-const y Real)
(declare-const w_0 Real)
(declare-const d_0 Real)
(declare-const w_1 Real)
(declare-const d_1 Real)
(declare-const v_0 Real)
(declare-const v_1 Real)
(declare-const code!result Real)

; precondition P1: s > 0
(assert (and (< 0.0 s_0) (< 0.0 s_1)))

; branches taken by the code, including divisions by a nonzero number
(assert (and (not (= (* s_0 s_0) 0.0))
     (not (= (* s_1 s_1) 0.0))
     (not (<= (/ 1.0 (* s_0 s_0)) (/ 1.0 (* s_1 s_1))))
     (not (<= (/ 1.0 (* s_0 s_0)) (* 4.0 (/ 1.0 (* s_1 s_1)))))
     (<= (/ 1.0 (* s_1 s_1)) (* 4.0 (/ 1.0 (* s_1 s_1))))
     (not (= 0.0 (+ (* 4.0 (/ 1.0 (* s_1 s_1))) (/ 1.0 (* s_1 s_1)))))
     (not (= (+ (* 4.0 (/ 1.0 (* s_1 s_1))) (/ 1.0 (* s_1 s_1))) 0.0))))

; R1: y == sum(w * d)
(assert (= y (+ (* w_0 d_0) (* w_1 d_1))))

; R2: sum(w) == 1
(assert (= 1.0 (+ w_0 w_1)))

; R3: v == min(1 / s**2, 4 * min(1 / s**2))
(assert (and (= v_0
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
     (distinct (* s_1 s_1) 0.0)))

; R4: w == v / sum(v)
(assert (and (= w_0 (/ v_0 (+ v_0 v_1)))
     (= w_1 (/ v_1 (+ v_0 v_1)))
     (distinct (+ v_0 v_1) 0.0)))

; R5: max(w) <= 4 * min(w)
(assert (<= (ite (> w_1 w_0) w_1 w_0) (* 4.0 (ite (< w_1 w_0) w_1 w_0))))

; result of the code
(assert (= code!result
   (/ (+ (* d_0 (* 4.0 (/ 1.0 (* s_1 s_1)))) (* d_1 (/ 1.0 (* s_1 s_1))))
      (+ (* 4.0 (/ 1.0 (* s_1 s_1))) (/ 1.0 (* s_1 s_1))))))

; the code differs from the specification
(assert (distinct code!result y))

(check-sat) ; answer: unsat
(pop 1)
