"""Optional execution-side accounting for regular work. No platform telemetry."""
from dataclasses import dataclass

MAX_PACKET = 4096


@dataclass
class ResearchBudget:
    total: int = 0
    groups: int = 0
    unknown: int = 0
    checked_bytes: int = 0
    checked_groups: int = 0
    checked_unknown: int = 0
    stopped: bool = False

    @property
    def check_due(self):
        return (self.total - self.checked_bytes >= 16384
                or self.groups - self.checked_groups >= 24
                or self.unknown != self.checked_unknown)

    def checked(self):
        """Call only after checking saved evidence and outstanding work."""
        self.checked_bytes = self.total
        self.checked_groups = self.groups
        self.checked_unknown = self.unknown

    def observe_unknown(self):
        self.groups += 1
        self.unknown += 1

    def prepare(self, wire: str) -> bytes:
        """Input includes any envelope and newline. Never emit a partial body."""
        if self.stopped:
            raise RuntimeError("manual stop")
        if self.check_due:
            raise RuntimeError("review checkpoint before continuing")
        payload = wire.encode("utf-8")
        if len(payload) > MAX_PACKET:
            payload = b'{"error":"OVER_BUDGET"}\n'
        self.total += len(payload)
        self.groups += 1
        return payload
