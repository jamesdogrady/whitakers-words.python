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
logger = logging.getLogger(__name__)

# --- Dependencies (Imported from previously migrated inflections module) ---
from .latin_utils_inflections_package import (
    CaseType,
    NumberType,
    GenderType,
    NumeralSortType,
    WhitEnumIOService
)

from .latin_utils_inflections_package_decn_record_io import  DecnRecord,DecnRecordIOService
from .latin_utils_inflections_package import  get_parts_from_string
# --- Core Data Model ---

class NumeralRecord(BaseModel):
    """
    Expert migration of the Numeral_Record from Ada to Python 3.12+.
    Represents the full inflectional identity of a Latin numeral instance .
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    declension: DecnRecord= Field(default_factory=DecnRecord, alias="decl")
    case: CaseType = Field(default=CaseType.X, alias="of_case")
    number: NumberType = Field(default=NumberType.X)
    gender: GenderType = Field(default=GenderType.X)
    sort: NumeralSortType = Field(default=NumeralSortType.X)

# --- Migration Service ---

class NumeralRecordIOService:
    """
    Migration of the Numeral_Record_IO package body.
    Handles fixed-width parsing and formatting for numeral inflection metadata#[cite: 2493].
    """

    # Field widths matching legacy IO packages to ensure bit-parity with INFLECT.LAT
    DECN_WIDTH: Final[int] = 3
    CASE_WIDTH: Final[int] = 2
    NUM_WIDTH: Final[int] = 2
    GEND_WIDTH: Final[int] = 2
    SORT_WIDTH: Final[int] = 2

    @staticmethod
    def get_from_string(source: str) -> Tuple[NumeralRecord, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Numeral_Record; Last : out Integer).
        Sequentially parses declension, case, number, gender, and sort fields .
        """
        # Note: Ada logic tracks a 'Low' offset through the string buffer #[cite: 2505-2506].
       # 1. Parse Conjugation (Mapped to DecnRecord) #[cite: 2468]
        con, low = DecnRecordIOService.get_from_string(source)
        
        # 2. Skip Spacer and Parse Case #[cite: 2469]
        parts = get_parts_from_string(source,4,low)
        if ( len(parts) != 4 ) :
            return(VparRecord(),low)
        case_segment = parts[0][0]
        
        # 3. Skip Spacer and Parse Number #[cite: 2470]
        num_segment = parts[1][0]
        
        # 4. Skip Spacer and Parse Gender #[cite: 2471]
        gend_segment = parts[2][0]
        sort_segment=parts[3][0]

        # Construct record. Conversion/Enum lookup assumes standard integer codes.
        target = NumeralRecord(
            # declension=DeclensionRecordIOService.get_from_string(decl_segment),
            decl=con,
            of_case=WhitEnumIOService.from_string(CaseType,case_segment),
            number=WhitEnumIOService.from_string(NumberType,num_segment),
            gender=WhitEnumIOService.from_string(GenderType,gend_segment),
            sort=WhitEnumIOService.from_string(NumeralSortType,sort_segment) 
        )

        return target, parts[3][1]

    @staticmethod
    def put_to_string(item: NumeralRecord, buffer_length: int = 20) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Numeral_Record).
        Serializes a NumeralRecord into a fixed-width segment with space delimiters #[cite: 2511-2521].
        """
        # Replicates sequential field + space assignment #[cite: 2512-2520]
        parts = [
            f"{DecnRecordIOService.put_to_string(item.declension):<{NumeralRecordIOService.DECN_WIDTH}}",
            f"{WhitEnumIOService.to_string(CaseType,item.case):>{CaseType.get_str_width()}}",
            f"{WhitEnumIOService.to_string(NumberType,item.number):>{NumberType.get_str_width()}}",
            f"{WhitEnumIOService.to_string(GenderType,item.gender):>{GenderType.get_str_width()}}",
            f"{WhitEnumIOService.to_string(NumeralSortType,item.sort):>{NumeralSortType.get_str_width()}}"
        ]
        
        # Assemble with single spaces #[cite: 2514, 2515, 2517, 2519]
        result = " ".join(parts)
        
        # Fill remainder of string with spaces to maintain column alignment #[cite: 2521]
        # Target (High + 1 .. Target'Last) := (others => ' ');
        return result.ljust(buffer_length)

    @staticmethod
    def put_to_file(file: TextIO, item: NumeralRecord) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Numeral_Record).
        Writes formatted numeral metadata directly to a file stream #[cite: 2500-2502].
        """
        # Ada: Decn_Record_IO.Put(File, Item.Decl); Put(File, ' '); Case_Type_IO.Put(File, Item.Of_Case); ... #[cite: 2500-2501]
        file.write(f"{DecnRecordIOService.put_to_string(item.declension):<{NumeralRecordIOService.DECN_WIDTH}}")
        file.write(f"{WhitEnumIOService.to_string(CaseType,item.case):>{CaseType.get_str_width()}}")
        file.write(f"{WhitEnumIOService.to_string(NumberType,item.number):>{NumberType.get_str_width()}}")
        file.write(f"{WhitEnumIOService.to_string(GenderType,item.gender):>{GenderType.get_str_width()}}")
        file.write(f"{WhitEnumIOService.to_string(NumeralSortType,item.sort):>{NumeralSortType.get_str_width()}}")

    @staticmethod
    def to_bytes(item: NumeralRecord) -> bytes:
        """
        Serializes record to binary for direct ADA compatibility.
        Format: Declension(2B) + Case(1B) + Num(1B) + Gend(1B)
        """
        # Assumes enums are mapped to their byte-equivalent ASCII values
        decn_bytes = DecnRecordIOService.to_bytes(item.declension)
        case_bytes = WhitEnumIOService.to_bytes(item.case)
        num_bytes = WhitEnumIOService.to_bytes(item.number)
        gender_bytes = WhitEnumIOService.to_bytes(item.gender)
        sort_bytes = WhitEnumIOService.to_bytes(item.sort)
        return decn_bytes + case_bytes + num_bytes + gender_bytes  + sort_bytes

    @staticmethod
    def from_bytes(data: bytes) -> Tuple[NumeralRecord, int]:
        """
        Deserializes from binary ADA structure.
        """
        decl_b = data[:8]
        case_b = data[8:9]
        num_b = data[9:10]
        gend_b = data[10:11]
        sort_b = data[11:12]
        return (NumeralRecord(
            decl =DecnRecordIOService.from_bytes(decl_b)[0],
            of_case=WhitEnumIOService.from_bytes(CaseType, case_b)[0],
            number=WhitEnumIOService.from_bytes(NumberType, num_b)[0],
            gender=WhitEnumIOService.from_bytes(GenderType, gend_b)[0],
            sort=WhitEnumIOService.from_bytes(NumeralSortType,sort_b)[0]
        ), 12)
# --- Public API Stub (.pyi equivalent) ---
# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .inflections_package import NumeralRecord

class NumeralRecordIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[NumeralRecord, int]: ...
    @staticmethod
    def put_to_string(item: NumeralRecord, buffer_length: int = 20) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: NumeralRecord) -> None: ...
"""
