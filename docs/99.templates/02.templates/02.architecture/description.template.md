---
title: "{{TITLE}}"
version: "0.1.0"
type: "sdlc/architecture-description"
status: "draft"
owner: "{{OWNER}}"
updated: "{{UPDATED}}"
layer: "architecture"
artifact_id: "{{ARTIFACT_ID}}"
scope: {"subject": "{{SCOPE_SUBJECT}}", "layer": "product"}
---
# {{TITLE}}

<!-- Author prompt: Describe the current system structure, interfaces, quality constraints and the decisions that shape them. Owns the current building blocks, runtime and interface contracts, decision links and their trace to requirements. Leave out an optional section that does not apply. Never state an unchecked value as fact. Keep implementation, verification and user acceptance apart, copy no approval or acceptance that another document owns, and treat no external source or link as authority. -->

## Context and Boundaries

<!-- Author prompt: Why this current structure exists and what it must respect. Do not treat past execution logs as current structure. -->

### System Boundary

<!-- Author prompt: The system, version and environment boundary described, the intended readers, and external actors, systems and data flows. If nothing applies, state why and what would change that; never write a bare N/A. -->

### Constraints

<!-- Author prompt: Requirement, quality, technical and security constraints. If nothing applies, state why and what would change that; never write a bare N/A. -->

## Structure

<!-- Author prompt: The structure that applies now. State the solution strategy before the components. -->

### Building Blocks

<!-- Author prompt: Components, their responsibilities and owners. In each diagram give a title, type, scope and legend, name every element and its abstraction level, and label every relationship with its intent, direction and protocol. If nothing applies, state why and what would change that; never write a bare N/A. -->

### Interfaces

<!-- Author prompt: Inputs, outputs, calls, schemas and compatibility conditions between components. If nothing applies, state why and what would change that; never write a bare N/A. -->

<!-- Conditional table: only when an external interface exists. -->

| Interface | Producer | Consumer | Contract | Failure |
| --- | --- | --- | --- | --- |

## Runtime Behavior

<!-- Author prompt: Runtime, deployment and interactions: the important request, data and failure flows between components. -->

### Normal Flow

<!-- Author prompt: The main runtime and deployment flows, recurring crosscutting concepts and differences between environments. If nothing applies, state why and what would change that; never write a bare N/A. -->

### Failure and Recovery

<!-- Author prompt: Failure, retry, isolation and recovery boundaries. If nothing applies, state why and what would change that; never write a bare N/A. -->

## Quality Scenarios

<!-- Author prompt: Quality scenarios and how each is verified. -->

### Scenarios

<!-- Author prompt: Quality scenarios, risks and their follow-up owners. If nothing applies, state why and what would change that; never write a bare N/A. -->

### Trade-offs

<!-- Author prompt: Measured trade-offs, unresolved risks and technical debt, and the domain terms a reader needs. If nothing applies, state why and what would change that; never write a bare N/A. -->

## Decisions and Adoption

<!-- Author prompt: The decisions behind the structure and how far the current implementation adopts them. -->

### Decisions

<!-- Author prompt: The ADRs and choices in effect, with their reasons; link each significant decision to its ADR instead of restating it. If nothing applies, state why and what would change that; never write a bare N/A. -->

### Adoption Boundaries

<!-- Author prompt: Links between requirements and design constraints, the current version, what it replaces and historical references. If nothing applies, state why and what would change that; never write a bare N/A. -->
