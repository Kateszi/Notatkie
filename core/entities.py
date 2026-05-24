from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from enum import Enum


class NodeType(str, Enum):
    """Typ węzła w drzewie."""
    NOTE = "Note"
    LIST = "List"
    # Dodatkowe typy jeśli istnieją w aplikacji


@dataclass
class NoteNode:
    """Reprezentacja węzła w strukturze danych notatek."""
    name: str
    type: str = NodeType.NOTE.value
    content: str = ""
    icon_base64: str = ""
    expanded: bool = False
    design: Optional[Dict[str, Any]] = None
    children: List['NoteNode'] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        result: Dict[str, Any] = {
            "name": self.name,
            "type": self.type,
            "content": self.content,
            "icon_base64": self.icon_base64,
            "expanded": self.expanded,
            "children": [child.to_dict() for child in self.children]
        }
        if self.design is not None:
            result["design"] = self.design
        return result

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'NoteNode':
        children = [cls.from_dict(c) for c in data.get("children", [])]
        return cls(
            name=data.get("name", "Bez nazwy"),
            type=data.get("type", NodeType.NOTE.value),
            content=data.get("content", ""),
            icon_base64=data.get("icon_base64", ""),
            expanded=data.get("expanded", False),
            design=data.get("design"),
            children=children
        )


@dataclass
class AppConfig:
    """Konfiguracja okna i aplikacji."""
    width: int = 800
    height: int = 600
    x: int = 100
    y: int = 100
    split: List[int] = field(default_factory=lambda: [200, 600])
    dark_mode: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "w": self.width,
            "h": self.height,
            "x": self.x,
            "y": self.y,
            "split": self.split,
            "dark_mode": self.dark_mode
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AppConfig':
        return cls(
            width=data.get("w", 800),
            height=data.get("h", 600),
            x=data.get("x", 100),
            y=data.get("y", 100),
            split=data.get("split", [200, 600]),
            dark_mode=data.get("dark_mode", False)
        )
