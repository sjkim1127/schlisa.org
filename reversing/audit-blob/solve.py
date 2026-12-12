# 진행 중 메모 (완성 안 됨) — README.md 참고
import sys
sys.path.insert(0, "files")
import audit_blob as m

idx_target = m.AML_RULEBOOK.index(m.audit_rule_0422)
hits = [L for L in range(1, 200) if m._select_rule("A" * L) == idx_target]
print("rule 0422 가 선택되는 길이들(mod 12 == 11):", hits)
print("요구 길이(baseline[1])=20, 20 %% 12 =", 20 % 12, "-> 정상 경로로는 도달 불가")
