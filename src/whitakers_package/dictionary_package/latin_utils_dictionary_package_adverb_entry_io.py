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
from typing import TextIO, Tuple, List
from pydantic import BaseModel, Field, ConfigDict
import logging

# --- Dependencies (Imported from previously migrated modules) ---

from ..inflections_package.latin_utils_inflections_package import  ComparisonType, WhitEnumIOService, get_parts_from_string

# --- Core Logic Implementation ---
logger = logging.getLogger(__name__)

class AdverbEntry(BaseModel):
    """
    Expert migration of the Adverb_Entry record from Ada to Python 3.12+.
    Represents the grammatical properties of a Latin adverb.
    """
    model_config = ConfigDict(validate_assignment=True)

    # Adverbs in the WORDS system primarily track comparison (Positive, Comparative, Superlative)
    comparison: ComparisonType = Field(default=ComparisonType.X)

class AdverbEntryIOService:
    """
    Migration of the Adverb_Entry_IO package body.
    Handles the parsing and formatting of adverb metadata for dictionary records.
    """

    @staticmethod
    def get_from_string(input_str: str) -> Tuple[AdverbEntry, int] :
        """
        Implementation of procedure Get (Item : out Adverb_Entry).
        Reads the comparison integer from the input string.
        """
        # Integer_IO.Get in Ada skips leading whitespace and reads the next integer
        parts = get_parts_from_string(input_str,1,0)
        if ( len(parts) != 1 ) :
            return AdverbEntry(),0;
        # Map the integer value to the ComparisonType enum
        return (AdverbEntry(comparison=WhitEnumIOService.from_string(ComparisonType,parts[0][0]))),parts[0][1]

    @staticmethod
    def put(output: TextIO, item: AdverbEntry) -> None:
        """
        Implementation of procedure Put (Item : in Adverb_Entry).
        Formats the adverb comparison value for output to the dictionary file.
        """
        # Ada Integer_IO.Put utilizes default field widths for alignment
        # A width of 2 is used here to maintain visual parity with the legacy DICTLINE format.
        output.write(f"{WhitEnumIOService.to_string(ComparisonType,item.comparison):>2}")

    @staticmethod
    def put_to_string(item:AdverbEntry) -> str :
        buffer: List[str] = []
        buffer.append(f"{WhitEnumIOService.to_string(ComparisonType,item.comparison):>2}")
        return "".join(buffer);
    @staticmethod
    def to_bytes(item: AdverbEntry) -> bytes:
        """Serializes the record into fixed-width binary ADA structures."""
        return WhitEnumIOService.to_bytes(item.comparison)
        
    @staticmethod
    def from_bytes(data: bytes, offset: int = 0) -> Tuple[AdverbEntry, int]:
        """
        Deserializes the record from fixed-width binary ADA structures.
        Returns a tuple of (AdverbEntry, bytes_read).
        """
        # Assuming ComparisonType takes up 1 byte in the binary structure
        bytes_read = 1
        segment = data[offset : offset + bytes_read]
        comp_val, bytes_read = WhitEnumIOService.from_bytes(ComparisonType, segment)
        
        return AdverbEntry(comparison=comp_val), bytes_read

# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO
from pydantic import BaseModel

class AdverbEntry(BaseModel):
    comparison: int

class AdverbEntryIOService:
    @staticmethod
    def get_from_string(input_str: str) -> AdverbEntry: ...
    @staticmethod
    def put(output: TextIO, item: AdverbEntry) -> None: ...
"""
