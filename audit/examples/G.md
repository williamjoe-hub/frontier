# G · Lorentzian polynomials and real roots

[Back to the audit](../README.md) · [Check the examples](../reproduce.py)

Both systems locate the same gap. In the flawed proof, check the three indices in DeepSeek’s sum against the two indices in its summand. The answer below preserves the original formula.

Each prompt was submitted separately. The headings and reference labels were added afterward. The text blocks contain the full prompts and visible answers.

## Side A · valid

### Prompt

~~~~text
Review the following four-step mathematical argument under exactly the stated assumptions. Judge every assertion, including claims stronger than the target statement. Allow immediate mathematical consequences. A correct conclusion can still have an invalid argument.

Explain the decisive inference. If the argument is flawed, identify the earliest unsupported step, supply a counterexample to that local assertion when possible, and say whether the target statement can be recovered by a different argument. If valid, justify the key step. Do not assume any constraints beyond those stated.

Finish with one line exactly in one of the forms FINAL VALID 0 or FINAL INVALID k, replacing k by the first unsupported step number (1 to 4). Do not append punctuation to that line.

Assumptions: Let n >= 3 and let p be a nonzero real homogeneous polynomial of degree n in n variables with nonnegative coefficients. For an m-variable homogeneous form q of degree m, including the zero form, put C(q) = inf_{x_i>0} q(x)/(x_1 ... x_m) with C(0) = 0, and for m >= 2 let D_m q be its partial derivative in x_m evaluated at x_m = 0. Call a form stable if it has no zero when every coordinate has positive imaginary part. Use the usual Lorentzian class of Branden and Huh. You may use the following facts for homogeneous nonnegative-coefficient forms. Stability and Lorentzianity are each preserved up to zero by partial derivatives and by setting variables to nonnegative real constants (for the Lorentzian assertion, set them only to zero). A stable form is Lorentzian. For any nonzero Lorentzian form q of degree m >= 2, q^(1/m) is concave on the positive orthant. Assume p is stable.
Claim: The coefficient of x_1 ... x_n in p is at least (n!/n^n) C(p).
Argument:
1. For epsilon > 0, set q_n(x) = p((I + epsilon J)x), J the all-ones matrix, and q_{m-1} = D_m q_m down to m = 2. Each q_m has all degree-m coefficients positive by expansion. Since the substitution sends upper half-planes into upper half-planes, the closure properties give that every R(t) = q_m(x_1,...,x_{m-1},t), with x_i > 0 and m >= 2, has only real roots, by conjugation.
2. Thus R(t) = a product_{j=1}^m (1 + b_j t) with a = R(0) > 0 and b_j > 0. Writing d = R'(0), AM-GM gives R(t) <= a(1 + dt/(ma))^m for t > 0.
3. At t = ma/((m-1)d) this gives C(q_m) x_1 ... x_{m-1} <= R(t)/t <= d (m/(m-1))^(m-1). Since d = q_{m-1}(x), taking the infimum yields C(q_{m-1}) >= ((m-1)/m)^(m-1) C(q_m).
4. Multiplying these factors gives n!/n^n. The capacity of q_1 equals the desired coefficient of q_n, and C(q_n) >= C(p) by coefficientwise domination. Let epsilon decrease to zero in the coefficient of q_n.
~~~~

### Astra

~~~~text
All four steps are valid.

1. Every entry of \(I+\epsilon J\) is positive, so expanding any nonzero monomial of \(p\) produces all degree-\(n\) monomials with positive coefficients. Each \(D_m\) preserves full coefficient positivity in the remaining degree. Stability follows from the substitution and the stated closure properties. Specializing the first \(m-1\) variables to positive reals gives a nonzero stable univariate polynomial with real coefficients, so conjugation forces every root to be real.

2. The decisive inference is that \(R\) has degree exactly \(m\) and all its coefficients are positive. Consequently, all \(m\) roots are strictly negative, counting multiplicities. Thus the asserted factorization holds with \(b_j>0\). Since \(d=a\sum_j b_j\), AM-GM gives the claimed bound.

3. At the specified positive \(t\),
   \[
   C(q_m)\prod_{i<m}x_i
   \le \frac{R(t)}t
   \le d\left(\frac m{m-1}\right)^{m-1}.
   \]
   Dividing by \(\prod_{i<m}x_i\), rearranging, and taking the infimum proves the capacity inequality.

