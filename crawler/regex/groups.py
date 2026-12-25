from dataclasses import dataclass
from typing import List, Optional, Union

@dataclass
class Rule:
    pattern: List[Union[str, 'Join', 'Group']]
    before: str = ""
    after: str = ""
    group: bool = True

    def compile(self) -> str:
        """Recursively compiles this node and its children into a regex string."""
        compiled_parts = []
        # Run for each item in the pattern
        for p in self.pattern:

            # If instance of Group or Join: Call instance compile method to compile
            # Join inherits from Group            
            if isinstance(p, Group) or isinstance(p, Join):
                compiled_parts.append(p.compile())

            # Str: append
            else:
                compiled_parts.append(p)

        # Join by separator if Join
        if isinstance(self, Join):
            inner_regex = "|".join(compiled_parts)
        else:
            inner_regex = "".join(compiled_parts)

        # Wrap the compiled pattern in group
        if isinstance(self, Group):
            if self.is_capture and self.name and self.group:
                full_regex = f"(?P<{self.name}>{inner_regex})"
            elif not self.is_capture and self.group:
                full_regex = f"(?:{inner_regex})"
            elif self.group:
                full_regex = f"({inner_regex})"
            else:
                full_regex = inner_regex

        return f"{self.before}{full_regex}{self.after}"    


@dataclass
class Group(Rule):
    name: Optional[str] = None
    is_capture: bool = True


@dataclass
class Join(Group):
    pass


