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
from typing import Final, TextIO, Tuple, List
from pydantic import BaseModel, Field, ConfigDict
import logging

# --- Dependencies (Imported from previously migrated modules) ---
from ..inflections_package.latin_utils_inflections_package import  ComparisonType, VariantType, WhitEnumIOService
from ..inflections_package.latin_utils_inflections_package_decn_record_io import DecnRecord,DecnRecordIOService
from ..inflections_package.latin_utils_inflections_package import get_parts_from_string

# --- Logic Implementation ---
logger = logging.getLogger(__name__)

class AdjectiveEntry(BaseModel):
    """
    Expert migration of the Adjective_Entry record from Ada to Python 3.12+.
    Represents the grammatical properties of a Latin adjective.
    """
    model_config = ConfigDict(validate_assignment=True,frozen=True)

    declension: DecnRecord = Field(default_factory=DecnRecord)
    comparison: ComparisonType = Field(default=ComparisonType.X)

class AdjectiveEntryIOService:
    """
    Migration of the Adjective_Entry_IO package body.
    Handles fixed-width string I/O for adjective metadata.
    """

    @staticmethod
    def get_from_string(input_str: str) -> Tuple[AdjectiveEntry,int]:
        """
        Implementation of procedure Get (Item : out Adjective_Entry).
        Parses three integer fields from a string, representing declension, variant, and comparison.
        """
        # The Ada source uses Integer_IO.Get which skips whitespace and reads integers
        # we don't know how much whitespace might be in the string
        ( decl_record,last) = DecnRecordIOService.get_from_string(input_str) 
        parts = get_parts_from_string(input_str,1,last)
        if len(parts) < 1:
            return (AdjectiveEntry(),0);

        
        myentry = AdjectiveEntry(
            declension=decl_record,
            comparison=WhitEnumIOService.from_string(ComparisonType,parts[0][0])
        )
        return (myentry,parts[0][1]);

    @staticmethod
    def put(output: TextIO, item: AdjectiveEntry) -> None:
        """
        Implementation of procedure Put (Item : in Adjective_Entry).
        Writes the adjective properties as formatted integers to the output stream.
        """
        # Ada Integer_IO.Put adds padding based on default field width
        # Using a width of 2 to maintain visual alignment wih the legacy dictionary format
        output.write(f"{DecnRecordIOService.put_to_string(item.declension):>2}")
        output.write(f"{WhitEnumIOService.to_string(ComparisonType,item.comparison):>2}")

    @staticmethod
    def put_to_string(item:AdjectiveEntry) -> str :
        buffer: List[str] = []
        buffer.append(DecnRecordIOService.put_to_string(item.declension))
        buffer.append(f" {WhitEnumIOService.to_string(ComparisonType,item.comparison)}")
        return "".join(buffer);
    @staticmethod
    def from_bytes(data: bytes, offset: int  = 0) -> Tuple[AdjectiveEntry, int]:
        """
        Direct binary structure input. 
        Takes a byte array and an offset, returns the populated object and total bytes read.
        """
        start_offset = offset
        
        decl, bytes_read = DecnRecordIOService.from_bytes(data, offset)
        offset += bytes_read
        
        comp, _ = WhitEnumIOService.from_bytes(ComparisonType, data[offset:])
        offset += 1
        
        return AdjectiveEntry(declension=decl, comparison=comp), (offset - start_offset)

    @staticmethod
    def to_bytes(item: AdjectiveEntry) -> bytes:
        """Direct binary structure output."""
        buffer = bytearray()
        buffer.extend(DecnRecordIOService.to_bytes(item.declension))
        buffer.extend(WhitEnumIOService.to_bytes(item.comparison))
        return bytes(buffer)


# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO
from pydantic import BaseModel

class AdjectiveEntry(BaseModel):
    declension: int
    variant: int
    comparison: int

class AdjectiveEntryIOService:
    @staticmethod
    def get_from_string(input_str: str) -> AdjectiveEntry: ...
    @staticmethod
    def put(output: TextIO, item: AdjectiveEntry) -> None: ...
    @staticmethod
    def get_from_string(input_str: str) -> AdjectiveEntry: ...
    @staticmethod
    def put(output: TextIO, item: AdjectiveEntry) -> None: ...
    """
