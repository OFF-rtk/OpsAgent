# Feature Specification: [FEATURE NAME]

**Milestone**: [number and title, link] | **Feature Branch**: `[branch]` | **Base commit**: `[sha]`
**Created**: [DATE] | **Status**: Draft
**Input**: the milestone's goal and the developer's answers (read [DATE])

<!--
  What and why only. No technologies, files, functions or code structure (core Article I).
  Unknowns: [NEEDS CLARIFICATION: question], at most 3 in the whole spec; everything else goes
  under Assumptions (core Article II). Remove these comments when the spec is written.
-->

## Clarifications

<!-- Added by the clarify stage, newest session last:
### Session YYYY-MM-DD
- Q: <question> → A: <answer> (answered by <who>, <where>, <date>)
-->

## User Scenarios & Testing *(mandatory)*

<!--
  User stories ordered by priority (P1 = most critical). Each one is independently testable:
  built alone, it still delivers value. Scenarios are written so a test can be derived from them.
-->

### User Story 1 - [Brief title] (Priority: P1)

[The user journey in plain language]

**Why this priority**: [The value, and why it ranks here]

**Independent Test**: [How this story is shown to work on its own, and what value that proves]

**Acceptance Scenarios**:

1. **Given** [initial state], **When** [action], **Then** [expected outcome]
2. **Given** [initial state], **When** [action], **Then** [expected outcome]

---

### User Story 2 - [Brief title] (Priority: P2)

[The user journey in plain language]

**Why this priority**: [...]

**Independent Test**: [...]

**Acceptance Scenarios**:

1. **Given** [...], **When** [...], **Then** [...]

---

### Edge Cases

- What happens when [boundary condition]?
- How does the system behave when [error or empty state]?
- What must NOT happen when [prohibited state]?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST [specific, testable capability]
- **FR-002**: Users MUST be able to [key interaction]
- **FR-003**: System MUST NOT [prohibited behaviour, if any]

### Key Entities *(include if the feature involves data)*

- **[Entity]**: [What it represents, key attributes, relationships; no storage details]

### Definitions and Decisions *(include if the feature touches metrics, data rules or business rules)*

<!-- Name the recorded decision or definition behind each metric or rule, using the identifiers the
     project's knowledge base uses. A metric with no recorded definition is a NEEDS CLARIFICATION. -->

| Metric or rule | Definition used | Source (decision ID or document) |
|---|---|---|
| [name] | [one line] | [ID] |

## Success Criteria *(mandatory)*

<!-- Measurable, technology-agnostic, verifiable without knowing the implementation.
     Any number carries the date it was measured. -->

### Measurable Outcomes

- **SC-001**: [Measurable outcome, e.g. "the figure matches the reconciliation within 0.5%"]
- **SC-002**: [Measurable outcome]

## Assumptions

- [Reasonable default chosen where the input was silent, and why]
- [Dependency on an existing behaviour or system]

## Out of Scope

- [What this change deliberately does not do]
