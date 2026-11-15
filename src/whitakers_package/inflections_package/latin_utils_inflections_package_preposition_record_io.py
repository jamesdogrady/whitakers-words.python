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

# --- Dependencies (Imported from previously migrated Inflections_Package) ---
from .latin_utils_inflections_package  import CaseType, WhitEnumIOService
logger = logging.getLogger(__name__)

# --- Core Data Model ---

class PrepositionRecord(BaseModel):
    """
    Expert migration of the Preposition_Record from Ada to Python 3.12+.
    Represents the inflectional metadata of a Latin preposition.
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    # Prepositions primarily track the Case they govern (e.g., Accusative or Ablative) #[cite: 2602-2604].
    of_case: CaseType = Field(default=CaseType.X) #[cite: 2602]


# --- Migration Service ---

class PrepositionRecordIOService:
    """
    Migration of the Preposition_Record_IO package body.
    Handles fixed-width parsing and formatting for preposition inflection metadata.
    """

    # Matches Case_Type_IO.Default_Width (typically 2) used in the original system#[cite: 2608].
    CASE_WIDTH: Final[int] = 2
   # Binary struct format: '<B' represents a single unsigned byte (little-endian).
    # Adjust to '<i' (4 bytes) if the Ada compiler defaulted to 32-bit enums.
    STRUCT_FORMAT: Final[str] = "<B"

    @staticmethod
    def get_from_string(source: str) -> Tuple[PrepositionRecord, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Preposition_Record; Last : out Integer).
        Reads the case requirement from a string segment #[cite: 2606-2607].
        """
        # Ada: Case_Type_IO.Get (Source, Target.Of_Case, Last); #[cite: 2607]
        segment = source.strip()
        if not segment:
            return PrepositionRecord(), 0
        
        # Extract the numeric case code
        parts = segment.split()
        #case_val = int(parts[0]) if parts[0].isdigit() else 0
        case_val = parts[0];
        
        target = PrepositionRecord(of_case=WhitEnumIOService.from_string(CaseType,case_val)) #[cite: 2602]
        
        # Return the record and the last character position processed #[cite: 2607]
        last_pos = source.find(parts[0]) + len(parts[0])
        return target, last_pos

    @staticmethod
    def put_to_string(item: PrepositionRecord, buffer_length: int = 20) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Preposition_Record).
        Serializes a PrepositionRecord into a fixed-width segment with padding .
        """
        # Formats the Case enum value right-justified within its defined field width #[cite: 2608-2609].
        # High := Target'First - 1 + Case_Type_IO.Default_Width; #[cite: 2608]
        case_part = f"{WhitEnumIOService.to_string(CaseType,item.of_case):>{CaseType.get_str_width()}}" #[cite: 2609]
        
        # Fill remainder of string buffer with spaces to maintain column alignment #[cite: 2609-2610].
        # Target (High + 1 .. Target'Last) := (others => ' '); #[cite: 2610]
        return case_part.ljust(buffer_length)

    @staticmethod
    def put_to_file(file: TextIO, item: PrepositionRecord) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Preposition_Record).
        Writes formatted preposition metadata directly to a file stream #[cite: 2604-2605].
        """
        # Ada: Case_Type_IO.Put (File, Item.Of_Case); #[cite: 2605]
        file.write(f"{WhitEnumIOService.to_string(CaseType,item.of_case):>{CaseType.get_str_width()}}") #[cite: 2609]
    
    @staticmethod
    def to_bytes(item: PrepositionRecord) -> bytes:
        """
        Serializes the PrepositionRecord to a raw binary structure payload 
        matching direct Ada memory representation.
        """
        return WhitEnumIOService.to_bytes(item.of_case)

    @staticmethod
    def from_bytes(data: bytes) -> Tuple[ PrepositionRecord,int]:
        """
        Deserializes a PrepositionRecord from raw bytes.
        """
        case_val, _ = WhitEnumIOService.from_bytes(CaseType, data[0:1])
        
        return PrepositionRecord(of_case=case_val),1
# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .inflections_package import PrepositionRecord

class PrepositionRecordIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[PrepositionRecord, int]: ...
    @staticmethod
    def put_to_string(item: PrepositionRecord, buffer_length: int = 20) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: PrepositionRecord) -> None: ...
"""
