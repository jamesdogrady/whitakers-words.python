#ORIGINAL ADA CODE
# -- WORDS, a Latin dictionary, by Colonel William Whitaker (USAF, Retired)
# --
# -- Copyright William A. Whitaker (1936-2010)
# --
# -- This is a free program, which means it is proper to copy it and pass
# -- it on to your friends. Consider it a developmental item for which
# -- there is no charge. However, just for form, it is Copyrighted
# -- (c). Permission is hereby freely given for any and all use of program
# -- and data. You can sell it as your own, but at least tell me.
# --
# -- This version is distributed without obligation, but the developer
# -- would appreciate comments and suggestions.
# --
# -- All parts of the WORDS system, source code and data files, are made freely
# -- available to anyone who wishes to use them, for whatever purpose.
# PYTHON PORT:
# Copyright (c) 2026 Jim O'Grady
# This Python codebase is a derivative work ported from the original Ada source.
# 
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
# 
# The above copyright notices and this permission notice shall be included in
# all copies or substantial portions of the Software.
# 
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.

from __future__ import annotations
from typing import Final, TextIO, Tuple, Optional
from pydantic import BaseModel, Field, ConfigDict
import logging

# pyrefly: ignore [missing-import]
from .latin_utils_dictionary_package_numeral_entry_io    import NumeralEntry

# --- Dependencies (Imported from previously migrated modules) ---

from  ..inflections_package.latin_utils_inflections_package import CaseType,WhitEnumIOService

logger = logging.getLogger(__name__)
# --- Core Data Model ---

class PrepositionEntry(BaseModel):
    """
    Expert migration of the Preposition_Entry record from Ada to Python 3.12+.
    Represents the grammatical properties of a Latin preposition, specifically 
    the case of the object it governs.
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    # In Whitaker's system, prepositions primarily track the Case (Obj) they take.
    obj: CaseType = Field(default=CaseType.X)

# --- Migration Service ---

class PrepositionEntryIOService:
    """
    Migration of the Preposition_Entry_IO package body.
    Handles fixed-width parsing and formatting for preposition metadata in dictionary files.
    """

    # Matches Case_Type_IO.Default_Width used in the original system
    CASE_FIELD_WIDTH: Final[int] = 2

    @staticmethod
    def get_from_string(source: str) -> Tuple[PrepositionEntry, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Preposition_Entry; Last : out Integer).
        Parses the case requirement from a string segment.
        """
        # Note: Ada logic skips leading whitespace via Integer_IO behavior.
        trimmed = source.strip()
        if not trimmed:
            return PrepositionEntry(), 0

        # Extract the numeric case code (e.g., 1 for Nominative, 2 for Genitive, etc.)
        parts = trimmed.split()
        # this is not a digit
        #case_val = int(parts[0]) if parts[0].isdigit() else 0
        case_val = parts[0]
        
        entry = PrepositionEntry(obj=WhitEnumIOService.from_string(CaseType,case_val))
        
        # Calculate the 'Last' index reached in the source string
        last_pos = source.find(parts[0]) + len(parts[0])
        return entry, last_pos

    @staticmethod
    def put_to_string(item: PrepositionEntry) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Preposition_Entry).
        Serializes the preposition data into a fixed-width segment with padding.
        """
        # Formats the Case enum value right-justified within its field width.
        # High := Low + Case_Type_IO.Default_Width;
        case_part = f"{WhitEnumIOService.to_string(CaseType,item.obj):>{CaseType.get_str_width()}}"
        
        # Fill remainder of string with spaces
        # Target (High + 1 .. Target'Last) := (others => ' ');
        return case_part.ljust(12) 

    @staticmethod
    def put_to_file(file: TextIO, item: PrepositionEntry) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Preposition_Entry).
        Writes formatted preposition metadata to a file stream.
        """
        # Ada: Case_Type_IO.Put (File, Item.Obj);
        file.write(f"{WhitEnumIOService.to_string(CaseType,item.obj):>{CaseType.get_str_width()}}")

    @staticmethod
    def from_bytes(data: bytes, offset: int = 0) -> Tuple[PrepositionEntry, int]:
        """
        Deserializes a  PrepositionEntry from binary structure layout mapping Ada records.

        """
        caseType, offset = WhitEnumIOService.from_bytes(CaseType, data)
        return PrepositionEntry(obj=caseType), offset

    @staticmethod
    def to_bytes(item: PrepositionEntry) -> bytes:
        """
        Serializes a PrepositionEntry to binary structure format equivalent to memory layout.
        """
        buffer = bytearray()
        buffer.extend(WhitEnumIOService.to_bytes(item.obj))
        return bytes(buffer)

# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .dictionary_package import PrepositionEntry

class PrepositionEntryIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[PrepositionEntry, int]: ...
    @staticmethod
    def put_to_string(item: PrepositionEntry) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: PrepositionEntry) -> None: ...
"""
