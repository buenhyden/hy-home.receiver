---
title: "{{TITLE}}"
version: "0.1.0"
type: "reference/data"
status: "draft"
owner: "{{OWNER}}"
updated: "{{UPDATED}}"
layer: "references"
artifact_id: "{{ARTIFACT_ID}}"
scope: {"subject": "{{SCOPE_SUBJECT}}", "layer": "reference"}
---
# {{TITLE}}

<!-- 작성 안내: 자료 출처와 획득 범위; 형식·필드 의미; 품질·유효성·제약; 소비자와 사용 방법의 의미를 아래 절에 적습니다. 해당하지 않는 선택 절은 뺍니다. 확인하지 않은 값을 사실로 쓰지 않습니다. 구현, 검증, 사용자 인수를 구분하고, 다른 문서가 소유한 승인이나 인수를 복제하지 않으며, 외부 출처나 링크를 권한으로 삼지 않습니다. 목적과 책임(등록부): Record one dataset: scope, provenance, refresh, schema, repository facts and staleness boundaries. Owns one dataset's description; live and private data stay outside the repository. -->

## Purpose

<!-- 작성 안내: The reproducible repository facts this dataset makes available. -->

### Consumers

<!-- 작성 안내: The consumers of this dataset and the decisions they use it for. If nothing applies, state why and what would change that; never write a bare N/A. -->

{{CONSUMER}}

### Boundaries

<!-- 작성 안내: Included repositories, paths, commits, time boundary and exclusions, and links to the generating script, source repository state, consumers and superseded datasets. If nothing applies, state why and what would change that; never write a bare N/A. -->

{{DATASET_SCOPE}}

## Provenance

<!-- 작성 안내: Where each fact comes from and how it is reproduced. -->

### Collection

<!-- 작성 안내: Each source, the collection method, the actual generation command, the event that makes a refresh necessary and the owner who can rerun it. Mark any unverified source explicitly. If nothing applies, state why and what would change that; never write a bare N/A. -->

{{PROVENANCE}}

| Generation command | Refresh trigger | Owner |
| --- | --- | --- |
| {{GENERATION_COMMAND}} | {{REFRESH_TRIGGER}} | {{OWNER}} |

### Versions and Dates

<!-- 작성 안내: The revision or capture time of each source and the date it was read. If nothing applies, state why and what would change that; never write a bare N/A. -->

{{CAPTURED_AT}}

## Interpretation

<!-- 작성 안내: How to read each field and where the facts stop holding. -->

| Field | Type | Unit | Meaning | Limits |
| --- | --- | --- | --- | --- |
| {{FIELD}} | {{FIELD_TYPE}} | {{UNIT}} | {{FIELD_MEANING}} | {{FIELD_LIMITS}} |

### Schema and Units

<!-- 작성 안내: The observed facts with source references and units where relevant; distinguish raw values from interpretations or proposed targets. If nothing applies, state why and what would change that; never write a bare N/A. -->

- {{FACT}}

### Limits

<!-- 작성 안내: Which source, revision, date or environment change makes each fact stale, and when a consumer must refresh or stop relying on it. If nothing applies, state why and what would change that; never write a bare N/A. -->

- {{STALENESS_BOUNDARY}}
