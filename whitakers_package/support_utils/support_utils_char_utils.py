from __future__ import annotations
from enum import Enum
from typing import Final, List, Optional, Tuple, TextIO, TypeAlias, Annotated, Any
from pydantic import BaseModel, Field, ConfigDict
from pathlib import Path
from ..inflections_package import PartOfSpeechType

# --- Core Enumerations and Type Aliases ---


# Whitaker's system constraints
MAX_STEM_SIZE: Final[int] = 18 #[cite: 2322, 2575]
MAX_MEANING_SIZE: Final[int] = 80 #[cite: 2323, 2576]

StemType: TypeAlias = str
MeaningType: TypeAlias = str
StemKeyType: TypeAlias = Annotated[int, Field(ge=0, le=9)] #[cite: 2349, 2602]

# --- Support Utilities: Character and String Handling ---

class CharUtils:
    """Expert migration of Support_Utils.Char_Utils #[cite: 3453-3458, 3471-3476]."""
    
    @staticmethod
    def is_punctuation(c: str) -> bool:
        """Checks if character is one of the defined punctuation marks #[cite: 3482-3484]."""
        return c in " ,-;:.([{<)]}>"

    @staticmethod
    def is_alpha_etc(c: str) -> bool:
        """Checks if character is alphabetic or '.', '-' #[cite: 3485-3486]."""
        return c.isalpha() or c in "-."

    @staticmethod
    def v_to_u_and_j_to_i(c: str) -> str:
        """Normalizes Latin orthography for dictionary lookups #[cite: 3487-3489]."""
        match c:
            case 'V': return 'U'
            case 'v': return 'u'
            case 'J': return 'I'
            case 'j': return 'i'
            case _: return c

class StringsPackage:
    """Expert migration of Latin_Utils.Strings_Package #[cite: 3013-3021, 3027-3043]."""

    @staticmethod
    def trim(source: str) -> str:
        """Replicates Ada's Trim function."""
        return source.strip()

    @staticmethod
    def head(source: str, count: int) -> str:
        """Truncates or pads a string to exactly 'count' length#[cite: 3018, 3032]."""
        return source[:count].ljust(count)

    @staticmethod
    def get_non_comment_line(file: TextIO) -> Tuple[str, int]:
        """
        Reads lines, skipping '--' comments and handling legacy CR (Val 13) #[cite: 3033-3043].
        """
        for line in file:
            line = line.rstrip('\n\r')
            if not line: continue
            
            # Check for Whitaker's specific legacy file-end marker 
            if line and ord(line[0]) == 13:
                break
                
            trimmed = line.strip()
            if trimmed.startswith("--"): #[cite: 3038]
                continue
                
            # Truncate inline comments #[cite: 3040-3042]
            idx = line.find("--")
            result = line[:idx] if idx != -1 else line
            return result, len(result)
            
        return "", 0

# --- Public API Stub ---

"""
class AddonsPackage:
    def subtract_prefix(self, word: str, item: PrefixItem) -> StemType: ...
    def subtract_suffix(self, word: str, item: SuffixItem) -> StemType: ...
"""