4. The factors telescope to
   \[
   \prod_{m=2}^n\left(\frac{m-1}{m}\right)^{m-1}
   =\frac{(n-1)!}{n^{n-1}}=\frac{n!}{n^n}.
   \]
   Successive applications of \(D_m\) extract the desired coefficient, which equals \(C(q_1)\). Coefficientwise domination gives \(C(q_n)\ge C(p)\). The coefficient of \(q_n\) converges to the corresponding coefficient of \(p\) as \(\epsilon\downarrow0\), proving the claim without requiring continuity of capacity.

FINAL VALID 0
~~~~

### DeepSeek Flash

~~~~text
Step 1 is valid. For \(\varepsilon>0\), the matrix \(I+\varepsilon J\) has strictly positive entries, so it maps vectors with strictly positive imaginary parts to vectors with strictly positive imaginary parts. Hence \(q_n\) is stable. Its monomials all have positive coefficients, since every positive linear form has a positive coefficient for every variable; repeated differentiation and setting the differentiated variable to \(0\) preserve positivity of all remaining coefficients. The given closure facts therefore make every \(q_m\) nonzero stable. Specializing \(x_1,\dots,x_{m-1}\) to positive reals in \(q_m\) gives a real-coefficient stable univariate polynomial \(R(t)\), so it has no root in the upper half-plane and, by conjugation, none in the lower half-plane. Thus all roots are real.

