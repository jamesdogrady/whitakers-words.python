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
import struct
import logging

# --- Dependencies (Imported from previously migrated modules) ---
from .latin_utils_inflections_package import (
    CaseType, 
    NumberType, 
    GenderType
)

from .latin_utils_inflections_package_decn_record_io import  DecnRecord,DecnRecordIOService
from .latin_utils_inflections_package import  get_parts_from_string, WhitEnumIOService

logger = logging.getLogger(__name__)
# --- Core Data Model ---

class NounRecord(BaseModel):
    """
    Expert migration of the Noun_Record from Ada to Python 3.12+.
    Represents the full inflectional identity of a Latin noun instance#[cite: 1194].
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    declension: DecnRecord = Field(default_factory=DecnRecord, alias="decl") #[cite: 1195]
    nCase: CaseType = Field(default=CaseType.X, alias="of_case") #[cite: 1195]
    number: NumberType = Field(default=NumberType.X) #[cite: 1196]
    gender: GenderType = Field(default=GenderType.X) #[cite: 1196]

# --- Migration Service ---

class NounRecordIOService:
    """
    Migration of the Noun_Record_IO package body.
    Handles fixed-width parsing and formatting for noun inflection metadata#[cite: 1194].
    """

    # Field widths matching legacy IO packages to ensure bit-parity with INFLECT.LAT
    DECN_WIDTH: Final[int] = 2
    CASE_WIDTH: Final[int] = 2
    NUM_WIDTH: Final[int] = 2
    GEND_WIDTH: Final[int] = 2

    @staticmethod
    def get_from_string(source: str) -> Tuple[NounRecord, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Noun_Record; Last : out Integer).
        Sequentially parses declension, case, number, and gender fields .
        """
        declension,last  = DecnRecordIOService.get_from_string(source)
        # Note: Ada logic tracks a 'Low' offset through the string buffer #[cite: 1204-1205].
        
        parts = get_parts_from_string(source,3,last) 
        if ( len(parts) != 3 ) :
            return (NounRecord(),0);

        # Low := Low + 1; #[cite: 1205]
        case_segment = parts[0][0]
        
        # 3. Skip Spacer and Parse Number
        # Low := Low + 1; #[cite: 1206]
        num_segment = parts[1][0]
        
        # 4. Skip Spacer and Parse Gender
        # Low := Low + 1; #[cite: 1207]
        gend_segment = parts[2][0]

        # Construct record (Assuming sub-service conversion logic)
        target = NounRecord(
            decl = declension,
            of_case =WhitEnumIOService.from_string(CaseType,case_segment),
            number=WhitEnumIOService.from_string(NumberType,num_segment), 
            gender=WhitEnumIOService.from_string(GenderType,gend_segment) 
        )

        return target, parts[2][1]#[cite: 1208]

    @staticmethod
    def put_to_string(item: NounRecord, buffer_length: int = 20) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Noun_Record).
        Serializes a NounRecord into a fixed-width segment with space delimiters #[cite: 1209-1218].
        """
        # Replicates sequential field + space assignment #[cite: 1210-1216]
        parts = [
            f"{DecnRecordIOService.put_to_string(item.declension):<{NounRecordIOService.DECN_WIDTH}}", #[cite: 1211]
            f"{WhitEnumIOService.to_string(CaseType,item.nCase):>{CaseType.get_str_width()}}", #[cite: 1212]
            f"{WhitEnumIOService.to_string(NumberType,item.number):>{NumberType.get_str_width()}}", #[cite: 1214]
            f"{WhitEnumIOService.to_string(GenderType,item.gender):>{GenderType.get_str_width()}}" #[cite: 1216]
        ]
        
        # Assemble with single spaces #[cite: 1212, 1213, 1215]
        result = " ".join(parts)
        
        # Fill remainder of string with spaces 
        # Target (High + 1 .. Target'Last) := (others => ' ');
        return result.ljust(buffer_length)

    @staticmethod
    def put_to_file(file: TextIO, item: NounRecord) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Noun_Record).
        Writes formatted noun metadata directly to a file stream #[cite: 1200-1202].
        """
        # Ada: Decn_Record_IO.Put(File, Item.Decl); Put(File, ' '); Case_Type_IO.Put(File, Item.Of_Case); ... #[cite: 1200-1201]
        file.write(f"{DecnRecordIOService.put_to_string(item.declension):<{NounRecordIOService.DECN_WIDTH}}") #[cite: 1211]
        file.write(f"{WhitEnumIOService.to_string(CaseType,item.nCase):>{CaseType.get_str_width()}}") #[cite: 1201]
        file.write(f"{WhitEnumIOService.to_string(NumberType,item.number):>{NumberType.get_str_width()}}") #[cite: 1201]
        file.write(f"{WhitEnumIOService.to_string(GenderType,item.gender.value):>{GenderType.get_str_width()}}") #[cite: 1202]
    @staticmethod
    def to_bytes(item: NounRecord) -> bytes:
        """
        Serializes record to binary for direct ADA compatibility.
        Format: Declension(2B) + Case(1B) + Num(1B) + Gend(1B)
        """
        # Assumes enums are mapped to their byte-equivalent ASCII values
        decn_bytes = DecnRecordIOService.to_bytes(item.declension)
        case_bytes = WhitEnumIOService.to_bytes(item.nCase)
        num_bytes = WhitEnumIOService.to_bytes(item.number)
        gender_bytes = WhitEnumIOService.to_bytes(item.gender)
        return decn_bytes + case_bytes + num_bytes + gender_bytes 

    @staticmethod
    def from_bytes(data: bytes) -> Tuple[NounRecord,int]:
        """
        Deserializes from binary ADA structure.
        """
        decl_b = data[:8]
        case_b = data[8:9]
        num_b = data[9:10]
        gend_b = data[10:11]
        return NounRecord(
            decl =DecnRecordIOService.from_bytes(decl_b)[0],
            of_case=WhitEnumIOService.from_bytes(CaseType, case_b)[0],
            number=WhitEnumIOService.from_bytes(NumberType, num_b)[0],
            gender=WhitEnumIOService.from_bytes(GenderType, gend_b)[0]
        ),11
# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .inflections_package import NounRecord

class NounRecordIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[NounRecord, int]: ...
    @staticmethod
    def put_to_string(item: NounRecord, buffer_length: int = 20) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: NounRecord) -> None: ...
"""
