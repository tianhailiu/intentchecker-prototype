(set-option :produce-models true)
(set-logic QF_NRA)

; code.py:sample, arrays of length 2, path 1: can the code violate the specification?
; sat: yes, unsat: no
(declare-const x_0 Real)
(declare-const x_1 Real)
(declare-const sqrt!1714 Real)
(declare-const m Real)
(declare-const y Real)
(declare-const sqrt!1713 Real)
(declare-const code!result Real)

; branches taken by the code, including divisions by a nonzero number
(assert (and (not (= 2.0 0.0))
     (not (= 1.0 0.0))
     (not (< (/ (+ (* (- x_0 (/ (+ x_0 x_1) 2.0)) (- x_0 (/ (+ x_0 x_1) 2.0)))
                   (* (- x_1 (/ (+ x_0 x_1) 2.0)) (- x_1 (/ (+ x_0 x_1) 2.0))))
                1.0)
             0.0))
     (>= sqrt!1714 0.0)
     (= (* sqrt!1714 sqrt!1714)
        (/ (+ (* (- x_0 (/ (+ x_0 x_1) 2.0)) (- x_0 (/ (+ x_0 x_1) 2.0)))
              (* (- x_1 (/ (+ x_0 x_1) 2.0)) (- x_1 (/ (+ x_0 x_1) 2.0))))
           1.0))))

; R1: m == sum(x) / len(x)
(assert (= m (/ (+ x_0 x_1) 2.0)))

; R2: y == sqrt(sum((x - m)**2) / (len(x) - 1))
(assert (and (= y sqrt!1713)
     (distinct (- 2.0 1.0) 0.0)
     (>= sqrt!1713 0.0)
     (= (* sqrt!1713 sqrt!1713)
        (/ (+ (* (- x_0 m) (- x_0 m)) (* (- x_1 m) (- x_1 m))) (- 2.0 1.0)))))

; result of the code
(assert (= code!result sqrt!1714))

; the code differs from the specification
(assert (distinct code!result y))

(check-sat) ; answer: unsat
