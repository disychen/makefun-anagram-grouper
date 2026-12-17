"""Fastest anagram grouper.

Reads the only file in the input directory (MAKEFUN_INPUT_DIR, else /input),
groups its whitespace-separated words by anagram equivalence under Unicode
case folding, and writes one group per line to the matching .out file in the
output directory (MAKEFUN_OUTPUT_DIR, else /output).

Key idea: assign a distinct prime to every folded character (upper- and
lower-case ASCII share a prime, the most frequent letters get the smallest
primes).  The product of a word's primes is an exact anagram invariant by
unique prime factorisation: two words are anagrams iff their products are
equal.  math.prod over map(table.__getitem__, word) computes it entirely in
C loops, with no lower-casing pass.  Non-ASCII words are decoded and
casefolded (so ß -> ss, ﬁ -> fi, Kelvin sign -> k, ...); folded ASCII
characters keep their table primes and each new non-ASCII character is
assigned the next unused prime, so all words share one key space.  Very
long words use a Counter key instead, where a prime product would grow
into a multi-thousand-bit integer.

An exact-word cache maps a word already seen to its group list.  It is a
large win when many words repeat and a loss when almost none do, so after
20,000 cache misses with too few hits it is dropped for the rest of the run.
"""

import os
from math import prod

# Prime per byte value; A-Z share the prime of a-z.  Frequent letters first.
TABLE = (
    347, 349, 353, 359, 367, 373, 379, 383, 389, 397, 401, 409, 419, 421,
    431, 433, 439, 443, 449, 457, 461, 463, 467, 479, 487, 491, 499, 503,
    509, 521, 523, 541, 547, 173, 331, 233, 239, 241, 257, 167, 193, 197,
    263, 269, 163, 179, 157, 191, 103, 107, 109, 113, 127, 131, 137, 139,
    149, 151, 277, 281, 283, 271, 293, 307, 229, 5, 71, 41, 31, 2, 47, 73,
    23, 11, 89, 79, 29, 43, 13, 7, 61, 83, 19, 17, 3, 37, 67, 53, 97, 59,
    101, 199, 337, 211, 251, 181, 317, 5, 71, 41, 31, 2, 47, 73, 23, 11,
    89, 79, 29, 43, 13, 7, 61, 83, 19, 17, 3, 37, 67, 53, 97, 59, 101,
    223, 311, 227, 313, 557, 563, 569, 571, 577, 587, 593, 599, 601, 607,
    613, 617, 619, 631, 641, 643, 647, 653, 659, 661, 673, 677, 683, 691,
    701, 709, 719, 727, 733, 739, 743, 751, 757, 761, 769, 773, 787, 797,
    809, 811, 821, 823, 827, 829, 839, 853, 857, 859, 863, 877, 881, 883,
    887, 907, 911, 919, 929, 937, 941, 947, 953, 967, 971, 977, 983, 991,
    997, 1009, 1013, 1019, 1021, 1031, 1033, 1039, 1049, 1051, 1061, 1063,
    1069, 1087, 1091, 1093, 1097, 1103, 1109, 1117, 1123, 1129, 1151,
    1153, 1163, 1171, 1181, 1187, 1193, 1201, 1213, 1217, 1223, 1229,
    1231, 1237, 1249, 1259, 1277, 1279, 1283, 1289, 1291, 1297, 1301,
    1303, 1307, 1319, 1321, 1327, 1361, 1367, 1373, 1381, 1399, 1409,
    1423, 1427, 1429, 1433, 1439, 1447, 1451,
)
LOWER = bytes.maketrans(
    b"ABCDEFGHIJKLMNOPQRSTUVWXYZ", b"abcdefghijklmnopqrstuvwxyz"
)
LONG = 256  # folded length above which a Counter key beats a prime product


def _next_prime(candidate):
    candidate += 2
    while True:
        divisor = 3
        while divisor * divisor <= candidate and candidate % divisor:
            divisor += 2
        if divisor * divisor > candidate:
            return candidate
        candidate += 2


def main():
    env = os.environ
    in_dir = env.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = env.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(in_dir + "/" + name, "rb") as handle:
        data = handle.read()
    words = data.split()
    groups = {}
    cache = {}
    table_get = TABLE.__getitem__
    groups_get = groups.get
    cache_get = cache.get
    hits = 0
    misses = 0
    stream = iter(words)

    if data.isascii():
        # Pure-ASCII fast path: the prime table already folds case.
        for word in stream:
            group = cache_get(word)
            if group is not None:
                group.append(word)
                hits += 1
                continue
            misses += 1
            if len(word) > LONG:
                from collections import Counter

                key = frozenset(
                    Counter(word.translate(LOWER).decode()).items()
                )
            else:
                key = prod(map(table_get, word))
            group = groups_get(key)
            if group is None:
                group = groups[key] = [word]
            else:
                group.append(word)
            cache[word] = group
            if misses == 20000 and hits < 6000:
                break
        else:
            stream = ()
        # Cache dropped (or never useful): finish without it.
        for word in stream:
            if len(word) > LONG:
                from collections import Counter

                key = frozenset(
                    Counter(word.translate(LOWER).decode()).items()
                )
            else:
                key = prod(map(table_get, word))
            group = groups_get(key)
            if group is None:
                groups[key] = [word]
            else:
                group.append(word)
    else:
        # Mixed path: ASCII words use the table; other words are decoded
        # and casefolded, with a prime assigned per folded character.
        char_prime = {chr(c): TABLE[c] for c in range(33, 127)}
        char_get = char_prime.__getitem__
        prime = 337  # largest prime used by a folded ASCII character
        for word in stream:
            group = cache_get(word)
            if group is not None:
                group.append(word)
                hits += 1
                continue
            misses += 1
            if word.isascii():
                if len(word) > LONG:
                    from collections import Counter

                    key = frozenset(
                        Counter(word.translate(LOWER).decode()).items()
                    )
                else:
                    key = prod(map(table_get, word))
            else:
                folded = word.decode().casefold()
                if len(folded) > LONG:
                    from collections import Counter

                    key = frozenset(Counter(folded).items())
                else:
                    try:
                        key = prod(map(char_get, folded))
                    except KeyError:
                        for char in folded:
                            if char not in char_prime:
                                prime = _next_prime(prime)
                                char_prime[char] = prime
                        key = prod(map(char_get, folded))
            group = groups_get(key)
            if group is None:
                group = groups[key] = [word]
            else:
                group.append(word)
            cache[word] = group
            if misses == 20000 and hits < 3000:
                break
        else:
            stream = ()
        for word in stream:
            if word.isascii():
                if len(word) > LONG:
                    from collections import Counter

                    key = frozenset(
                        Counter(word.translate(LOWER).decode()).items()
                    )
                else:
                    key = prod(map(table_get, word))
            else:
                folded = word.decode().casefold()
                if len(folded) > LONG:
                    from collections import Counter

                    key = frozenset(Counter(folded).items())
                else:
                    try:
                        key = prod(map(char_get, folded))
                    except KeyError:
                        for char in folded:
                            if char not in char_prime:
                                prime = _next_prime(prime)
                                char_prime[char] = prime
                        key = prod(map(char_get, folded))
            group = groups_get(key)
            if group is None:
                groups[key] = [word]
            else:
                group.append(word)

    if groups:
        answer = b"\n".join(map(b" ".join, groups.values())) + b"\n"
    else:
        answer = b""
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(out_dir + "/" + out_name, "wb") as handle:
        handle.write(answer)


main()
