<!-- Source: docs/tr/adr/001-program-aktivitesi-zayif-varlik.md, synced at: 3e4186a -->

# ADR-001: Using the `Program Activity` Weak Entity and `Activity Detail` Instead of a Ternary Relationship

- **Status:** Accepted
- **Date:** 2026-11-27

## Context

According to the project scenario:
- Each workout program is assigned to a single user (`User 1:N Workout Program`).
- Each workout program contains a list of activities to be performed in a specific order (`Workout Program M:N Activity`, `OrderNo`).
- Users perform the activities included in their workout programs; for each execution, `Date`, `Duration`, `Intensity`, and `Heart Rate` are recorded.

In the initial design, a ternary `Performs` relationship among `User`, `Workout Program`, and `Activity` was considered. However, three critical structural issues were identified with that model:

1. **Ownership conflict (redundant cycle):** Because `Workout Program` is already tied to a single `User`, connecting `User` again to the `Performs` relationship cannot prevent a user from being recorded as having performed another user's program.
2. **Bypassing program contents:** Because `Performs` connects directly to `Workout Program` and `Activity`, an activity that is not actually listed in the program's `Contains` set could still be recorded as performed under that program.
3. **Repeatability and 3NF violation:** In the ER model, a relationship cannot repeat for the same set of entities (preventing the same activity in a program from being performed again on different days). Storing both `ProgramID` and `ID` in the relational table also introduces the transitive dependency `ProgramID → ID`, violating 3NF.

## Decision

1. The ordered content relationship between `Workout Program` and `Activity` is modeled as a **weak entity** named **`Program Activity`** owned by `Workout Program` (`PK = (ProgramID, OrderNo)`, `FK = ActivityID`).
2. Execution events are modeled as a separate **`Activity Detail`** entity (`PK = ActivityDetailID`, composite `FK = (ProgramID, OrderNo)`) with a `1:N` relationship from `Program Activity`.
3. No second direct relationship is created between `Activity Detail` and `User`; the user is unambiguously determined through the unidirectional chain `Activity Detail → Program Activity → Workout Program → User`.

## Consequences

### Positive Consequences
- **Structural data integrity:** Performing an activity that is not part of a program and creating records that conflict with another user's program are prevented directly by PK/FK constraints without needing extra triggers.
- **Repeatability:** The same program activity can be logged multiple times on different dates (or even on the same day).
- **Repeating the same exercise within a program:** Because the composite PK is `(ProgramID, OrderNo)`, the same activity (e.g., Running) can appear multiple times at different positions within a single program.
- **Full 3NF / BCNF compliance:** Redundant `ID` duplication and transitive dependencies are eliminated.

### Trade-offs & Considerations
- Listing a user's full workout history requires joining `Activity Detail`, `Program Activity`, and `Workout Program` (`JOIN`); these queries can optionally be simplified alongside the Phase 4 user interface using **External Views**.
- Ensuring that the signed-in user only submits logs for their own `ProgramID` is additionally verified in the application layer (authorization).
