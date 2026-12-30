---
title: "{{TITLE}}"
version: "0.1.0"
type: "reference/audit"
status: "draft"
owner: "{{OWNER}}"
updated: "{{UPDATED}}"
layer: "references"
artifact_id: "{{ARTIFACT_ID}}"
scope: {"subject": "{{SCOPE_SUBJECT}}", "layer": "reference"}
---
# {{TITLE}}

<!-- 작성 안내: 판정 대상과 기준; 증거 수준·조사 범위; 발견·유지·미관측; 개선·검증·인수 경계의 의미를 아래 절에 적습니다. 해당하지 않는 선택 절은 뺍니다. 확인하지 않은 값을 사실로 쓰지 않습니다. 구현, 검증, 사용자 인수를 구분하고, 다른 문서가 소유한 승인이나 인수를 복제하지 않으며, 외부 출처나 링크를 권한으로 삼지 않습니다. 목적과 책임(등록부): Record one audit: criteria, observed evidence, findings, remediation and verification state. Owns one audit's evidence and findings; remediation decisions stay with their owners. -->

## Scope

<!-- 작성 안내: The assurance question, the audited subject and what was read. -->

### Subject

<!-- 작성 안내: The assurance question and decision this Audit supports, and the exact surfaces, revision or time boundary and exclusions inspected. If nothing applies, state why and what would change that; never write a bare N/A. -->

{{SUBJECT}}

### Read Coverage

<!-- 작성 안내: The criteria used to judge the subject, who owns each criterion, and what was actually read under each. If nothing applies, state why and what would change that; never write a bare N/A. -->

| Criterion | In-scope surface |
| --- | --- |
| {{CRITERION}} | {{SURFACE}} |

## Findings

<!-- 작성 안내: Each supported conclusion or unresolved gap, judged against its criterion. Do not turn absent evidence into a passing finding. -->

| Finding ID | Requirement | Evidence | Classification | Action | Owner | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| {{FINDING_ID}} | {{CRITERION}} | {{EVIDENCE}} | unverified | {{REMEDIATION}} | {{OWNER}} | {{ACCEPTANCE}} |

### Evidence

<!-- 작성 안내: What was actually inspected, the source and revision, the observation method and a retrievable evidence location; separate observations from interpretation. If nothing applies, state why and what would change that; never write a bare N/A. -->

- {{EVIDENCE}}

### Conflicts and Gaps

<!-- 작성 안내: Conflicts between sources and gaps the evidence leaves open, with their practical severity. If nothing applies, state why and what would change that; never write a bare N/A. -->

- {{GAP}}

## Actions

<!-- 작성 안내: The corrective actions, their owners and the conditions that accept them. -->

### Owners

<!-- 작성 안내: The corrective action and accountable owner for each gap, with its decision date or accepted deferral. If nothing applies, state why and what would change that; never write a bare N/A. -->

{{REMEDIATION}}

### Acceptance Conditions

<!-- 작성 안내: Which criteria have been checked against current evidence, the actual result and its limits, which remain unverified, and links to criteria, source Research, remediation Tasks, prior Audits and verification artifacts. A planned check is not a completed check. If nothing applies, state why and what would change that; never write a bare N/A. -->

{{ACCEPTANCE}}
