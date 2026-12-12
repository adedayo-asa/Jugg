public struct Prescription {
    public var sets: ClosedRange<Int>
    public var reps: ClosedRange<Int>
    public var rir: ClosedRange<Int>
    public var restInSeconds: ClosedRange<Int>

    public init(sets: ClosedRange<Int>, reps: ClosedRange<Int>, rir: ClosedRange<Int>, restInSeconds: ClosedRange<Int>) {
        self.sets = sets
        self.reps = reps
        self.rir = rir
        self.restInSeconds = restInSeconds
    }
}