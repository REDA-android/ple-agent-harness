"""Context management and compaction for long-horizon engineering tasks."""

from dataclasses import dataclass, field


@dataclass
class ContextManager:
    max_history_chars: int = 120_000
    head_keep: int = 2
    tail_keep: int = 8
    pinned_facts: list[str] = field(default_factory=list)

    def pin_fact(self, fact: str) -> None:
        if fact and fact not in self.pinned_facts:
            self.pinned_facts.append(fact)

    def compact(self, messages: list[dict[str, str]]) -> list[dict[str, str]]:
        """Compact middle turns when total character budget is exceeded."""
        total = sum(len(m.get("content", "")) for m in messages)
        if total <= self.max_history_chars or len(messages) <= self.head_keep + self.tail_keep:
            return messages

        head = messages[: self.head_keep]
        tail = messages[-self.tail_keep :]
        dropped_count = len(messages) - len(head) - len(tail)

        pinned_block = "\n".join(f"- {f}" for f in self.pinned_facts) if self.pinned_facts else "None"
        summary_msg = {
            "role": "system",
            "content": (
                f"[Context Compacted: {dropped_count} intermediate turns summarized]\n"
                f"Pinned Engineering Constraints & Findings:\n{pinned_block}"
            ),
        }
        return head + [summary_msg] + tail
