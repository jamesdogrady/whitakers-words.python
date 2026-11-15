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


# --- Dependencies (Imported from previously migrated Inflections_Package) ---
from .latin_utils_inflections_package import (
    CaseType,
    NumberType,
    GenderType,
    ComparisonType,
    WhitEnumIOService
)

from .latin_utils_inflections_package_decn_record_io import  DecnRecord,DecnRecordIOService
from .latin_utils_inflections_package import  get_parts_from_string

logger = logging.getLogger(__name__)

# --- Core Data Model ---

class AdjectiveRecord(BaseModel):
    """
    Expert migration of the Adjective_Record from Ada to Python 3.12+.
    Represents the full inflectional identity of a Latin adjective instance #[cite: 2596-2598].
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    declension: DecnRecord = Field(default_factory=DecnRecord) ##[cite: 2610]
    case: CaseType = Field(default=CaseType.X, alias="of_case") ##[cite: 2610]
    number: NumberType = Field(default=NumberType.X) ##[cite: 2611]
    gender: GenderType = Field(default=GenderType.X) ##[cite: 2611]
    comparison: ComparisonType = Field(default=ComparisonType.X) ##[cite: 2612]

# --- Migration Service ---

class AdjectiveRecordIOService:
    """
    Migration of the Adjective_Record_IO package body.
    Handles fixed-width parsing and formatting for adjective inflection metadata.
    """

    # Width constants based on sub-component IO defaults (e.g., Decn_Record_IO.Default_Width)
    # These ensure bit-parity with Whitaker's text-based inflection tables.
    DECN_WIDTH: Final[int] = 2
    CASE_WIDTH: Final[int] = 2
    NUM_WIDTH: Final[int] = 2
    GEND_WIDTH: Final[int] = 2
    COMP_WIDTH: Final[int] = 2

    BIN_FORMAT: Final[str] = ">BBBB" 
    @staticmethod
    def get_from_string(source: str) -> Tuple[AdjectiveRecord, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Adjective_Record; Last : out Integer).
        Sequentially parses inflection fields separated by single-character spacers #[cite: 2621-2626].
        """
        # Note: Ada logic tracks a 'Low' offset through the string buffer #[cite: 2621-2622].
        
        # 1. Parse Declension Record (typically 2 chars)
        decl_segment = source[0:2]
        decn_rec,last  = DecnRecordIOService.get_from_string(source)
        last_idx = last;

        parts = get_parts_from_string(source,4,last);
        if ( len(parts) != 4 ) :
            return(AdjectiveRecord(),last_idx)
        
        # 2. Skip Spacer and Parse Case
        # Low := Low + 1; #[cite: 2622]
        case_segment =parts[0][0]
        
        # 3. Skip Spacer and Parse Number
        # Low := Low + 1; #[cite: 2624]
        num_segment = parts[1][0]
        
        # 4. Skip Spacer and Parse Gender
        # Low := Low + 1; #[cite: 2625]
        gend_segment = parts[2][0]
        
        # 5. Skip Spacer and Parse Comparison
        # Comparison_Type_IO.Get (..., Last); #[cite: 2626]
        comp_segment = parts[3][0]

        # Construct record (Assuming sub-service integer-to-enum conversion)
        target = AdjectiveRecord(
            declension=decn_rec,
            of_case=WhitEnumIOService.from_string(CaseType,case_segment),
            number=WhitEnumIOService.from_string(NumberType,num_segment),
            gender=WhitEnumIOService.from_string(GenderType,gend_segment),
            comparison=WhitEnumIOService.from_string(ComparisonType,comp_segment)
        )

        return target, parts[3][1]

    @staticmethod
    def put_to_string(item: AdjectiveRecord) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Adjective_Record).
        Serializes an AdjectiveRecord into a fixed-width segment with space delimiters #[cite: 2627-2636].
        """
        # Replicates sequential field + space assignment #[cite: 2628-2635]
        parts = [
            f"{DecnRecordIOService.put_to_string(item.declension):<{AdjectiveRecordIOService.DECN_WIDTH}}", ##[cite: 2629]
            f"{WhitEnumIOService.to_string(CaseType,item.case):>{CaseType.get_str_width()}}", ##[cite: 2630]
            f"{WhitEnumIOService.to_string(NumberType,item.number):>{NumberType.get_str_width()}}", #cite: 2632]
            f"{WhitEnumIOService.to_string(GenderType,item.gender):>{GenderType.get_str_width()}}", ##[cite: 2634]
            f"{WhitEnumIOService.to_string(ComparisonType,item.comparison):>{ComparisonType.get_str_width()}}" ##[cite: 2636]
        ]
        
        # Assemble with single spaces
        result = " ".join(parts)
        
        # Fill remainder of string with spaces #[cite: 2637]
        # Target (High + 1 .. Target'Last) := (others => ' ');
        return result.ljust(20)

    @staticmethod
    def put_to_file(file: TextIO, item: AdjectiveRecord) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Adjective_Record).
        Writes formatted adjective metadata directly to a file stream #[cite: 2616-2618].
        """
        # Ada: Decn_Record_IO.Put(File, Item.Decl); Put(File, ' '); Case_Type_IO.Put(File, Item.Of_Case); ... #[cite: 2616-2618]
        file.write(f"{DecnRecordIOService.put_to_string(item.declension):<{AdjectiveRecordIOService.DECN_WIDTH}}") ##[cite: 2629]
        file.write(f"{item.declension.to_string()} ") ##[cite: 2616-2617]
        file.write(f"{WhitEnumIOService.to_string(CaseType,item.case):>{CaseType.get_str_width()}}") ##[cite: 2617]
        file.write(f"{WhitEnumIOService.to_string(NumberType,item.number):>{NumberType.get_str_width()}}") ##[cite: 2617]
        file.write(f"{WhitEnumIOService.to_string(GenderType,item.gender):>{GenderType.get_str_width()}}")
        file.write(f"{WhitEnumIOService.to_string(ComparisonType,item.comparison):>{ComparisonType.get_str_width()}}") ##[cite: 2618]
    
    @staticmethod
    def to_bytes(item: AdjectiveRecord) -> bytes :
        """
        Serializes the AdjectiveRecord into a raw byte structure for Ada memory parity.
        """
        # Serialize DecnRecord separately then pack enumeration indices 
        decn_bytes =DecnRecordIOService.to_bytes( item.declension)
        case_bytes = WhitEnumIOService.to_bytes(item.case)
        num_bytes = WhitEnumIOService.to_bytes(item.number)
        gender_bytes = WhitEnumIOService.to_bytes(item.gender)
        comp_bytes = WhitEnumIOService.to_bytes(item.comparison)
        
        return decn_bytes + case_bytes + num_bytes + gender_bytes + comp_bytes

    @staticmethod
    def from_bytes(data: bytes) -> Tuple[AdjectiveRecord,int]:
        """
        Deserializes raw bytes directly into an AdjectiveRecord.
        Requires DecnRecord.from_bytes() exact length for slicing.
        """
        DECN_LEN = 8
        
        decn_rec, _ = DecnRecordIOService.from_bytes(data[:DECN_LEN])
        
        case_bytes = data[DECN_LEN : DECN_LEN+1]
        num_bytes = data[DECN_LEN+1 : DECN_LEN+2]
        gender_bytes = data[DECN_LEN+2 : DECN_LEN+3]
        comp_bytes = data[DECN_LEN+3 : DECN_LEN+4]
        
        return (AdjectiveRecord(
            declension=decn_rec,
            of_case=WhitEnumIOService.from_bytes(CaseType, case_bytes)[0],
            number=WhitEnumIOService.from_bytes(NumberType, num_bytes)[0],
            gender=WhitEnumIOService.from_bytes(GenderType, gender_bytes)[0],
            comparison=WhitEnumIOService.from_bytes(ComparisonType, comp_bytes)[0]),DECN_LEN+4
        )

# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .inflections_package import AdjectiveRecord

class AdjectiveRecordIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[AdjectiveRecord, int]: ...
    @staticmethod
    def put_to_string(item: AdjectiveRecord) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: AdjectiveRecord) -> None: ...
"""
