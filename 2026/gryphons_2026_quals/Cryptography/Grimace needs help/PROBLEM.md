# Grimace needs help!

Grimace the Evil, the badly behaved twin of Grimace the Good, has changed the
password to Grimace's bank account and encrypted the new password. The rent,
the electricity bill, and a dangerously overdue milkshake-machine repair bill
are all due tonight. As a final insult, the evil twin left behind the encryption
program and its output before disappearing into his purple
laboratory.

Grimace has no idea how to undo the encryption. He promises free milkshakes to
anyone who returns his password before the bills are due.

Grimace the Evil built a small ElGamal-like system using numbers of the form

\[
a+b\varepsilon,
\qquad \varepsilon^2=0,
\]

where `a` and `b` are calculated modulo a prime `p`. The program stores this
number as the pair `(a,b)`. Addition and multiplication are

\[
(a,b)+(c,d)=(a+c,b+d)\pmod p,
\]

\[
(a,b)(c,d)=(ac,ad+bc)\pmod p.
\]

Powers are calculated by repeatedly using this multiplication rule. The
supplied `challenge.py` is the program Grimace the Evil used to encrypt the
hidden flag.

The public starting pair is called `g`, and the public key is

\[
h=g^s,
\]

where `s` is the private exponent. Each ciphertext block contains

\[
c_1=g^k
\]

for a fresh exponent `k`. The program calculates `h^k`, which gives another
pair. It uses the first number in that pair to hide the message block. The
result is stored as `c2`.

`output.txt` contains the JSON printed by one hidden run of `challenge.py`:

- `p`: the prime modulus;
- `base`: the pair representing `g`;
- `public`: the pair representing `h`;
- `ciphertext`: the list of encrypted blocks;
- `length`: the number of bytes in each block before conversion to an integer.

Recover each block and join them in the order shown in `output.txt`.

Flag format: `GCTF26{...}`
