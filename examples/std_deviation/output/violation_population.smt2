(set-option :produce-models true)
(set-logic QF_NRA)

(push 1)
; code.py:population, arrays of length 2, path 1: can the code violate the specification?
; sat: yes, unsat: no
(declare-const x_0 Real)
(declare-const x_1 Real)
(declare-const sqrt!1699 Real)
(declare-const m Real)
(declare-const y Real)
(declare-const sqrt!1698 Real)
(declare-const code!result Real)

; branches taken by the code, including divisions by a nonzero number
(assert (and (not (= 2.0 0.0))
     (not (= 2.0 0.0))
     (not (< (/ (+ (* (- x_0 (/ (+ x_0 x_1) 2.0)) (- x_0 (/ (+ x_0 x_1) 2.0)))
                   (* (- x_1 (/ (+ x_0 x_1) 2.0)) (- x_1 (/ (+ x_0 x_1) 2.0))))
                2.0)
             0.0))
     (>= sqrt!1699 0.0)
     (= (* sqrt!1699 sqrt!1699)
        (/ (+ (* (- x_0 (/ (+ x_0 x_1) 2.0)) (- x_0 (/ (+ x_0 x_1) 2.0)))
              (* (- x_1 (/ (+ x_0 x_1) 2.0)) (- x_1 (/ (+ x_0 x_1) 2.0))))
           2.0))))

; R1: m == sum(x) / len(x)
(assert (= m (/ (+ x_0 x_1) 2.0)))

; R2: y == sqrt(sum((x - m)**2) / (len(x) - 1))
(assert (and (= y sqrt!1698)
     (distinct (- 2.0 1.0) 0.0)
     (>= sqrt!1698 0.0)
     (= (* sqrt!1698 sqrt!1698)
        (/ (+ (* (- x_0 m) (- x_0 m)) (* (- x_1 m) (- x_1 m))) (- 2.0 1.0)))))

; result of the code
(assert (= code!result sqrt!1699))

; the code differs from the specification
(assert (distinct code!result y))

(check-sat) ; answer: sat
(pop 1)

(push 1)
; The same query for the reported input
(declare-const x_0 Real)
(declare-const x_1 Real)
(declare-const sqrt!1699 Real)
(declare-const m Real)
(declare-const y Real)
(declare-const sqrt!1698 Real)
(declare-const code!result Real)

; concrete input
(assert (and (= 10.0 x_0) (= 20.0 x_1)))

; branches taken by the code, including divisions by a nonzero number
(assert (and (not (= 2.0 0.0))
     (not (= 2.0 0.0))
     (not (< (/ (+ (* (- x_0 (/ (+ x_0 x_1) 2.0)) (- x_0 (/ (+ x_0 x_1) 2.0)))
                   (* (- x_1 (/ (+ x_0 x_1) 2.0)) (- x_1 (/ (+ x_0 x_1) 2.0))))
                2.0)
             0.0))
     (>= sqrt!1699 0.0)
     (= (* sqrt!1699 sqrt!1699)
        (/ (+ (* (- x_0 (/ (+ x_0 x_1) 2.0)) (- x_0 (/ (+ x_0 x_1) 2.0)))
              (* (- x_1 (/ (+ x_0 x_1) 2.0)) (- x_1 (/ (+ x_0 x_1) 2.0))))
           2.0))))

; R1: m == sum(x) / len(x)
(assert (= m (/ (+ x_0 x_1) 2.0)))

; R2: y == sqrt(sum((x - m)**2) / (len(x) - 1))
(assert (and (= y sqrt!1698)
     (distinct (- 2.0 1.0) 0.0)
     (>= sqrt!1698 0.0)
     (= (* sqrt!1698 sqrt!1698)
        (/ (+ (* (- x_0 m) (- x_0 m)) (* (- x_1 m) (- x_1 m))) (- 2.0 1.0)))))

; result of the code
(assert (= code!result sqrt!1699))

; the code differs from the specification
(assert (distinct code!result y))

(check-sat) ; answer: sat
(get-value (y code!result)) ; y = 7.07107, code!result = 5
(pop 1)
