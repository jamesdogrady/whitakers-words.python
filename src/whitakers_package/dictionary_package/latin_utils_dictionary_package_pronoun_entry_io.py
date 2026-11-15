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

# --- Dependencies (Imported from previously migrated modules) ---
from ..inflections_package import (
    DecnRecord,DecnRecordIOService
)
from  ..inflections_package.latin_utils_inflections_package import PronounKindType,get_parts_from_string,WhitEnumIOService

logger = logging.getLogger(__name__)
# --- Core Data Model ---

class PronounEntry(BaseModel):
    """
    Expert migration of the Pronoun_Entry record from Ada to Python 3.12+.
    Represents the grammatical properties of a Latin pronoun.
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    declension: DecnRecord = Field(default_factory=DecnRecord)
    kind: PronounKindType = Field(default=PronounKindType.X)

# --- Migration Service ---

class PronounEntryIOService:
    """
    Migration of the Pronoun_Entry_IO package body.
    Handles fixed-width parsing and formatting for pronoun metadata in dictionary files.
    """

    # Width constants based on sub-component IO defaults
    DECN_WIDTH: Final[int] = 2
    KIND_WIDTH: Final[int] = 2

    @staticmethod
    def get_from_string(source: str) -> Tuple[PronounEntry, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Pronoun_Entry; Last : out Integer).
        Parses pronoun metadata from a fixed-width string segment.
        """
        # Note: Ada logic uses a 'Low' offset to track progress through the buffer.
        
        # 1. Parse Declension Record
        # Decn_Record_IO.Get (Source (Low + 1 .. Source'Last), Target.Decl, Low);
        # Assuming DecnRecordIOService exists to handle the specific bits
        ( decl_record,last) = DecnRecordIOService.get_from_string(source) 
        kind_start=last
        parts = get_parts_from_string(source,1,last);
        if  len(parts) == 0  :
            return PronounEntry(),0
        pronoun_kind   = WhitEnumIOService.from_string(PronounKindType,parts[0][0]);
        # Mapping to Enums/Models (Simulation of sub-service calls)
        entry = PronounEntry( declension=decl_record,kind=pronoun_kind)
        
        return entry,parts[0][1]

    @staticmethod
    def put_to_string(item: PronounEntry) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Pronoun_Entry).
        Serializes a PronounEntry into a fixed-width DICTLINE segment.
        """
        # Matches the Ada pattern: Decl + Space + Kind.
        
        # Put Decn_Record
        decl_part = f"{item.declension.to_string():<{PronounEntryIOService.DECN_WIDTH}}"
        
        # Put Pronoun_Kind_Type
        kind_part = f"{WhitEnumIOService.to_string(PronounKindType,item.kind):>{PronounEntryIOService.KIND_WIDTH}}"
        
        result = f"{decl_part} {kind_part}"
        
        # Fill remainder of string with spaces
        # Target (High + 1 .. Target'Last) := (others => ' ');
        return result.ljust(12) 

    @staticmethod
    def put_to_file(file: TextIO, item: PronounEntry) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Pronoun_Entry).
        Writes formatted pronoun metadata to a file stream.
        """
        # Ada: Decn_Record_IO.Put (File, Item.Decl); Put (File, ' '); Pronoun_Kind_Type_IO.Put (File, Item.Kind);
        file.write(f"{item.declension.to_string()} ")
        file.write(f"{WhitEnumIOService.to_string(PronounKindType,item.kind):>{PronounKindType.get_str_width()}}")

    @staticmethod
    def to_bytes(item: PronounEntry) -> bytes:
        """

        Serializes PronounEntry into direct ADA binary layout.
        """
        b_decl = DecnRecordIOService.to_bytes(item.declension)
        b_kind = WhitEnumIOService.to_bytes(item.kind)
        return b_decl + b_kind

    @staticmethod
    def from_bytes(buffer: bytes, offset: int = 0) -> Tuple[PronounEntry, int]:
        """
        Deserializes PronounEntry from direct ADA binary representation.
        Returns a tuple of (PronounEntry, bytes_read).
        """
        current_offset = offset

        decl_record, bytes_read = DecnRecordIOService.from_bytes(buffer, current_offset)
        current_offset += bytes_read

        pronoun_kind, bytes_read = WhitEnumIOService.from_bytes(PronounKindType, buffer, current_offset)
        current_offset += bytes_read

        total_bytes_read = current_offset - offset
        entry = PronounEntry(
            declension=decl_record,
            kind=pronoun_kind
        )
        return entry, total_bytes_read


# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .dictionary_package import PronounEntry

class PronounEntryIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[PronounEntry, int]: ...
    @staticmethod
    def put_to_string(item: PronounEntry) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: PronounEntry) -> None: ...
"""
