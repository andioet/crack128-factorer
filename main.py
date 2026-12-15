"""Factor up to 128 integers below 2^62 into sorted prime factors.

Strategy, cheapest test first:
  1. One gcd against the primorial of the primes up to 47 strips every
     small factor at once (most random numbers have one).
  2. A deterministic Miller-Rabin test for n < 2^64 (the seven bases
     2, 325, 9375, 28178, 450775, 9780504, 1795265022 decide every
     64-bit integer) settles primes without any searching.
  3. A perfect-square check handles prime squares directly.
  4. Pollard's rho with Brent's cycle search and a gcd batched every
     256 steps splits what is left; each part is re-tested from step 2.

Reads the single case file in $MAKEFUN_INPUT_DIR (default /input) and
writes the matching .out file in $MAKEFUN_OUTPUT_DIR (default /output).
With no input directory present it falls back to stdin/stdout so the
listing's sample check works locally.
"""

import os
import sys
from math import gcd, isqrt

SMALL_PRIMES = (
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47,
)
PRIMORIAL = 1
for _p in SMALL_PRIMES:
    PRIMORIAL *= _p

# Deterministic for every n < 2^64.
MR_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
# The bases 2, 7, 61 alone decide every n below this bound.
MR_SMALL_LIMIT = 4759123141
MR_SMALL_BASES = (2, 7, 61)


def is_prime(n):
    """Deterministic Miller-Rabin for n < 2^64; n is odd, > 47, and has
    no prime factor up to 47."""
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    bases = MR_SMALL_BASES if n < MR_SMALL_LIMIT else MR_BASES
    for a in bases:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def rho(n):
    """Return a nontrivial factor of composite n (Brent's variant)."""
    c = 1
    while True:
        y = 2
        r = 1
        q = 1
        g = 1
        x = ys = 0
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                step = r - k
                if step > 256:
                    step = 256
                for _ in range(step):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += step
            r <<= 1
        if g == n:
            # The batch caught both factors; replay it one step at a time.
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1


def factor(n, out):
    """Append the prime factors of n (with multiplicity) to out."""
    stack = [n]
    while stack:
        n = stack.pop()
        if n == 1:
            continue
        if gcd(n, PRIMORIAL) > 1:
            for p in SMALL_PRIMES:
                while n % p == 0:
                    out.append(p)
                    n //= p
                if n == 1:
                    break
            if n == 1:
                continue
        if is_prime(n):
            out.append(n)
            continue
        r = isqrt(n)
        if r * r == n:
            stack.append(r)
            stack.append(r)
            continue
        d = rho(n)
        stack.append(d)
        stack.append(n // d)


def solve(data):
    nums = data.split()
    if not nums:
        return b""
    count = int(nums[0])
    cache = {}
    lines = []
    for tok in nums[1:1 + count]:
        line = cache.get(tok)
        if line is None:
            factors = []
            factor(int(tok), factors)
            factors.sort()
            line = " ".join(map(str, factors))
            cache[tok] = line
        lines.append(line)
    return ("\n".join(lines) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = [name for name in os.listdir(in_dir) if name.endswith(".in")]
    except OSError:
        names = []
    if not names:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))
        return
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
        fh.write(solve(data))


if __name__ == "__main__":
    main()
