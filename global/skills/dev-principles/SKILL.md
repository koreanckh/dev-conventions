---
name: dev-principles
description: 외부 원천(수집·외부 API)에서 받은 값을 해석해 저장하는 코드를 쓰거나 고칠 때, 또는 원천의 값 때문에 수집·배치가 멈춰 고칠 때 — 개발 원칙 모음의 색인이다. 원칙마다 파일이 하나이고 해당하는 것만 연다
---

# 개발 원칙 모음

코드를 **어떻게 설계하는가**에 대한 원칙의 색인이다. 원칙마다 파일이 하나이고, 아래 표에서 지금 상황에 해당하는 것만 연다. 전부 읽지 않는다. 형식·도구·커밋 규칙은 → [코딩 컨벤션](../coding-conventions/SKILL.md), 작업 절차는 → [에이전트 작업 규칙](../agent-workflow/SKILL.md).

## 원칙

| 이런 때 | 여는 것 |
|---|---|
| 외부 원천(수집·외부 API)에서 받은 값을 해석해 저장하는 코드를 쓰거나 고칠 때 · 원천의 값 때문에 수집이 멈춰 고칠 때 | [source-value-parsing.md](source-value-parsing.md) |
| 중복을 합치거나 구조를 옮길 때 · `refactor` 커밋을 만들 때 | [리팩토링 원칙](../refactoring-principles/SKILL.md) |
| DB/트랜잭션 리소스를 쓰는 코드를 쓰거나 고칠 때 | [트랜잭션 관리](../transaction-management/SKILL.md) |

## 필요한 프로젝트 파라미터

- 없음.
