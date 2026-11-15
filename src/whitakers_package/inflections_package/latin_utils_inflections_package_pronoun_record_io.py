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
    GenderType
)
from .latin_utils_inflections_package_decn_record_io import  DecnRecord,DecnRecordIOService
from .latin_utils_inflections_package import  get_parts_from_string, WhitEnumIOService

# --- Core Data Model ---

class PronounRecord(BaseModel):
    """
    Expert migration of the Pronoun_Record from Ada to Python 3.12+.
    Represents the full inflectional identity of a Latin pronoun instance #[cite: 2663-2664].
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    declension: DecnRecord = Field(default_factory=DecnRecord, alias="decl")
    case: CaseType = Field(default=CaseType.X, alias="of_case")
    number: NumberType = Field(default=NumberType.X)
    gender: GenderType = Field(default=GenderType.X)

# --- Migration Service ---

class PronounRecordIOService:
    """
    Migration of the Pronoun_Record_IO package body.
    Handles fixed-width parsing and formatting for pronoun inflection metadata#[cite: 2649, 2662].
    """

    # Field widths matching legacy IO packages to ensure bit-parity with INFLECT.LAT
    DECN_WIDTH: Final[int] = 2
    CASE_WIDTH: Final[int] = 2
    NUM_WIDTH: Final[int] = 2
    GEND_WIDTH: Final[int] = 2

    @staticmethod
    def get_from_string(source: str) -> Tuple[PronounRecord, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Pronoun_Record; Last : out Integer).
        Sequentially parses declension, case, number, and gender fields .
        """
          # 1. Parse Conjugation (Mapped to DecnRecord) #[cite: 2468]
        con, low = DecnRecordIOService.get_from_string(source)
        
        # 2. Skip Spacer and Parse Case #[cite: 2469]
        parts = get_parts_from_string(source,3,low)
        if ( len(parts) != 3 ) :
            return(VparRecord(),low)
        case_segment = parts[0][0]
        case = WhitEnumIOService.from_string(CaseType,case_segment) 
        
        # 3. Skip Spacer and Parse Number #[cite: 2470]
        num_segment = parts[1][0]
        number = WhitEnumIOService.from_string(NumberType,num_segment)
        
        # 4. Skip Spacer and Parse Gender #[cite: 2471]
        gend_segment = parts[2][0]
        gender = WhitEnumIOService.from_string(GenderType,gend_segment) 

        # Construct record. Conversion/Enum lookup assumes standard Whitaker integer codes.
        target = PronounRecord(
            # declension=DecnRecordIOService.get_from_string(decl_segment),
            decl = con,
            of_case=case,
            number=number,
            gender=gender
        )

        return target, parts[2][1]

    @staticmethod
    def put_to_string(item: PronounRecord, buffer_length: int = 20) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Pronoun_Record).
        Serializes a PronounRecord into a fixed-width segment with space delimiters #[cite: 2677-2686].
        """
        # Replicates sequential field + space assignment #[cite: 2678-2684]
        parts = [
            f"{DecnRecordIOService.put_to_string(item.declension):<{PronounRecordIOService.DECN_WIDTH}}",
            f"{WhitEnumIOService.to_string(CaseType,item.case):>{CaseType.get_str_width()}}",
            f"{WhitEnumIOService.to_string(NumberType,item.number):>{NumberType.get_str_width()}}",
            f"{WhitEnumIOService.to_string(GenderType,item.gender):>{GenderType.get_str_width()}}"
        ]
        
        # Assemble with single spaces #[cite: 2680, 2681, 2683]
        result = " ".join(parts)
        
        # Fill remainder of string with spaces 
        # Target (High + 1 .. Target'Last) := (others => ' ');
        return result.ljust(buffer_length)

    @staticmethod
    def put_to_file(file: TextIO, item: PronounRecord) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Pronoun_Record).
        Writes formatted pronoun metadata directly to a file stream #[cite: 2668-2670].
        """
        # Ada: Decn_Record_IO.Put(File, Item.Decl); Put(File, ' '); Case_Type_IO.Put(File, Item.Of_Case); ... #[cite: 2668-2669]
        file.write(f"{item.declension.to_string()} ")
        file.write(f"{DecnRecordIOService.put_to_string(item.declension):<{PronounRecordIOService.DECN_WIDTH}}")
        file.write(f"{WhitEnumIOService.to_string(CaseType,item.case):>{CaseType.get_str_width()}}")
        file.write(f"{WhitEnumIOService.to_string(NumberType,item.number):>{NumberType.get_str_width()}}")
        file.write(    f"{WhitEnumIOService.to_string(GenderType,item.gender):>{GenderType.get_str_width()}}")

    @staticmethod
    def from_bytes(data: bytes) -> Tuple[PronounRecord, int]:
        """
        Deserializes binary data into a PronounRecord.
        Assumes 1 byte integer mappings for Ada enumeration representations.
        """
        declension, _ = DecnRecordIOService.from_bytes(data[:8])
        
        case_bytes = data[8:9]
        num_bytes = data[9:10]
        gender_bytes = data[10:11]
        
        return PronounRecord(
            decl=declension,
            of_case=WhitEnumIOService.from_bytes(CaseType, case_bytes)[0],
            number=WhitEnumIOService.from_bytes(NumberType, num_bytes)[0],
            gender=WhitEnumIOService.from_bytes(GenderType, gender_bytes)[0]
        ),11

    @staticmethod
    def to_bytes(item: PronounRecord) -> bytes:
        """
        Serializes a PronounRecord directly to binary format matching Ada structure.
        """
        """
        Serializes record to binary for direct ADA compatibility.
        Format: Declension(2B) + Case(1B) + Num(1B) + Gend(1B)
        """
        decn_bytes = DecnRecordIOService.to_bytes(item.declension);
        case_bytes = WhitEnumIOService.to_bytes(item.case)
        num_bytes = WhitEnumIOService.to_bytes(item.number)
        gender_bytes = WhitEnumIOService.to_bytes(item.gender)
        
        return decn_bytes + case_bytes + num_bytes + gender_bytes 
# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .inflections_package import PronounRecord

class PronounRecordIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[PronounRecord, int]: ...
    @staticmethod
    def put_to_string(item: PronounRecord, buffer_length: int = 20) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: PronounRecord) -> None: ...
"""
