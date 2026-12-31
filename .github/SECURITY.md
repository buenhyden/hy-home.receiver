# Security Policy


## Supported Versions

보안 수정을 지원하는 현재 브랜치 정책을 정의합니다.

| Branch / 브랜치 | Purpose / 목적 | Supported / 지원 여부 |
| :--- | :--- | :--- |
| main | Production release line / 프로덕션 릴리스 라인 | Yes (예) |

Security fixes must arrive through reviewed pull requests. Direct pushes to
`main` are prohibited by repository governance.

## Reporting a Vulnerability

Do not open a public issue for a security vulnerability. / 보안 취약점은 공개 이슈로 생성하지 마십시오.

1. Report privately through GitHub private vulnerability reporting:
   `https://github.com/buenhyden/hy-home.receiver/security/advisories/new`. A repository
   owner or admin enables it in the repository settings (Advanced Security,
   Private vulnerability reporting); until then that page accepts no report.
2. Include reproduction steps, impact and the affected files.
3. Where possible, include a proof of concept and a proposed mitigation.

### Response Targets

- 초기 분류 확인: 영업일 기준 2일 이내
- 심각도 평가: 영업일 기준 5일 이내
- 수정 계획 공유: 검증 완료 후 공유

## Disclosure Process

1. 보고서 검증 및 심각도 할당.
2. 비공개 브랜치/저장소에서 수정 사항 준비.
3. 패치 릴리스 및 관련 문서 업데이트.
4. 수정 사항 적용 후 공식 보안 권고(Advisory) 게시.

## Secret Exposure Response

저장소 내 토큰·API 키·비밀번호가 커밋 이력에 발견된 경우:

1. **즉시 revoke**: 노출된 자격증명을 다른 조치보다 먼저 무효화합니다.
2. **Rotate**: 최소 권한으로 새 자격증명을 발급합니다.
3. **이력 재작성 검토(소유자 전담)**: 에이전트는 Git 이력을 재작성하거나 강제 푸시하지 않습니다. 이력 재작성이나 파괴적 정리가 필요하면 저장소 소유자가 `docs/00.workspace/03.process/0007-github-repository-governance.md` §4의 조건(대상 ref, 위험, 롤백, 조율 계획과 별도 명시 승인)에 따라 직접 결정하고 수행합니다.
4. **감사**: 노출 기간 동안 해당 자격증명이 무단 사용되었는지 감사 로그를 확인합니다.
5. **문서화**: `docs/05.operations/04.incidents/` 에 인시던트 기록을 남깁니다.

자세한 내용: `docs/00.workspace/03.process/0007-github-repository-governance.md` §4
