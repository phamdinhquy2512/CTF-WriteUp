# picoCTF 2022 - NSA Backdoor Write-up

| Metadata | Details |
| :--- | :--- |
| **Competition** | picoCTF 2022 |
| **Challenge** | NSA Backdoor |
| **Category** | Cryptography (Advanced) |
| **Difficulty** | Hard |
| **Author** | Joshua Inscoe |
| **Files Provided** | `gen.py`, `output.txt` |

---

## I. Overview & Challenge Description

The challenge provides an implementation of a Diffie-Hellman key exchange system with a subtle backdoor embedded in the parameter generation logic.
![Challeng Overview](./figures/overview.png)

* **Hint**: Reference to David Wong's whitepaper: *"How to Backdoor Diffie-Hellman"*.
* **Goal**: Recover the hidden secret `FLAG` given the public modulus $n$ and the ciphertext $c = 3^{\text{FLAG}} \pmod n$.

---
## II. Background - What is Diffie-Hellman

* **Key Exchange Protocol**: Diffie-Hellman is a key exchange protocol designed to generate a secret shared key over an insecure channel.
* **Security Principle**: An attacker cannot calculate the shared key even if they observe all the data exchanged over the wire.
* **Core Hardness**: Security is based on the difficulty of the **Discrete Logarithm Problem (DLP)**:
  $$\text{Given } A = g^a \pmod n, \text{ find } a$$
* **DLP Condition**: This equation is very hard or impossible to solve for $a$ if the value of $n$ is **STRONG** enough.

<p align="center">
  <img src="./figures/diffie_hellman_definition.png" width="550px" alt="Diffie-Hellman Key Exchange Flow">
  <figcaption><em>Diffie Hellman Definition</em></figcaption>
</p>

A simple demo of the Diffie-Hellman algorithm is provided in diffie_hellman_example.py

## III. Vulnerability Analysis - Backdoor in DH Algorithms

As described above, the security of the standard Diffie-Hellman protocol relies on the hardness of the **Discrete Logarithm Problem (DLP)** ($n$ needs to be **STRONG** enough). From these, a vulnerability backdoor can be created if $n$ is **WEAK**.

Specifically, let $n = p \times q$, where $p - 1$ and $q - 1$ are **B-smooth**.

* **B-smooth** refers to an integer whose prime factors are all less than or equal to the value **B**.
* *Example:* $30 = 2 \times 3 \times 5 \Rightarrow$ all prime factors $\le 5 \Rightarrow 30$ is 5-smooth.

The value of $a$ can be recovered using the **Pohlig–Hellman algorithm** and the **Chinese Remainder Theorem (CRT)**.

<p align="center">
  <img src="./figures/backdoor_in_DH.png" width="550px" alt="Backdoor in DH">
  <figcaption><em>NCC Group Whitepaper - 
How to Backdoor Diffie-Hellman</em></figcaption>
</p>

In this challenge, $n = p \times q$ in `gen.py` is generated such that:

* Both $p - 1$ and $q - 1$ are composed of very small prime factors (**$B$-smooth numbers**).
* When $p - 1$ is $B$-smooth, the discrete logarithm modulo $p$ can be efficiently solved using the **Pohlig-Hellman algorithm**.
* Since $n = p \times q$ has smooth components, $n$ can first be factored using **Pollard's $p - 1$ algorithm**.

<p align="center">
  <img src="./figures/backdoor.png" width="550px" alt="Diffie-Hellman Key Exchange Flow">
  <figcaption><em>Backdoor in gen.py</em></figcaption>
</p>

---

## IV. Exploitation Strategy

The solution consists of three main steps:

1. **Factorization via Pollard's $p-1$**: Extract the prime factors $p$ and $q$ from $n$.
2. **Discrete Logarithm via Pohlig-Hellman**: Solve for:
   $$m_1 \equiv \text{FLAG} \pmod{p-1} \quad \text{where } c \equiv 3^{m_1} \pmod p$$
   $$m_2 \equiv \text{FLAG} \pmod{q-1} \quad \text{where } c \equiv 3^{m_2} \pmod q$$
   using SageMath's `discrete_log`.
3. **Chinese Remainder Theorem (CRT)**: Reconstruct the global secret $\text{FLAG}$ by combining $m_1$ and $m_2$ modulo $\text{lcm}(p-1, q-1)$ using `crt([m1, m2], [p-1, q-1])`.

---

## V. Solve Scripts

### Step 1: Factorization (`solve.py`)

```python
import primefac

# Values extracted from output.txt
n = 0x98a3425eee4016a2592706867127e6c52ab2cf8077806f... # Full hex from output.txt

# Factor n using Pollard's p - 1 algorithm
q = primefac.pollard_pm1(n)
p = n // q

print(f"p = {p}")
print(f"q = {q}")
```
### Step 2 & 3: Applying the Pohlig-Hellman algorithm & CRT to solve Discrete logarithm problem

Access SageMathCell Website, enter the code:
```python

# Define 3 as an element in the multiplicative group modulo p
p =
117635180960139721127318189832610714114593440637486
q = 163800729847029979711295941089800020300275211671
#  q & p values extracted from Step 1

c = 0x8788542cefd7490c9282c06b8d24280d56c6706b996bdf
# Full hex from output.txt

# Make sure g^m is 3^m (mod p)
g1 = Mod(3,p)
g2 = Mod(3,q)

# find m so that c mod p ≡ 3^m  (mod p)
m1=discrete_log(c,g1) 
m2=discrete_log(c,g2)


# Combine the two modular results using the Chinese Remainder Theorem (CRT) to find FLAG
FLAG = crt([m1, m2], [p - 1, q - 1])

print(hex(FLAG))
