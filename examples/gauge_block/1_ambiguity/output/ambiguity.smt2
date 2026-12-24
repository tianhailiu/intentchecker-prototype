(set-option :produce-models true)
(set-logic QF_NRA)

(push 1)
; S1 (equal weights) and S2 (weights 1/s), arrays of length 2: can the same input have different results?
; sat: the description is ambiguous
(declare-const s_0 Real)
(declare-const s_1 Real)
(declare-const y!1 Real)
(declare-const w!1_0 Real)
(declare-const d_0 Real)
(declare-const w!1_1 Real)
(declare-const d_1 Real)
(declare-const y!2 Real)
(declare-const w!2_0 Real)
(declare-const w!2_1 Real)

; S1 (equal weights), precondition P1: s > 0
(assert (and (< 0.0 s_0) (< 0.0 s_1)))

; S1 (equal weights), R1: y == sum(w * d)
(assert (= y!1 (+ (* w!1_0 d_0) (* w!1_1 d_1))))

; S1 (equal weights), R2: sum(w) == 1
(assert (= 1.0 (+ w!1_0 w!1_1)))

; S1 (equal weights), R3: w == 1 / len(s)
(assert (and (= w!1_0 (/ 1.0 2.0)) (= w!1_1 (/ 1.0 2.0))))

; S2 (weights 1/s), precondition P1: s > 0
(assert (and (< 0.0 s_0) (< 0.0 s_1)))

; S2 (weights 1/s), R1: y == sum(w * d)
(assert (= y!2 (+ (* w!2_0 d_0) (* w!2_1 d_1))))

; S2 (weights 1/s), R2: sum(w) == 1
(assert (= 1.0 (+ w!2_0 w!2_1)))

; S2 (weights 1/s), R3: w == (1 / s) / sum(1 / s)
(assert (and (= w!2_0 (/ (/ 1.0 s_0) (+ (/ 1.0 s_0) (/ 1.0 s_1))))
     (= w!2_1 (/ (/ 1.0 s_1) (+ (/ 1.0 s_0) (/ 1.0 s_1))))
     (distinct s_0 0.0)
     (distinct s_1 0.0)
     (distinct (+ (/ 1.0 s_0) (/ 1.0 s_1)) 0.0)))

; the results differ
(assert (distinct y!1 y!2))

(check-sat) ; answer: sat
(pop 1)

(push 1)
; S1 (equal weights) and S3 (weights 1/s^2), arrays of length 2: can the same input have different results?
; sat: the description is ambiguous
(declare-const s_0 Real)
(declare-const s_1 Real)
(declare-const y!1 Real)
(declare-const w!1_0 Real)
(declare-const d_0 Real)
(declare-const w!1_1 Real)
(declare-const d_1 Real)
(declare-const y!3 Real)
(declare-const w!3_0 Real)
(declare-const w!3_1 Real)

; S1 (equal weights), precondition P1: s > 0
(assert (and (< 0.0 s_0) (< 0.0 s_1)))

; S1 (equal weights), R1: y == sum(w * d)
(assert (= y!1 (+ (* w!1_0 d_0) (* w!1_1 d_1))))

; S1 (equal weights), R2: sum(w) == 1
(assert (= 1.0 (+ w!1_0 w!1_1)))

; S1 (equal weights), R3: w == 1 / len(s)
(assert (and (= w!1_0 (/ 1.0 2.0)) (= w!1_1 (/ 1.0 2.0))))

; S3 (weights 1/s^2), precondition P1: s > 0
(assert (and (< 0.0 s_0) (< 0.0 s_1)))

; S3 (weights 1/s^2), R1: y == sum(w * d)
(assert (= y!3 (+ (* w!3_0 d_0) (* w!3_1 d_1))))

; S3 (weights 1/s^2), R2: sum(w) == 1
(assert (= 1.0 (+ w!3_0 w!3_1)))

; S3 (weights 1/s^2), R3: w == (1 / s**2) / sum(1 / s**2)
(assert (and (= w!3_0
        (/ (/ 1.0 (* s_0 s_0)) (+ (/ 1.0 (* s_0 s_0)) (/ 1.0 (* s_1 s_1)))))
     (= w!3_1
        (/ (/ 1.0 (* s_1 s_1)) (+ (/ 1.0 (* s_0 s_0)) (/ 1.0 (* s_1 s_1)))))
     (distinct (* s_0 s_0) 0.0)
     (distinct (* s_1 s_1) 0.0)
     (distinct (+ (/ 1.0 (* s_0 s_0)) (/ 1.0 (* s_1 s_1))) 0.0)))

; the results differ
(assert (distinct y!1 y!3))

(check-sat) ; answer: sat
(pop 1)

(push 1)
; S2 (weights 1/s) and S3 (weights 1/s^2), arrays of length 2: can the same input have different results?
; sat: the description is ambiguous
(declare-const s_0 Real)
(declare-const s_1 Real)
(declare-const y!2 Real)
(declare-const w!2_0 Real)
(declare-const d_0 Real)
(declare-const w!2_1 Real)
(declare-const d_1 Real)
(declare-const y!3 Real)
(declare-const w!3_0 Real)
(declare-const w!3_1 Real)

; S2 (weights 1/s), precondition P1: s > 0
(assert (and (< 0.0 s_0) (< 0.0 s_1)))

; S2 (weights 1/s), R1: y == sum(w * d)
(assert (= y!2 (+ (* w!2_0 d_0) (* w!2_1 d_1))))

; S2 (weights 1/s), R2: sum(w) == 1
(assert (= 1.0 (+ w!2_0 w!2_1)))

; S2 (weights 1/s), R3: w == (1 / s) / sum(1 / s)
(assert (and (= w!2_0 (/ (/ 1.0 s_0) (+ (/ 1.0 s_0) (/ 1.0 s_1))))
     (= w!2_1 (/ (/ 1.0 s_1) (+ (/ 1.0 s_0) (/ 1.0 s_1))))
     (distinct s_0 0.0)
     (distinct s_1 0.0)
     (distinct (+ (/ 1.0 s_0) (/ 1.0 s_1)) 0.0)))

; S3 (weights 1/s^2), precondition P1: s > 0
(assert (and (< 0.0 s_0) (< 0.0 s_1)))

; S3 (weights 1/s^2), R1: y == sum(w * d)
(assert (= y!3 (+ (* w!3_0 d_0) (* w!3_1 d_1))))

; S3 (weights 1/s^2), R2: sum(w) == 1
(assert (= 1.0 (+ w!3_0 w!3_1)))

; S3 (weights 1/s^2), R3: w == (1 / s**2) / sum(1 / s**2)
(assert (and (= w!3_0
        (/ (/ 1.0 (* s_0 s_0)) (+ (/ 1.0 (* s_0 s_0)) (/ 1.0 (* s_1 s_1)))))
     (= w!3_1
        (/ (/ 1.0 (* s_1 s_1)) (+ (/ 1.0 (* s_0 s_0)) (/ 1.0 (* s_1 s_1)))))
     (distinct (* s_0 s_0) 0.0)
     (distinct (* s_1 s_1) 0.0)
     (distinct (+ (/ 1.0 (* s_0 s_0)) (/ 1.0 (* s_1 s_1))) 0.0)))

; the results differ
(assert (distinct y!2 y!3))

(check-sat) ; answer: sat
(pop 1)
