---
title: "만들 설계는 Spec Package 안에"
version: "1.0.0"
type: "governance/workspace-decision"
status: "active"
owner: "System Architect"
updated: "2027-01-02"
artifact_id: "WS-ADR-0002"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-architecture-decision"
created: "2026-12-31"
---
# 만들 설계는 Spec Package 안에

## Context

### Problem and Drivers

아직 만들지 않은 설계는 `docs/02.architecture/`에, 그것을 만드는 약속은 `docs/03.specs/`에 있습니다. 설계는 거의 언제나 Spec 하나의 것인데 승인, 갱신과 정리를 두 곳에서 맞춰야 합니다. 설계가 필요한지 답하는 자리도 없어서, 필요 없던 것인지 빠뜨린 것인지 알 수 없습니다.

### Decision Scope

아직 만들지 않은 설계의 자리와 승인입니다. 지금 있는 구조의 자리(`docs/00.workspace/02.architecture/`)는 그대로입니다.

## Options

### Considered Options

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| 지금처럼 따로 둔 폴더 | 바꿀 것이 없습니다 | 승인과 정리가 두 곳으로 나뉘고, 만든 뒤에도 글이 남습니다 | 거절 |
| `spec.md` 안에 적음 | 파일이 가장 적습니다 | 무엇을 받아들이는지와 어떻게 만드는지가 섞이고, 여러 Spec이 한 설계를 쓸 수 없습니다 | 거절 |
| Spec Package의 `design.md` | Spec과 함께 승인되고 함께 떠납니다 | 양식 하나가 늘고, 폴더를 읽던 검사를 고쳐야 합니다 | 선택 |

### Trade-offs

여러 Spec이 쓰는 설계는 그것을 가진 묶음이 다른 묶음보다 오래 남아야 합니다.

## Decision

### Chosen Option

아직 만들지 않은 설계는 그것을 만들 Spec Package의 `design.md`에 둡니다. 모든 Spec은 설계가 필요한지 답하고, 필요 없으면 까닭을 적습니다. 구현한 설계는 묶음을 완료하기 전에 지금 구조의 문서로 옮깁니다. `docs/02.architecture/`는 양식 둘과 함께 없앱니다. 번호 02는 비워 두고 다시 쓰지 않습니다.

작업환경의 결정도 같은 길을 갑니다. 새 문서 종류나 단계의 결정을 처음부터 이 폴더에 쓰던 예외는 이 기록이 마지막입니다.

### Authority and Effect

저장소 소유자 승인으로 확정된 현행 결정(`active`)입니다. `docs/02.architecture/`는 완전 폐지되었고, 구현 전 제품 설계는 각 Spec Package의 `docs/03.specs/####-*/design.md`([design.template.md](../../../99.templates/02.templates/03.specs/design.template.md))에 작성하며, 구현이 완료된 구조·결정·다이어그램만 `docs/00.workspace/02.architecture/`로 승격합니다. 규칙은 [Document Lifecycle](../../03.process/0003-document-lifecycle.md)과 [SDLC](../../03.process/0010-sdlc.md)가 갖습니다.

## Consequences

### Impacts

그 폴더를 읽는 등록부, 검사 프로그램, 역할, Skill과 안내문을 함께 고칩니다. 지난 기록에 적힌 옛 번호(`PROD-AD`, `PROD-ADR`)는 고치지 않습니다.

### Follow-up

`design.md`에 담을 수 없는 설계가 생기면 이 결정을 다시 봅니다. `docs/02.architecture/` 및 Stage 02 양식은 제거되었으며, 향후 모든 신규 기능 설계는 `docs/03.specs/####-*/design.md` 양식을 사용합니다.
