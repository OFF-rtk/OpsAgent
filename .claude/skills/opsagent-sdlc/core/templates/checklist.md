# [DOMAIN] Requirements Checklist: [FEATURE NAME]

**Purpose**: unit tests for the requirements in `spec.md` ([domain]): are they complete, clear,
consistent, measurable and covering the scenarios? Not a test of the implementation.
**Created**: [DATE] | **Spec**: `spec.md`

**Ownership**: the agent judges and ticks these (core Article IX), and every tick cites the spec
section that satisfies it: `- [x] CHK003 … — agent: Spec §FR-004`. `[x]` means the requirement-quality
question is satisfied by what the spec says now; it does not mean any code works. An item the spec
does not satisfy is fixed in the spec, then ticked with `(spec fixed)`. At most 12 items, only where a
gap would get the wrong thing built. The implement stage reads these boxes as a gate.

<!-- Items are questions about what is written (or missing) in the spec. Each carries a quality tag
     and a traceability reference: [Spec §FR-001], [Spec §US1], or [Gap], [Ambiguity], [Conflict],
     [Assumption]. At least 80% of items carry a reference. IDs run CHK001, CHK002, ... and continue
     from the last ID when items are appended. Never start an item with Verify, Test, Confirm or Check. -->

## Requirement Completeness

- [ ] CHK001 Are [requirements] defined for [scenario]? [Completeness, Spec §FR-001]

## Requirement Clarity

- [ ] CHK002 Is "[vague term]" quantified with a specific criterion? [Clarity, Spec §FR-002]

## Requirement Consistency

- [ ] CHK003 Do [section A] and [section B] agree on [aspect]? [Consistency]

## Acceptance Criteria Quality

- [ ] CHK004 Can [success criterion] be measured objectively? [Measurability, Spec §SC-001]

## Scenario and Edge Case Coverage

- [ ] CHK005 Are requirements defined for [empty, error, recovery or prohibited] states? [Coverage, Gap]

## Dependencies and Assumptions

- [ ] CHK006 Is the assumption that [...] confirmed or recorded? [Assumption]

## Notes

- Reviewer comments go here or inline after an item.
