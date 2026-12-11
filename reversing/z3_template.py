#!/usr/bin/env python3
"""z3 템플릿 — ./ctf rev --cmd "python3 reversing/z3_template.py"

CTF 에서 z3 가 쓰이는 두 가지 전형:
  1) 검사 함수가 바이트 단위 bitvector 연산으로 조건을 걸 때 → 제약으로 옮겨서 해 구하기
  2) 여러 입력/출력 쌍이 있을 때 → 미지수(키, 상수)를 세우고 동시에 만족시키기

아래 self-test 는 1) 의 축소판입니다.
  target[i] = (flag[i] * 7 + 13) ^ 0x5a   (i = 0..15)
  target   = 위 결과
풀이: 각 바이트를 BitVec8 로 두고 target 과 같다고 걸면 끝.

실전에서는 CHECK 함수의 연산을 그대로 옮기고,
마지막에 solver.check() == sat 인지 확인한 뒤 model 을 바이트로 꺼내면 됩니다.
"""
from z3 import BitVec, BitVecVal, Solver, sat

FLAG_LEN = 16


def solve_bytes(target: bytes) -> bytes:
    """target[i] = (flag[i] * 7 + 13) ^ 0x5a 를 만족하는 flag 복원."""
    xs = [BitVec(f"b{i}", 8) for i in range(len(target))]
    s = Solver()
    for x, t in zip(xs, target):
        s.add((x * BitVecVal(7, 8) + BitVecVal(13, 8)) ^ BitVecVal(0x5A, 8) == BitVecVal(t, 8))
    if s.check() != sat:
        raise SystemExit("unsat — 제약을 다시 확인하세요")
    m = s.model()
    return bytes(m.eval(x, model_completion=True).as_long() for x in xs)


def main() -> None:
    flag = b"LISATHON{z3_ok}"[:FLAG_LEN].ljust(FLAG_LEN, b"\x00")
    target = bytes(((c * 7 + 13) & 0xFF) ^ 0x5A for c in flag)

    out = solve_bytes(target)
    print("target :", target.hex())
    print("flag   :", out)
    assert out == flag, f"복원 실패: {out!r} != {flag!r}"
    print("ok — reversing/z3_template.py")


if __name__ == "__main__":
    main()