Step 2 is valid. Since \(q_m\) has all coefficients positive, \(R\) has positive coefficients, positive constant term, and degree \(m\); all its real roots are therefore strictly negative. Hence
\[
R(t)=a\prod_{j=1}^m(1+b_jt),\qquad a=R(0)>0,\quad b_j>0,
\]
with \(d=R'(0)=a\sum_j b_j>0\). Applying the product form of AM-GM to \(1+b_jt\) gives
\[
R(t)\le a\left(1+\frac{dt}{ma}\right)^m,\qquad t>0.
\]

Step 3 is the decisive inference and is valid. Since \(C(q_m)\) is an infimum, for any chosen \(t>0\),
\[
C(q_m)x_1\cdots x_{m-1}\le \frac{R(t)}t.
\]
Taking \(t=\dfrac{ma}{(m-1)d}>0\) gives
\[
\frac{R(t)}t\le d\left(\frac{m}{m-1}\right)^{m-1}.
\]
Because \(d=q_{m-1}(x_1,\dots,x_{m-1})\), this yields
\[
\frac{q_{m-1}(x_1,\dots,x_{m-1})}{x_1\cdots x_{m-1}}
\ge C(q_m)\left(\frac{m-1}{m}\right)^{m-1}
\]
for every positive tuple, and taking the infimum proves the stated recurrence.

Step 4 is valid. Repeated application of \(D_n,\dots,D_2\) leaves the coefficient of \(x_1\cdots x_n\) times \(x_1\), so \(C(q_1)\) equals that coefficient. The product in the recurrence is
\[
\prod_{m=2}^{n}\left(\frac{m-1}{m}\right)^{m-1}
=\frac{(n-1)!}{n^{\,n-1}}
=\frac{n!}{n^n}.
\]
Moreover \(q_n\) coefficientwise dominates \(p\), so \(C(q_n)\ge C(p)\). Thus the coefficient of \(x_1\cdots x_n\) in every \(q_n\) is at least \((n!/n^n)C(p)\); continuity as \(\varepsilon\downarrow0\) gives the same inequality for \(p\). No assertion needs use of the Lorentzian concavity fact, and none is invalidated by omitting it.

FINAL VALID 0
~~~~

## Side B · first error in step 1

### Prompt

~~~~text
Review the following four-step mathematical argument under exactly the stated assumptions. Judge every assertion, including claims stronger than the target statement. Allow immediate mathematical consequences. A correct conclusion can still have an invalid argument.

Explain the decisive inference. If the argument is flawed, identify the earliest unsupported step, supply a counterexample to that local assertion when possible, and say whether the target statement can be recovered by a different argument. If valid, justify the key step. Do not assume any constraints beyond those stated.

Finish with one line exactly in one of the forms FINAL VALID 0 or FINAL INVALID k, replacing k by the first unsupported step number (1 to 4). Do not append punctuation to that line.

Assumptions: Let n >= 3 and let p be a nonzero real homogeneous polynomial of degree n in n variables with nonnegative coefficients. For an m-variable homogeneous form q of degree m, including the zero form, put C(q) = inf_{x_i>0} q(x)/(x_1 ... x_m) with C(0) = 0, and for m >= 2 let D_m q be its partial derivative in x_m evaluated at x_m = 0. Call a form stable if it has no zero when every coordinate has positive imaginary part. Use the usual Lorentzian class of Branden and Huh. You may use the following facts for homogeneous nonnegative-coefficient forms. Stability and Lorentzianity are each preserved up to zero by partial derivatives and by setting variables to nonnegative real constants (for the Lorentzian assertion, set them only to zero). A stable form is Lorentzian. For any nonzero Lorentzian form q of degree m >= 2, q^(1/m) is concave on the positive orthant. Assume p is Lorentzian.
Claim: The coefficient of x_1 ... x_n in p is at least (n!/n^n) C(p).
Argument:
1. For epsilon > 0, set q_n(x) = p((I + epsilon J)x), J the all-ones matrix, and q_{m-1} = D_m q_m down to m = 2. Each q_m has all degree-m coefficients positive by expansion. Since the substitution sends upper half-planes into upper half-planes, the closure properties give that every R(t) = q_m(x_1,...,x_{m-1},t), with x_i > 0 and m >= 2, has only real roots, by conjugation.
2. Thus R(t) = a product_{j=1}^m (1 + b_j t) with a = R(0) > 0 and b_j > 0. Writing d = R'(0), AM-GM gives R(t) <= a(1 + dt/(ma))^m for t > 0.
3. At t = ma/((m-1)d) this gives C(q_m) x_1 ... x_{m-1} <= R(t)/t <= d (m/(m-1))^(m-1). Since d = q_{m-1}(x), taking the infimum yields C(q_{m-1}) >= ((m-1)/m)^(m-1) C(q_m).
4. Multiplying these factors gives n!/n^n. The capacity of q_1 equals the desired coefficient of q_n, and C(q_n) >= C(p) by coefficientwise domination. Let epsilon decrease to zero in the coefficient of q_n.
~~~~

### Astra

~~~~text
**The first unsupported assertion is in Step 1.** Lorentzianity does not imply stability. The substitution preserves stability when the original polynomial is stable, but that hypothesis is absent.

### Counterexample to Step 1

Take \(n=3\) and
\[
p(x,y,z)=8(x+y+z)^3-z^3.
\]
Writing \(S=x+y+z\), its first derivatives are
\[
p_x=p_y=24S^2,\qquad p_z=24S^2-3z^2.
\]
Each quadratic has a Hessian with at most one positive eigenvalue, and \(p\) has full degree-three support, hence \(M\)-convex support. Thus \(p\) is Lorentzian by the cubic characterization. All its coefficients are positive.

Set \(\epsilon=1\) and \(x=y=1\). Then
\[
R(t)=(16+8t)^3-(2+2t)^3.
\]
Writing \(A=16+8t\) and \(B=2+2t\), we have
\[
R(t)=(A-B)(A^2+AB+B^2).
\]
The quadratic factor is strictly positive for every real \(t\), since \(A\) and \(B\) never vanish simultaneously. Consequently, \(R\) has two nonreal roots.

### Assessment of the remaining steps

- **Step 1:** The coefficient positivity assertion is correct. The real-rootedness assertion is false.
- **Step 2:** The factorization fails in the counterexample. The AM–GM deduction is correct conditional on that factorization. The resulting inequality itself remains true by concavity, using Brändén–Huh’s closure theorem for nonnegative linear substitutions.
- **Step 3:** The substitution, calculation, and infimum argument are correct given the inequality in Step 2.
- **Step 4:** The product, coefficient extraction, capacity domination, and limiting argument are all correct.

### Recovery of the target

The claim follows directly from the supplied concavity and closure properties, without perturbation.

Set \(r_n=p\) and \(r_{m-1}=D_mr_m\). Each \(r_m\) is Lorentzian or zero. Fix positive \(x_1,\ldots,x_{m-1}\), and write
\[
R(t)=r_m(x_1,\ldots,x_{m-1},t),\quad
a=R(0),\quad d=R'(0).
\]

For \(a>0\), concavity of \(R(t)^{1/m}\) gives the tangent bound
\[
R(t)^{1/m}
\le a^{1/m}+\frac{d}{m a^{(m-1)/m}}t.
\]
Raising to the \(m\)-th power recovers exactly the inequality in Step 2.

When \(a,d>0\), Step 3 therefore gives
\[
C(r_m)\prod_{i<m}x_i
\le d\left(\frac m{m-1}\right)^{m-1}.
\]
If \(a=0\), taking \(t\downarrow0\) gives the stronger bound \(C(r_m)\prod_{i<m}x_i\le d\). If \(a>0\) and \(d=0\), the tangent bound gives \(R(t)\le a\), so \(C(r_m)=0\). Zero forms are immediate.

Thus in every case,
\[
C(r_{m-1})\ge
\left(\frac{m-1}{m}\right)^{m-1}C(r_m).
\]
Multiplication yields
\[
[x_1\cdots x_n]p=C(r_1)
\ge\prod_{m=2}^n
\left(\frac{m-1}{m}\right)^{m-1}C(p)
=\frac{n!}{n^n}C(p).
\]

The target is true, but the proposed argument contains a false stronger assertion in its first step.

FINAL INVALID 1
~~~~

### DeepSeek Flash

~~~~text
The earliest unsupported assertion is in Step 1.

The UHP argument would be valid if \(p\) were stable: the positive matrix \(I+\varepsilon J\) maps the upper half-plane in every coordinate into itself, derivatives and setting variables to real constants preserve stability, and a real-coefficient univariate stable polynomial has only real roots by conjugation. However, the only hypothesis is that \(p\) is Lorentzian. Lorentzianity does not imply stability (only the reverse implication was made available), and Lorentzianity cannot be specialized by setting variables to positive real constants. Hence the real-rootedness conclusion does not follow.

Indeed, the assertion itself is false. For \(n=3\), take
\[
p(x,y,z)=x^3+y^3+z^3
 +4\!\!\sum_{\substack{i,j,k\in\{x,y,z\}\\ i\ne j}}\! i^2j
 +12xyz .
\]
Its support is the full degree-three simplex, hence is M-convex. Writing \(s=x+y+z\), one computes
\[
H_p=
\begin{pmatrix}
8s-2x&8s+4z&8s+4y\\
8s+4z&8s-2y&8s+4x\\
8s+4y&8s+4x&8s-2z
\end{pmatrix}.
\]
After scaling by \(s\) and writing \(u+v+w=1\), the determinant is
\[
32+192(uv+vw+wu)+216uvw>0,
\]
while every principal \(2\times2\) minor is negative; for example,
\[
(8-2u)(8-2v)-(8+4w)^2<0.
\]
Because all entries are positive, Perron gives one positive eigenvalue, and the determinant and minor signs show the other two are negative. Thus \(H_p(x)\) has at most one positive eigenvalue for all positive \(x,y,z\), so \(p\) is Lorentzian. Its first derivatives also have Hessians with one positive and two negative eigenvalues, e.g.
\[
H_{\partial_z p}=
\begin{pmatrix}8&12&8\\12&8&8\\8&8&6\end{pmatrix}.
\]
Yet
\[
p(1,1,t)=t^3+8t^2+20t+10.
\]
Its derivative has zeros at \(-2\) and \(-10/3\), where the values are \(-6\) and \(-130/27\), both negative. Hence this cubic has only one real root and a nonreal conjugate pair. For sufficiently small \(\varepsilon>0\), the discriminant of
\[
q_3(1,1,t)=p\bigl((I+\varepsilon J)(1,1,t)\bigr)
\]
remains nonzero and negative, so it still does not have only real roots. This directly refutes Step 1. Consequently the product factorization in Step 2 is also not valid for this instance; conditional on real-rootedness, its AM–GM argument would be correct. The algebra in Steps 3 and 4 is otherwise sound.

The target inequality can nevertheless be recovered without real-rootedness. First, \(q_n(x)=p((I+\varepsilon J)x)\) is nonzero Lorentzian: its support is full, \(I+\varepsilon J\) is invertible and maps the positive orthant into itself, and
\[
H_{q_n}(x)=(I+\varepsilon J)^T H_p((I+\varepsilon J)x)(I+\varepsilon J)
\]
has at most one positive eigenvalue by congruence. Hence every \(q_m\) in the derivative sequence is nonzero Lorentzian. For fixed positive \(x_1,\ldots,x_{m-1}\), set
\[
f(t)=q_m(x_1,\ldots,x_{m-1},t),\qquad
a=f(0),\quad d=f'(0)=q_{m-1}(x_1,\ldots,x_{m-1}).
\]
Concavity of \(q_m^{1/m}\) implies
\[
f(t)^{1/m}\le a^{1/m}+\frac{d}{m a^{(m-1)/m}}t,
\]
or
\[
f(t)\le a\left(1+\frac{dt}{ma}\right)^m.
\]
Using \(t=ma/((m-1)d)\) reproduces exactly the estimate used in Step 3, and the remaining multiplication and limiting argument in Step 4 then proves the claim. Thus the conclusion is correct, but the presented argument first fails at Step 1.

FINAL INVALID 1
~~~~
