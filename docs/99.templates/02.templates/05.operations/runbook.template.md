---
title: "{{TITLE}}"
version: "0.1.0"
type: "operation/runbook"
status: "draft"
owner: "{{OWNER}}"
updated: "{{UPDATED}}"
layer: "operations"
artifact_id: "{{ARTIFACT_ID}}"
scope: {"subject": "{{SCOPE_SUBJECT}}", "layer": "product"}
---
# {{TITLE}}

<!-- 작성 안내: 운영 목적·전제·권한; 실행 순서; 성공·중단 조건; 복구·정리의 의미를 아래 절에 적습니다. 해당하지 않는 선택 절은 뺍니다. 확인하지 않은 값을 사실로 쓰지 않습니다. 구현, 검증, 사용자 인수를 구분하고, 다른 문서가 소유한 승인이나 인수를 복제하지 않으며, 외부 출처나 링크를 권한으로 삼지 않습니다. 목적과 책임(등록부): Run or recover one operational procedure safely when its trigger occurs. Owns the trigger, preconditions, steps, validation, rollback and escalation of one procedure. -->

## Trigger and Scope

<!-- 작성 안내: 언제 누가 사용할지. 다른 문서의 실행상태·승인을 복제하거나 미관측 동작을 완료로 서술하지 않음. 실행 승인과 절차 안내를 혼동하거나 비밀값을 저장하지 않는다. -->

### Trigger

<!-- 작성 안내: 언제 누가 사용할지 중 Trigger에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

### Targets

<!-- 작성 안내: 언제 누가 사용할지 중 Targets에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

## Preflight

<!-- 작성 안내: 대상·권한·상태·비밀취급. 다른 문서의 실행상태·승인을 복제하거나 미관측 동작을 완료로 서술하지 않음. 실행 승인과 절차 안내를 혼동하거나 비밀값을 저장하지 않는다. -->

### Authority

<!-- 작성 안내: 대상·권한·상태·비밀취급 중 Authority에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

### Environment

<!-- 작성 안내: 대상·권한·상태·비밀취급 중 Environment에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

## Procedure

<!-- 작성 안내: 정상·오류·취소·선택자원. 다른 문서의 실행상태·승인을 복제하거나 미관측 동작을 완료로 서술하지 않음. 실행 승인과 절차 안내를 혼동하거나 비밀값을 저장하지 않는다. -->

### Steps

<!-- 작성 안내: 정상·오류·취소·선택자원 중 Steps에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

| Step | Action | Expected Result | On Failure |
| --- | --- | --- | --- |

### Stop Conditions

<!-- 작성 안내: 정상·오류·취소·선택자원 중 Stop Conditions에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

## Verification

<!-- 작성 안내: 실제 관측·미실행 구분. 다른 문서의 실행상태·승인을 복제하거나 미관측 동작을 완료로 서술하지 않음. 실행 승인과 절차 안내를 혼동하거나 비밀값을 저장하지 않는다. -->

### Expected Results

<!-- 작성 안내: 실제 관측·미실행 구분 중 Expected Results에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

### Unverified Conditions

<!-- 작성 안내: 실제 관측·미실행 구분 중 Unverified Conditions에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

## Escalation

<!-- 작성 안내: 실패·영향확대·정리. 다른 문서의 실행상태·승인을 복제하거나 미관측 동작을 완료로 서술하지 않음. 실행 승인과 절차 안내를 혼동하거나 비밀값을 저장하지 않는다. -->

### Next Owner

<!-- 작성 안내: 실패·영향확대·정리 중 Next Owner에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->

### Recovery or Forward Repair

<!-- 작성 안내: 실패·영향확대·정리 중 Recovery or Forward Repair에 해당하는 사실·규칙만 기록. 내용이 없으면 이유와 후속 조건을 적고 N/A 한 단어로 채우지 않습니다. -->
