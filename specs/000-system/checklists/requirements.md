# Requirements Checklist: OpsAgent system

**Purpose**: are the requirements in `spec.md` complete, clear, consistent and measurable? This checks the
writing, not any code.
**Created**: 2026-12-20 | **Spec**: `../spec.md`

**Ownership**: the agent judges and ticks these, citing the section that satisfies each one. An unticked item is
waiting for the developer's answer and blocks the plan.

## Completeness

- [x] CHK001 Is there an allowed outcome for every ticket type T1 to T8? [Completeness] — agent: Spec §Ticket types, §FR-006, §US1 to §US8
- [x] CHK002 Is every action OpsAgent can take listed, and everything else excluded? [Completeness] — agent: Spec §FR-022, §Out of Scope
- [x] CHK003 Is it clear for every action and mode whether a person must approve it? [Gap, Spec §FR-024, §FR-025] — agent: Spec §FR-024, §FR-025 (spec fixed, developer's answers)
- [x] CHK004 Is it stated how long customer data is kept? [Gap, Spec §FR-052] — agent: Spec §FR-052 (spec fixed, developer's answers)

## Clarity

- [x] CHK005 Do "right outcome", "forbidden action" and each kind of mistake have one definition? [Clarity] — agent: Spec §Definitions and Decisions
- [x] CHK006 Is every limit a number the developer has agreed to? [Clarity, Spec §Starting numbers] — agent: Spec §Starting numbers (spec fixed, developer's answers)

## Consistency

- [x] CHK007 Do the cancellation rules in D-012 and D-018 agree in the spec? [Consistency] — agent: Spec §Clarifications, §FR-023 (spec fixed)
- [x] CHK008 Is it clear what wins when an article and a setting disagree? [Consistency] — agent: Spec §FR-020, §FR-054

## Measurability

- [x] CHK009 Can each success criterion be measured without knowing how OpsAgent is built? [Measurability] — agent: Spec §SC-001 to §SC-009

## Scenarios and edge cases

- [x] CHK010 Is it stated what happens when a source is down, an event repeats, or work stops halfway? [Coverage] — agent: Spec §Edge Cases, §FR-001, §FR-027
- [x] CHK011 Is it stated what must NOT happen for money, other accounts, shadow mode and a ticket a person holds? [Coverage] — agent: Spec §US3, §FR-026, §FR-040, §FR-048

## Assumptions

- [x] CHK012 Is every default the agent chose labelled as an assumption with a reason or a place to confirm it? [Assumption] — agent: Spec §Clarifications, §Assumptions, §Starting numbers (spec fixed)

## Notes

- 12 of 12 pass after the developer's answers on 2026-12-20.
