# Pull Request

<!-- The title follows `.cz.toml` (`feat:`, `fix:`, `docs:` …). 제목은 Conventional Commits 형식입니다. -->

## Summary

- **Spec Package (Spec 패키지):** [Link to `docs/03.specs/####-*/spec.md`, or N/A with the reason]
- **Issue (optional when known/available / 이슈, 확인 가능한 경우):** Resolves #

[What changes and why / 무엇이 왜 바뀌는지]

## Risk and Rollback

- **Review Risk (`docs/00.workspace/04.quality/0004-independent-review.md`):** [low / medium / high]
- **Breaking change (호환성 변경):** [none, or the migration path / 없음 또는 이전 방법]
- **Rollback (되돌리기):** [How to undo it / 되돌리는 방법]

## Validation Evidence

[Command, result, and where it ran: local, hosted run or repository setting. Name each check that did not run. / 명령, 결과, 실행한 곳. 돌리지 않은 검사도 적습니다.]

For an active implementation stack, add the declared coverage threshold and the observed result; otherwise N/A. (활성 구현 스택은 커버리지 기준과 실측 결과를, 그 밖에는 N/A를 적습니다.)

## Review and Acceptance

<!-- Hooks and CI own format, lint, secrets and workflow security. Review meaning, authority, failure paths and compatibility. 훅과 CI가 형식을 맡으므로 의미, 권한, 실패 경로, 호환성을 봅니다. -->

- [ ] The review its Review Risk requires is recorded in the owning Task, or here when the change has none, with its findings and verdict. (Review Risk가 요구하는 검토와 판정을 Task에, Task가 없으면 여기에 기록함)
- [ ] The human integration authorization is named here: the user's instruction for this pull request or a standing delegation (`docs/00.workspace/03.process/0006-git-workflow.md` section 3). An agent's review is not that authorization. With more than one maintainer, also an approving review by a person other than the author. (통합을 승인한 사용자의 지시나 위임을 적음. 에이전트의 검토는 승인이 아님. 유지 관리자가 둘 이상이면 작성자가 아닌 사람의 승인 리뷰도 필요함)
- [ ] Documents that describe the changed behavior are updated. (바뀐 동작을 설명하는 문서를 고침)
