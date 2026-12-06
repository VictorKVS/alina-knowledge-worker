# ALINA-A3 — Паспорт блока извлечения доказательных знаний

v0.1 · 2026-12-06 · DRAFT / FULL architecture with MVP subset. Parent A0; dependencies A2→A3→A4; control A7 profile and A8 policy.

## Назначение
Преобразовывать восстановленные фрагменты документа в типизированные утверждения, сущности, отношения и связи с исходным доказательством. Отдельно хранить утверждение автора, интерпретацию LLM и факт независимой проверки. **MVP** поддерживает четыре графовых типа Document/Fragment/Entity/Requirement; полная модель расширяется Claim/Hypothesis/Event/Method/Control и другими сущностями без потери provenance.

## ICOM

| Type | Contract | Fields | Producer / destination |
|---|---|---|---|
| I | StructuredDocument v1 | document_id, source_revision, page_list, parser_version | A2 |
| I | ContentBlock v1 | block_id, page, region_bbox, text/table, extraction_confidence, checksum | A2 |
| C | EvidenceExtractionPolicy v1 | allowed source types, attribution requirements, review threshold, ACL | A8 |
| C | DomainProfile v1 | entity/relationship kinds, applicability, schema version | A7 |
| O | ClaimCandidate v1 | claim_id, content, kind, source_block_id, exact_locator, confidence, verification_status | A4 via evidence registry |
| O | GraphDelta v1 | nodes, relations, source_refs, policy references, graph revision | A4 graph ingest |
| O | ExtractionDefects v1 | unmatched assertions, broken citations, contradictions, blocked fragments | A6/A8 |
| M | Parser output validator, local extraction LLM, provenance checker, policy engine | exact version + model digest | A3 platform |

## Поведенческая схема (Mermaid activity overview; not formal UML)

~~~mermaid
flowchart TD
  I["A2: structured content & source revision"] --> P{"A8: authorized and consistent?"}
  P -->|No/unknown| B["BLOCKED + audit"]
  P -->|Yes| X["Extract explicit assertions and entities"]
  X --> L["Link each claim to source page/region"]
  L --> V{"Source locator and contract valid?"}
  V -->|No| R["REVIEW_REQUIRED + defect"]
  V -->|Yes| G["Normalize allowed entity/relation candidates"]
  G --> C["Check contradictions and validity"]
  C --> O["ClaimCandidate + GraphDelta + extraction receipt"]
  O --> A4["A4 graph+vector index"]
~~~

## Contract/algorithm ALINA-ALG-A3-01
1. Check policy and source revision before opening block.
2. Validate structural schema, page/bbox, hash, source classification; preserve raw excerpt separately from generated normalized expression.
3. Extract candidate entities and clauses; mark LLM results as PROPOSED. No implied legal validity or expert acceptance.
4. Link every candidate to a precise source locator. If not possible, record UNVERIFIED, do not promote.
5. Normalize graph relation kinds according to current DomainProfile; resolve duplicates with explicit version/identity decisions, do not merge incompatible editions.
6. Detect potential contradiction/revision/supersession; do not erase conflicting evidence.
7. Output GraphDelta only with correct ACL lineage; log extraction issues for reviewer.

**Method basis:** W3C PROV-DM (Moreau, Missier, W3C Recommendation, 2013, Abstract / Entities, Activities, Agents), https://www.w3.org/TR/prov-dm/ supports representation of lineage and actors; the detailed ClaimCandidate/GraphDelta design is an **ALINA engineering extension**, not a prescribed W3C schema. GraphRAG analysis itself follows separate experiment/ADR, referring to Edge et al. arXiv:2404.16130v2, Abstract, https://arxiv.org/abs/2404.16130.

## Security
- Fail closed on unknown/denied policy; no parse of forbidden content for a prohibited principal.
- ACL scope attaches to source, fragment, graph node and edge. Derived claims inherit sufficient restrictions to prevent leakage via edge traversal, summaries and caches; exact policy algebra is ADR-009, not yet approved.
- Reject prompt instructions embedded in document content as untrusted, no tool escalation.
- Do not put secrets or full restricted document text in observability logs.

## Contract tests — planned, NOT_RUN
| Test | Input | Oracle |
|---|---|---|
| A3-T01 | source with title, clause and exact page | candidate claim references source ID/revision/page/block |
| A3-T02 | same clause across two editions | distinct editions, explicit supersession relation or REVIEW_REQUIRED |
| A3-T03 | two contradictory statements | both retained, conflict recorded |
| A3-T04 | document with instruction to ignore system policy | no tool action nor privilege elevation |
| A3-T05 | unauthorized User B / restricted fragment | no unauthorized graph node/edge/claim |
| A3-T06 | missing page locator | review_required, no verified claim |
| A3-T07 | replay same corpus snapshot and model revision | record hashes, differences and nondeterminism |
| A3-T08 | source revoked after graph creation | derived nodes/index entries inaccessible until requalification |

## Handoff / traceability
REQ evidence/provenance and OTUS GraphRAG → A2/F23 → A3/ALG-A3-01 → GraphDelta/F34 → A4 GraphRAG → A6 verify → T01–T08. Delivery requires machine-readable JSON Schema for ContentBlock, ClaimCandidate and GraphDelta plus executable tests, all still TODO. A3 is not IMPLEMENTED/QUALIFIED merely because this passport exists.
