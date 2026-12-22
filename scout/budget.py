"""Every paid call reserves its worst-case cost first, then records the estimate."""
from dataclasses import dataclass
from time import monotonic

# US dollars per million tokens. Input uses the higher cache-write rate so estimates err high.
# Check these against current pricing before a paid run.
MODEL = "gpt-6.3-astra"
INPUT, OUTPUT = 10.00, 40.00


class Halt(Exception):
    """A limit was reached. The run ends with whatever evidence it has."""


@dataclass(frozen=True)
class Limits:
    rounds: int = 3
    opens: int = 8
    budget: float = 1.50
    seconds: float = 420

    def __post_init__(self):
        if not (1 <= self.rounds <= 5 and 1 <= self.opens <= 20 and 0 < self.budget <= 3 and 0 < self.seconds <= 900):
            raise ValueError("Limits are outside the allowed range")


def cost(inputs, outputs):
    return (inputs * INPUT + outputs * OUTPUT) / 1e6


class Budget:
    def __init__(self, limits, clock=monotonic):
        self.limits, self.clock, self.started = limits, clock, clock()
        self.spent, self.calls = 0.0, 0

    def time_left(self):
        left = self.limits.seconds - (self.clock() - self.started)
        if left <= 0:
            raise Halt("the time limit was reached")
        return left

    def reserve(self, size_bytes, max_output):
        """A token is at least one byte, so bytes plus overhead is a safe ceiling."""
        self.time_left()
        amount = cost(size_bytes + 2048, max_output)
        if self.spent + amount > self.limits.budget:
            raise Halt("the budget limit was reached")
        self.spent += amount
        self.calls += 1
        return amount

    def settle(self, reserved, usage):
        """Without a usage report the full reservation stays counted."""
        if usage is not None:
            self.spent += cost(usage.input_tokens, usage.output_tokens) - reserved
