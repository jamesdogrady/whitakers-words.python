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
import io
import logging

# --- Dependencies (Imported from previously migrated Inflections_Package) ---
from .latin_utils_inflections_package import ComparisonType, get_parts_from_string, WhitEnumIOService

logger = logging.getLogger(__name__)

# --- Core Data Model ---

class AdverbRecord(BaseModel):
    """
    Expert migration of the Adverb_Record from Ada to Python 3.12+.
    Represents the inflectional metadata of a Latin adverb #[cite: 2661-2663].
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    # Adverbs primarily track Comparison (Positive, Comparative, Superlative) 
    comparison: ComparisonType = Field(default=ComparisonType.X)

# --- Migration Service ---

class AdverbRecordIOService:
    """
    Migration of the Adverb_Record_IO package body.
    Handles fixed-width parsing and formatting for adverb inflection metadata.
    """

    # Matches the Default_Width defined in the legacy Comparison_Type_IO package
    COMP_WIDTH: Final[int] = 2

    @staticmethod
    def get_from_string(source: str) -> Tuple[AdverbRecord, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Adverb_Record; Last : out Integer).
        Reads the comparison code from a string segment #[cite: 2678-2679].
        """
        # Comparison_Type_IO.Get reads the integer code from the string
        segment = source.strip()
        if not segment:
            return AdverbRecord(), 0
        
        # Extract the numeric comparison value (e.g., 1 for Positive, 2 for Comparative)
        parts = segment.split()
        #comp_val = int(parts[0]) if parts[0].isdigit() else 0
        comp_val = WhitEnumIOService.from_string(ComparisonType,parts[0])
        
        target = AdverbRecord(comparison=comp_val) #[cite: 2678]
        
        # Returns the record and the last character position processed #[cite: 2679]
        last_pos = source.find(parts[0]) + len(parts[0])
        return target, last_pos

    @staticmethod
    def put_to_string(item: AdverbRecord) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Adverb_Record).
        Serializes an AdverbRecord into a fixed-width segment with padding #[cite: 2679-2681].
        """
        # Formats the Comparison enum value within its defined field width #[cite: 2680]
        # High := Target'First - 1 + Comparison_Type_IO.Default_Width;
        comp_part = f"{WhitEnumIOService.to_string(ComparisonType,item.comparison):>{ComparisonType.get_str_width()}}" #[cite: 2680]
        
        # Fill remainder of string with spaces #[cite: 2681]
        # Target (High + 1 .. Target'Last) := (others => ' ');
        # Standard record width for these inflection blocks is typically 20 characters
        return comp_part.ljust(20)

    @staticmethod
    def put_to_file(file: TextIO, item: AdverbRecord) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Adverb_Record).
        Writes formatted adverb metadata directly to a file stream #[cite: 2676-2677].
        """
        # Ada: Comparison_Type_IO.Put (File, Item.Comparison); #[cite: 2676]
        file.write(f"{item.comparison.value:>{AdverbRecordIOService.COMP_WIDTH}}") #[cite: 2676]

    # --- Binary I/O (Required for Direct ADA Struct Interfacing) ---
    @staticmethod
    def to_bytes(item: AdverbRecord) -> bytes:
        """Serializes the record into fixed-width binary ADA structures."""
        return WhitEnumIOService.to_bytes(item.comparison)

    @staticmethod
    def from_bytes(data: bytes) -> Tuple[AdverbRecord,int]:
        """Deserializes the record from fixed-width binary ADA structures."""
        return AdverbRecord(
            comparison=WhitEnumIOService.from_bytes(ComparisonType,data)[0]
            ),1


# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .inflections_package import AdverbRecord

class AdverbRecordIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[AdverbRecord, int]: ...
    @staticmethod
    def put_to_string(item: AdverbRecord) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: AdverbRecord) -> None: ...
"""
