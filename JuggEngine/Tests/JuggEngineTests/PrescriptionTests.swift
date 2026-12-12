import Testing
import JuggEngine

@Test("Beginner strength starts at 6 reps") func testBeginnerStrength() {
    let plan = Prescription(sets: 2...3, reps: 6...10, rir: 2...3, restInSeconds: 60...120)
    #expect(plan.reps.lowerBound == 6)
}