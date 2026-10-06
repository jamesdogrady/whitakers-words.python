from __future__ import annotations
from whitakers_package.inflections_package.latin_utils_inflections_package import PartOfSpeechType
from typing import Final, TextIO, Tuple, Optional
from pydantic import BaseModel, Field, ConfigDict

# --- Dependencies (Imported from previously migrated modules) ---
from ..inflections_package import StemType,NullStemType , StemTypeIOService
# --- Core Data Model ---



# --- Migration Service ---
class PrefixEntryIOService:
    from  .support_utils_addons_package import PrefixEntry
    DEFAULT_WIDTH: int = (PartOfSpeechType.get_str_width() + 1 + 
                          PartOfSpeechType.get_str_width())

    @staticmethod
    def from_string(s: str) -> Tuple[PrefixEntry, int]:
        tokens = s.split()
        root_pofs = PartOfSpeechType[tokens[0].upper()]
        target_pofs = PartOfSpeechType[tokens[1].upper()]
        
        parsed_len = s.find(tokens[1]) + len(tokens[1])
        return PrefixEntry(root=root_pofs, target=target_pofs), parsed_len

    @staticmethod
    def to_string(entry: PrefixEntry) -> str:
        return f"{entry.root.name} {entry.target.name}"

    @staticmethod
    def from_bytes(b: bytes) -> PrefixEntry:
        root_val, target_val = struct.unpack('ii', b[:8])
        return PrefixEntry(root=PartOfSpeechType(root_val), target=PartOfSpeechType(target_val))

    @staticmethod
    def to_bytes(entry: PrefixEntry) -> bytes:
        return struct.pack('ii', entry.root.value, entry.target.value)

# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .addons_package import PrefixEntry

class PrefixEntryIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[PrefixEntry, int]: ...
    @staticmethod
    def put_to_string(item: PrefixEntry, buffer_length: int = 40) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: PrefixEntry) -> None: ...
    @staticmethod
    def get_from_file(file: TextIO) -> PrefixEntry: ...
"""
