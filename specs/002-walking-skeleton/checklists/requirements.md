# Requirements Checklist: Walking skeleton

**Purpose**: are the requirements in `spec.md` complete, clear, consistent and measurable? This checks the writing, not
any code.
**Created**: 2026-12-23 | **Spec**: `../spec.md`

**Ownership**: the agent judges and ticks these, citing the section that satisfies each one. `[x]` says nothing about
whether any code works.

## Completeness

- [x] CHK001 Does each of the 9 approved "done when" points have a requirement? [Completeness] — agent: 1 → Spec §FR-004,
  §FR-005, §FR-011; 2 → §FR-004; 3 → §FR-003; 4 → §FR-007; 5 → §FR-002; 6 → §FR-006; 7 → §FR-009; 8 → §FR-012, §FR-013;
  9 → §FR-014
- [x] CHK002 Is it stated what is stored about a customer, and what is not? [Gap, Spec §FR-010] — agent: Spec §FR-010,
  §Clarifications

## Clarity

- [x] CHK003 Is "answered twice" defined for a customer who writes several messages quickly? [Ambiguity, Spec §FR-006] —
  agent: Spec §Clarifications, §Definitions and Decisions
- [x] CHK004 Is it clear which messages count as "newest" when the helpdesk posts its own? [Ambiguity, Spec §FR-006] —
  agent: Spec §Words used here, §US3/AS4

## Consistency

- [x] CHK005 Does "loses nothing" in the goal agree with leaving the regular check for later? [Conflict] — agent: only for
  confirmed notices; the gap is named in Spec §Clarifications, §Definitions ("Lost message") and §Out of Scope
- [x] CHK006 Does staying silent after a staff member agree with D-041? [Consistency, Spec §FR-006] — agent: a smaller rule
  that never breaks D-041 while a person's answer is the newest; the rest is named in Spec §Out of Scope

## Measurability

- [x] CHK007 Can every success criterion be counted or seen? [Measurability] — agent: Spec §SC-001 to §SC-006
- [x] CHK008 Can a test be written from every scenario? [Measurability] — agent: all of US1 to US4; US5 is a real trial with
  a dated record, because only the real helpdesk can answer it (Spec §US5)

## Scenarios and edge cases

- [x] CHK009 Is it stated what happens when each part stops or repeats? [Coverage] — agent: Spec §US2, §Edge Cases
- [x] CHK010 Is it stated what a customer must never be able to cause? [Coverage] — agent: Spec §US1/AS5, §US3, §FR-005

## Assumptions

- [x] CHK011 Is every default the agent chose labelled, with a reason? [Assumption] — agent: Spec §Clarifications,
  §Assumptions
- [x] CHK012 Is the spec free of technologies outside the approved text? [Clarity] — agent: only the quoted section "The
  milestone, as approved" names products, and it says so

## Notes

- 12 of 12 pass on the first judgement: these questions were in mind while the spec was written.
