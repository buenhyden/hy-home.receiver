---
title: "{{TITLE}}"
version: "0.1.0"
type: "sdlc/requirement"
status: "draft"
owner: "{{OWNER}}"
updated: "{{UPDATED}}"
layer: "requirements"
artifact_id: "{{ARTIFACT_ID}}"
scope: {"subject": "{{SCOPE_SUBJECT}}", "layer": "product"}
---
# {{TITLE}}

<!-- 작성 안내: 현행 제품 목표, 요구사항, 제약과 인수 기준을 그 효력과 함께 적습니다. 안정된 요구사항 ID, 그 조건과 인수, 설계와 검증으로의 추적을 소유합니다. 해당하지 않는 선택 절은 뺍니다. 확인하지 않은 값을 사실로 쓰지 않습니다. 구현, 검증, 사용자 인수를 구분하고, 다른 문서가 소유한 승인이나 인수를 복제하지 않으며, 외부 출처나 링크를 권한으로 삼지 않습니다. -->

## Overview

<!-- 작성 안내: 요구사항의 목적과 이해관계자를 적습니다. 구현 세부나 Task 상태를 떠맡지 않습니다. -->

### Problem and Outcome

<!-- 작성 안내: 해결할 문제와 측정할 수 있는 기대 성과를, 사실과 가정을 구분해 적습니다. 해당하는 것이 없으면 이유와 무엇이 바뀌면 달라지는지를 적고, 이유 없는 N/A는 쓰지 않습니다. -->

### Stakeholders

<!-- 작성 안내: 누가 이 요구사항을 쓰고, 검토하고, 인수하는지 적습니다. 해당하는 것이 없으면 이유와 무엇이 바뀌면 달라지는지를 적고, 이유 없는 N/A는 쓰지 않습니다. -->

## Scope

<!-- 작성 안내: 요구사항이 어디에 적용되는지 적습니다. -->

### In Scope

<!-- 작성 안내: 이 요구사항이 적용되는 사용자, 상황과 범위를 적습니다. 해당하는 것이 없으면 이유와 무엇이 바뀌면 달라지는지를 적고, 이유 없는 N/A는 쓰지 않습니다. -->

### Constraints and Exclusions

<!-- 작성 안내: 제약, 가정과 목표가 아닌 것을 적습니다. 해당하는 것이 없으면 이유와 무엇이 바뀌면 달라지는지를 적고, 이유 없는 N/A는 쓰지 않습니다. -->

<!-- 작성 안내: 해석이 필요한 문장에는 질문, 결정하는 소유자와 결정이나 대기 상태를 기록합니다. 소유자가 결정할 때까지 그 요구사항에 대한 Spec을 시작하지 않습니다. -->

## Requirements

<!-- 작성 안내: 현재 효력이 있는 기능 요구사항과 품질 요구사항을 인수 조건과 함께 적습니다. -->

### Functional Requirements

<!-- 작성 안내: 요구사항마다 안정된 ID로 문장, 근거, 인수와 우선순위(must, should 또는 could)를 적습니다. 그다음 요구사항 ID마다 구현과 독립된 관측 가능한 통과·실패 조건, 인수를 판정하는 방법, 필요한 증거와 판정하는 사람을 적습니다. 해당하는 것이 없으면 이유와 무엇이 바뀌면 달라지는지를 적고, 이유 없는 N/A는 쓰지 않습니다. -->

| Requirement ID | Statement | Rationale | Acceptance | Priority |
| --- | --- | --- | --- | --- |
| REQ-####-FR-#### | {{OBSERVABLE_PRODUCT_BEHAVIOR}} | {{PROBLEM_EVIDENCE}} | AC-001 | must |

| ID | Given | When | Then | Requirement |
| --- | --- | --- | --- | --- |
| AC-001 | {{PRECONDITION}} | {{ACTION}} | {{OBSERVABLE_RESULT}} | REQ-####-FR-#### |

#### Interface References

<!-- 작성 안내: 인터페이스가 필요한 FR이나 NFR에만 행을 더합니다. interface_refs는 인터페이스 표면을 가리키며 새 IF 요구사항을 발급하지 않습니다. Legacy reference는 같은 요구사항 패키지의 IF 참조이거나 None입니다. -->

| Requirement ID | interface_refs | Interface contract | Legacy reference |
| --- | --- | --- | --- |
| REQ-####-FR-#### | {{INTERFACE_REF}} | {{INTERFACE_REQUIREMENT}} | None |

### Quality Requirements

<!-- 작성 안내: 품질 특성, 측정 환경과 목표 또는 아직 정하지 않은 값을 적습니다. 품질 속성과 사용 시나리오, 지표, 단위와 승인된 목표의 이름을 밝히거나, 기준선을 측정하지 않았다고 기록합니다. 정적 검사는 결코 실제 운영의 목표를 입증하지 않습니다. 해당하는 것이 없으면 이유와 무엇이 바뀌면 달라지는지를 적고, 이유 없는 N/A는 쓰지 않습니다. -->

<!-- 조건부 표: 품질 요구사항이 적용될 때만 둡니다. -->

| Requirement ID | Attribute | Measure | Unit | Environment | Criterion |
| --- | --- | --- | --- | --- | --- |
| REQ-####-NFR-#### | {{QUALITY_CONSTRAINT}} | {{INSTRUMENT_OR_REVIEW}} | {{UNIT}} | {{MEASUREMENT_ENVIRONMENT}} | {{APPROVED_TARGET}} |

## Traceability

<!-- 작성 안내: 설계와 검증으로 이어지는 근거를 적습니다. 실행 상태를 결코 복사하지 않습니다. -->

### Sources

<!-- 작성 안내: 사용자의 원래 발언과 규범이 되는 원본을 그 효력과 함께 적습니다. 해당하는 것이 없으면 이유와 무엇이 바뀌면 달라지는지를 적고, 이유 없는 N/A는 쓰지 않습니다. -->

### Verification Links

<!-- 작성 안내: Architecture Description의 Requirement Disposition 행마다 한 행을 둡니다. 도출된 아키텍처 소유자와, 검증하는 검사나 코드 경로 같은 현재 구현 증거를 적습니다. Task 영수증이나 Git 이력은 결코 지속되는 요구사항의 유일한 근거가 아닙니다. 살아 있는 Spec 소비자는 여기에 쓰지 않습니다. dev 전용 소유자 도출이 소유자 열을 도출하고, dev 전용 관계 검사가 요구사항마다 살아 있는 Spec 소비자를 도출합니다. 해당하는 것이 없으면 이유와 무엇이 바뀌면 달라지는지를 적고, 이유 없는 N/A는 쓰지 않습니다. -->
