# Pull Request (`feature/* -> main`, GitHub Flow)

> **Git Strategy:** `github-flow` — PR 제목은 반드시 **Conventional Commits** 형식(`feat:`, `fix:`, `docs:`, `ci:` 등)을 따릅니다.
> 이 저장소는 **GitHub Flow**를 사용합니다. `main` 병합이 곧 배포 후보가 되므로 기능·설계 리뷰와 운영 준비도(모니터링·롤백·호환성)를 함께 검토합니다.

## Related Spec / Issue

- **Spec Package:** [Link to `docs/03.specs/####-*/spec.md` or N/A]
- **Issue (optional when known/available / 이슈, 확인 가능한 경우):** Resolves #

## Summary

- What & Why:

## Validation Evidence

실행한 명령어와 결과를 기재하세요 (로컬 검증과 CI 실행 결과를 구분).

```bash
# python scripts/project/checks.py run --stage pr
```

## Risk & Rollback

- **Review Risk (`0004-independent-review.md` R2):** [low / medium / high]
- **Rollback Plan:**

## Review Checklist

> 자동으로 도는 검사는 `CONTRIBUTING.md`의 Code Review Guidelines에 있습니다. PR 크기는 `<= 300줄`을 권장합니다. 리뷰어는 **설계·권한 경계·도메인 로직·보안·롤백 안전성**에 집중합니다.

- [ ] **Production Readiness:** `main` 병합 후 즉시 배포 가능하며 롤백·모니터링·하위 호환성 영향을 점검함
- [ ] **Focused Scope:** `<= 300줄` 권장 단위로 변경을 유지함
- [ ] **Reviewer Semantic Focus:** 엣지케이스·실패 경로·권한/신뢰 경계·하위 호환성을 실제 diff 기준으로 점검함
- [ ] **Conditional Test Coverage:** For an active implementation stack, add the declared coverage threshold and the observed result; otherwise N/A.
- [ ] **Integration Authorization:** The human integration authorization is named here: the user's instruction for this pull request or a standing delegation. An agent's review is not that authorization. With more than one maintainer, also an approving review by a person other than the author. (통합을 승인한 사용자의 지시나 위임을 적음. 에이전트의 검토는 승인이 아님. 유지 관리자가 둘 이상이면 작성자가 아닌 사람의 승인 리뷰도 필요함)
