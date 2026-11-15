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

# --- Dependencies (Imported from previously migrated modules) ---
from .latin_utils_inflections_package import (
    CaseType, 
    NumberType, 
    GenderType,
    WhitEnumIOService
)
from .latin_utils_inflections_package_decn_record_io import  DecnRecord
from ..inflections_package import DecnRecordIOService
#from ..dictionary_package import latin_utils_dictionary_package_kind_entry_io
from ..inflections_package.latin_utils_inflections_package import get_parts_from_string

# --- Core Data Model ---

class PropackRecord(BaseModel):
    """
    Expert migration of the Propack_Record from Ada to Python 3.12+.
    Represents the full inflectional identity of a Latin pronoun package instance#[cite: 2739, 2740].
    
    This record captures the declension, case, number, and gender which 
    characterize an enclitic-combined pronoun form #[cite: 2725-2726].
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    declension: DecnRecord = Field(default_factory=DecnRecord, alias="decl") #[cite: 2739, 2749]
    case: CaseType = Field(default=CaseType.X, alias="of_case") #[cite: 2739, 2750]
    number: NumberType = Field(default=NumberType.X) #[cite: 2740, 2751]
    gender: GenderType = Field(default=GenderType.X) #[cite: 2740, 2752]

# --- Migration Service ---

class PropackRecordIOService:
    """
    Migration of the Propack_Record_IO package body.
    Handles fixed-width parsing and formatting for pronoun package inflection metadata #[cite: 2725-2726].
    """

    # Field widths matching legacy IO packages to ensure bit-parity with INFLECT.LAT
    DECN_WIDTH: Final[int] = 2
    CASE_WIDTH: Final[int] = 2
    NUM_WIDTH: Final[int] = 2
    GEND_WIDTH: Final[int] = 2

    @staticmethod
    def get_from_string(source: str) -> Tuple[PropackRecord, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Propack_Record; Last : out Integer).
        Sequentially parses declension, case, number, and gender fields from a string segment #[cite: 2748-2753].
        """
        # Note: Ada logic tracks a 'Low' offset through the string buffer #[cite: 2748-2749].
        declension,low = DecnRecordIOService.get_from_string(source);
        parts = get_parts_from_string(source,3,low)
        if ( len(parts) < 3 ) :
            return (PropackRecord(),0);

        pCase =  WhitEnumIOService.from_string(CaseType,parts[0][0])
        pNum = WhitEnumIOService.from_string(NumberType,parts[1][0])
        pGender = WhitEnumIOService.from_string(GenderType,parts[2][0])
        
        target = PropackRecord(
            declension=declension,
            case=pCase,
            number=pNum,
            gender=pGender
        )

        # Return the record and the 'Last' position consumed#[cite: 2752].
        return target, parts[2][1]

    @staticmethod
    def put_to_string(item: PropackRecord, buffer_length: int = 20) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Propack_Record).
        Serializes a PropackRecord into a fixed-width segment with space delimiters #[cite: 2753-2762].
        """
        # Replicates sequential field + space assignment #[cite: 2755-2760]
        # Uses explicit spacers (' ') between each field#[cite: 2756, 2757, 2759].
        parts = [
            f"{item.declension.to_string():<{PropackRecordIOService.DECN_WIDTH}}",
            f"{WhitEnumIOService.to_string(CaseType,item.case):>{CaseType.get_str_width()}}",
            f"{WhitEnumIOService.to_string(NumberType,item.number):>{NumberType.get_str_width()}}",
            f"{WhitEnumIOService.to_string(GenderType,item.gender):>{GenderType.get_str_width()}}"
        ]
        
        # Assemble with single spaces as spacers
        result = " ".join(parts)
        
        # Fill remainder of target string with spaces to maintain column alignment#[cite: 2761].
        # Target (High + 1 .. Target'Last) := (others => ' ');
        return result.ljust(buffer_length)

    @staticmethod
    def put_to_file(file: TextIO, item: PropackRecord) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Propack_Record).
        Writes formatted propack metadata directly to a file stream #[cite: 2744-2746].
        """
        # Ada logic: Put(File, Item.Decl); Put(File, ' '); Put(File, Item.Of_Case); ... #[cite: 2745, 2746]
        file.write(f"{item.declension.to_string()} ")
        file.write(    f"{WhitEnumIOService.to_string(CaseType,item.case):>{CaseType.get_str_width()}}")
        file.write(f"{WhitEnumIOService.to_string(NumberType,item.number):>{NumberType.get_str_width()}}")
        file.write(f"{WhitEnumIOService.to_string(GenderType,item.gender):>{GenderType.get_str_width()}}")


    @staticmethod
    def to_bytes(item: PropackRecord) -> bytes:
        """
        Serializes the record into an Ada-compatible binary struct representation.
        Format uses native size unsigned chars ('B') representing enumeration positional values.
        *Note: Depending on DecnRecord internal complexity, its byte generation should be delegated to its service.*
        """
        decn_bytes = DecnRecordIOService.to_bytes(item.declension);
        case_bytes = WhitEnumIOService.to_bytes(item.case)
        num_bytes = WhitEnumIOService.to_bytes(item.number)
        gender_bytes = WhitEnumIOService.to_bytes(item.gender)
        
        return decn_bytes + case_bytes + num_bytes + gender_bytes 

    @staticmethod
    def from_bytes(data: bytes) -> Tuple[PropackRecord, int]:
        """
        Deserializes binary data back into the PropackRecord.
        """
        decl_b = data[:8]
        case_b = data[8:9]
        num_b = data[9:10]
        gend_b = data[10:11]
        return PropackRecord(
            declension=DecnRecordIOService.from_bytes(decl_b)[0],
            case=WhitEnumIOService.from_bytes(CaseType, case_b)[0],
            number=WhitEnumIOService.from_bytes(NumberType, num_b)[0],
            gender=WhitEnumIOService.from_bytes(GenderType, gend_b)[0]
        ),11
# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .inflections_package import PropackRecord

class PropackRecordIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[PropackRecord, int]: ...
    @staticmethod
    def put_to_string(item: PropackRecord, buffer_length: int = 20) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: PropackRecord) -> None: ...
"""
