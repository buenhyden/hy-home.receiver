---
title: "{{TITLE}}"
version: "0.1.0"
type: "reference/research"
status: "draft"
owner: "{{OWNER}}"
updated: "{{UPDATED}}"
layer: "references"
artifact_id: "{{ARTIFACT_ID}}"
scope: {"subject": "{{SCOPE_SUBJECT}}", "layer": "reference"}
---
# {{TITLE}}

<!-- 작성 안내: 조사 질문과 범위; 1차 출처·확인 시점; 사실·추론·한계; 채택·제외와 적용 설계의 의미를 아래 절에 적습니다. 해당하지 않는 선택 절은 뺍니다. 확인하지 않은 값을 사실로 쓰지 않습니다. 구현, 검증, 사용자 인수를 구분하고, 다른 문서가 소유한 승인이나 인수를 복제하지 않으며, 외부 출처나 링크를 권한으로 삼지 않습니다. 목적과 책임(등록부): Record one research question with its scope, the sources read with their versions, the analysis and alternatives, and the design implications and unverified conditions. Owns one study's evidence; decisions stay with the role that owns them. -->

## Question and Scope

<!-- 작성 안내: The decision or knowledge gap this Research addresses and its boundary. -->

### Question

<!-- 작성 안내: The specific questions a later decision needs answered, including any question that remains open. If nothing applies, state why and what would change that; never write a bare N/A. -->

- {{QUESTION}}

### Scope

<!-- 작성 안내: How sources were selected, inspected and compared, the search boundary and the checks used to verify claims. If nothing applies, state why and what would change that; never write a bare N/A. -->

{{METHOD}}

## Sources

<!-- 작성 안내: The primary sources and the editions read. -->

| Source ID | Source | Version | Checked At | Finding | Application | Limits |
| --- | --- | --- | --- | --- | --- | --- |
| {{SOURCE_ID}} | {{SOURCE}} | {{SOURCE_VERSION}} | {{CHECKED_AT}} | {{FINDING}} | {{RECOMMENDATION}} | {{LIMITATION}} |

### Primary Sources

<!-- 작성 안내: Each primary source, its evidence grade and why it directly supports a finding. If nothing applies, state why and what would change that; never write a bare N/A. -->

- {{SOURCE}}

### Versions and Dates

<!-- 작성 안내: The version or revision and the date each source was checked. If nothing applies, state why and what would change that; never write a bare N/A. -->

{{SOURCE_VERSION}}

<!-- 작성 안내: 목적이 있는 직접 관계만 Relation, Target, Purpose 열의 표로 적을 수 있습니다. Relation은 requires, designs, implements, verifies, operates, defines, cites 중 하나입니다. -->

## Analysis

<!-- 작성 안내: The source-supported answers and the alternatives considered. -->

### Findings

<!-- 작성 안내: The source-supported answers to the questions, separating directly observed facts from inference, with each claim mapped to its source and observed verification state. If nothing applies, state why and what would change that; never write a bare N/A. -->

- {{FINDING}}

### Alternatives

<!-- 작성 안내: The alternatives considered and why the findings favour one over another. If nothing applies, state why and what would change that; never write a bare N/A. -->

- {{ALTERNATIVE}}

## Application and Limits

<!-- 작성 안내: What the findings mean for a decision and what they leave open. -->

### Design Implications

<!-- 작성 안내: Actions supported by the findings, their intended decision owner, the verification needed before adoption, and links to the package index, informed authorities and follow-up Audits. If nothing applies, state why and what would change that; never write a bare N/A. -->

- {{RECOMMENDATION}}

### Unverified Conditions

<!-- 작성 안내: Missing sources, sampling and method limits, stale evidence, and the effect each has on the findings. If nothing applies, state why and what would change that; never write a bare N/A. -->

- {{LIMITATION}}
