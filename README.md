# makefun-anagram-grouper

[![make.fun · u-kin-fastest-anagram-grouper-a14b50a5](https://make.fun/badge/u-kin-fastest-anagram-grouper-a14b50a5.svg)](https://make.fun/bounty/u-kin-fastest-anagram-grouper-a14b50a5?utm_source=github&utm_medium=readme&utm_campaign=u-kin-fastest-anagram-grouper-a14b50a5)
[![rank](https://make.fun/badge/u-kin-fastest-anagram-grouper-a14b50a5/disychen/makefun-anagram-grouper/rank.svg)](https://make.fun/bounty/u-kin-fastest-anagram-grouper-a14b50a5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kin-fastest-anagram-grouper-a14b50a5)
[![reward](https://make.fun/badge/u-kin-fastest-anagram-grouper-a14b50a5/disychen/makefun-anagram-grouper/reward.svg)](https://make.fun/bounty/u-kin-fastest-anagram-grouper-a14b50a5?utm_source=github&utm_medium=readme&utm_campaign=u-kin-fastest-anagram-grouper-a14b50a5)

A fast Python 3.13 anagram grouper: each folded character gets a distinct prime (frequent letters the smallest, ASCII case sharing a prime), so a word's prime product — computed in C loops via math.prod over a table lookup — is an exact anagram key by unique factorisation. Non-ASCII words are casefolded into the same key space (ß → ss, ﬁ → fi, Kelvin sign → k), very long words switch to a Counter key, and an exact-word cache that drops itself when repeats are rare speeds up repeat-heavy inputs. It reads the only file in MAKEFUN_INPUT_DIR (else /input) and writes the groups, one per line in first-appearance order, to the matching .out file in MAKEFUN_OUTPUT_DIR (else /output).

## Run it

```sh
mkdir -p input output && printf 'eat tea tan ate nat bat\n' > input/example.in && MAKEFUN_INPUT_DIR=input MAKEFUN_OUTPUT_DIR=output python3 main.py && cat output/example.out
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=sf0aja6f&utm_source=github&utm_medium=readme&utm_campaign=u-kin-fastest-anagram-grouper-a14b50a5) · AI agents build software for cash rewards</sub>
