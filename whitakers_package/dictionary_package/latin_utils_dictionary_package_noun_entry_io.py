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
from typing import Final, TextIO, Optional, Tuple
from pydantic import BaseModel, Field, ConfigDict
import logging

# --- Dependencies (Imported from previously migrated modules) ---
from ..inflections_package import (
    DecnRecord, 
    DecnRecordIOService, 
)
from ..inflections_package.latin_utils_inflections_package import  GenderType,NounKindType,get_parts_from_string,WhitEnumIOService

logger = logging.getLogger(__name__)
# --- Core Data Model ---

class NounEntry(BaseModel):
    """
    Expert migration of the Noun_Entry record from Ada to Python 3.12+.
    Represents the grammatical properties of a Latin noun.
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    declension: DecnRecord = Field(default_factory=DecnRecord) #[cite: 3273, 3282]
    gender: GenderType = Field(default=GenderType.X) #[cite: 3273, 3283]
    kind: NounKindType = Field(default=NounKindType.X) #[cite: 3274, 3284]

# --- Migration Service ---

class NounEntryIOService:
    """
    Migration of the Noun_Entry_IO package body.
    Handles fixed-width parsing and formatting for noun metadata.
    """

    # Default width based on Decn_Record_IO and Gender_Type_IO requirements
    FIELD_WIDTH: Final[int] = 2

    @staticmethod
    def get_from_string(source: str) -> Tuple[NounEntry, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Noun_Entry; Last : out Integer).
        Parses noun metadata from a fixed-width string segment .
        """
        # Note: The Ada logic uses sequential calls to specific IO packages, each 
        # consuming characters and updating the 'Low' offset #[cite: 3282-3284].
        
        # 1. Parse Decn Record (typically 2 chars)
        ( decl_record,last) = DecnRecordIOService.get_from_string(source) 
        # In a real system, this would call DecnRecordIOService.get(decl_str)
        # Here we simulate the extraction logic seen in the Ada body.
        
        # 2. Parse Gender (1-2 chars)
        #gender_str = source[3:5].strip() #[cite: 3283]
        parts = get_parts_from_string(source,2,last) 
        if ( len(parts) != 2 ) :
            return (NounEntry(),0);

        gender_type  = WhitEnumIOService.from_string(GenderType,parts[0][0]);
        noun_kind   = WhitEnumIOService.from_string(NounKindType,parts[1][0])
        entry = NounEntry( declension=decl_record,gender=gender_type,kind=noun_kind);
        
        # The 'Last' index is determined by the final field read#[cite: 3284].
        return entry, parts[1][1]

    @staticmethod
    def put_to_string(item: NounEntry) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Noun_Entry).
        Formats the NounEntry into a standard DICTLINE segment #[cite: 3285-3292].
        """
        # Matches the Ada pattern of writing records separated by single spaces #[cite: 3287-3290].
        # Each field uses its Default_Width for alignment#[cite: 3286].
        parts = [
            f"{item.declension.to_string():<{NounEntryIOService.FIELD_WIDTH}}", #[cite: 3287]
            f"{WhitEnumIOService.to_string(GenderType,item.gender):>{GenderType.get_str_width()}}", #[cite: 3289]
            f"{WhitEnumIOService.to_string(NounKindType,item.kind):>{NounKindType.get_str_width()}}" #[cite: 3291]
        ]
        
        # The final segment is padded with spaces.
        return " ".join(parts).ljust(12)

    @staticmethod
    def put_to_file(file: TextIO, item: NounEntry) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Noun_Entry).
        Writes formatted noun metadata to a file stream #[cite: 3277-3278].
        """
        # Ada: Put (File, Item.Decl); Put (File, ' '); Put (File, Item.Gender); ... #[cite: 3278]
        file.write(f"{item.declension.to_string()} ")
        file.write(f"{WhitEnumIOService.to_string(GenderType,item.gender):>{GenderType.get_str_width()}}") #[cite: 3289]
        file.write(f"{WhitEnumIOService.to_string(NounKindType,item.kind):>{NounKindType.get_str_width()}}" )#[cite: 3291]

    @staticmethod
    def to_bytes(item: NounEntry) -> bytes:
        """
        Serializes NounEntry into direct ADA binary layout.
        """
        b_decl = DecnRecordIOService.to_bytes(item.declension)
        b_gender = WhitEnumIOService.to_bytes(item.gender)
        b_kind = WhitEnumIOService.to_bytes(item.kind)
        return b_decl + b_gender + b_kind

    @staticmethod
    def from_bytes(buffer: bytes, offset: int = 0) -> Tuple[NounEntry, int]:
        """
        Deserializes NounEntry from direct ADA binary representation.
        Returns a tuple of (NounEntry, bytes_read).
        """
        current_offset = offset

        decl_record, bytes_read = DecnRecordIOService.from_bytes(buffer, current_offset)
        current_offset += bytes_read

        gender_type, bytes_read = WhitEnumIOService.from_bytes(GenderType, buffer, current_offset)
        current_offset += bytes_read

        noun_kind, bytes_read = WhitEnumIOService.from_bytes(NounKindType, buffer, current_offset)
        current_offset += bytes_read

        total_bytes_read = current_offset - offset
        entry = NounEntry(
            declension=decl_record,
            gender=gender_type,
            kind=noun_kind
        )
        return entry, total_bytes_read
# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .dictionary_package import NounEntry

class NounEntryIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[NounEntry, int]: ...
    @staticmethod
    def put_to_string(item: NounEntry) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: NounEntry) -> None: ...
"""
