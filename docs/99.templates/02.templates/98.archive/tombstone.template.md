---
title: "{{TITLE}}"
version: "0.1.0"
type: "archive/tombstone"
status: "sealed"
owner: "{{OWNER}}"
updated: "{{UPDATED}}"
layer: "archive"
artifact_id: "{{ARTIFACT_ID}}"
superseded_by: ["none"]
scope: {"subject": "{{SCOPE_SUBJECT}}", "layer": "reference"}
lifecycle: "deprecated"
archived_at: "{{UPDATED}}"
archive_reason: "{{REASON}}"
---
# {{TITLE}}

<!-- 작성 안내: 자료 출처와 획득 범위; 형식·필드 의미; 품질·유효성·제약; 소비자와 사용 방법의 의미를 아래 절에 적습니다. 해당하지 않는 선택 절은 뺍니다. 확인하지 않은 값을 사실로 쓰지 않습니다. 구현, 검증, 사용자 인수를 구분하고, 다른 문서가 소유한 승인이나 인수를 복제하지 않으며, 외부 출처나 링크를 권한으로 삼지 않습니다. 목적과 책임(등록부): Record the disposition of a removed governed document. Owns the removal record; the removed body is not restored or restated. -->

<!-- 작성 안내: Instantiate only when a stable external route has a proven continuing need. Replace every placeholder and remove every authoring comment. -->

## Disposition

<!-- 작성 안내: Name the retired route, the current route or its absence, and the reason. A Tombstone names a route, not a body; carry no original payload, redirect, compatibility copy, provenance envelope, or normative rule. Former-body provenance is recovered from Git history. -->

- Retired route: `{{RETIRED_ROUTE}}`
- Current route: `{{CURRENT_ROUTE_OR_NONE}}`
- Reason: {{REASON}}
