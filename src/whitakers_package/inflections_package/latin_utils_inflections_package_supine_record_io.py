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
from typing import Final, Optional, TextIO, Tuple, TYPE_CHECKING
from pydantic import BaseModel, Field, ConfigDict

# --- Dependencies (Simulated from Project Context) ---
if TYPE_CHECKING:
    from .latin_utils_inflections_package import SupineRecord, CaseType, NumberType, GenderType
    from .latin_utils_inflections_package_decn_record_io import  DecnRecord

from .latin_utils_inflections_package_decn_record_io import  DecnRecordIOService,DecnRecord
from .latin_utils_inflections_package import  get_parts_from_string, WhitEnumIOService

from .latin_utils_inflections_package import (
     CaseType,NumberType,GenderType,
)

# --- Exceptions ---
class SupineRecord(BaseModel) :
    """
    Expert migration of the Supine_Record from Ada to Python 3.12+.
    Represents the full inflectional identity of a Latin pronoun instance #[cite: 2663-2664].
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    con: DecnRecord = Field(default_factory=DecnRecord, alias="decl")
    of_case: CaseType = Field(default=CaseType.X, alias="of_case")
    number: NumberType = Field(default=NumberType.X)
    gender: GenderType = Field(default=GenderType.X)

class SupineRecordIOError(Exception):
    """Base exception for Supine record I/O operations."""
    pass

# --- Migration Service ---

class SupineRecordIOService:
    """
    Expert migration of Supine_Record_IO.
    Provides serialization and deserialization for Latin supine metadata records.
    """

    # Width constants based on sub-component requirements
    DECN_WIDTH: Final[int] = DecnRecordIOService.DEFAULT_WIDTH
    CASE_WIDTH: Final[int] = CaseType.get_str_width()
    NUM_WIDTH: Final[int] = NumberType.get_str_width()
    GEND_WIDTH: Final[int] = GenderType.get_str_width()
    
    # Total width includes spacers [cite: 5390-5392]
    DEFAULT_WIDTH: Final[int] = DECN_WIDTH + CASE_WIDTH + NUM_WIDTH + GEND_WIDTH + 3

    @classmethod
    def get_from_string(cls, source: str) -> Tuple[SupineRecord, int]:
        """
        Implementation of the Get procedure for strings.
        Parses a fixed-width supine record from the source string.
        """
        
        try:
            # Replicates sequential parsing with spacer handling [cite: 5386-5387]
            low = 0
            
            con, next_pos = DecnRecordIOService.get_from_string(source[low:])
            parts = get_parts_from_string(source,3,next_pos)
            if ( len(parts) != 3 ) :
                return (SupineRecord(), next_pos)
            
            of_case = WhitEnumIOService.from_string(CaseType,parts[0][0])
            
            number = WhitEnumIOService.from_string(NumberType,parts[1][0])
            
            gender =  WhitEnumIOService.from_string(GenderType,parts[2][0])
            
            return SupineRecord(
                con=con,
                of_case=of_case,
                number=number,
                gender=gender
            ), parts[2][1]
            
        except (ValueError, IndexError) as e:
            raise SupineRecordIOError(f"Failed to parse SupineRecord: {e}")

    @classmethod
    def put_to_string(cls, item: SupineRecord) -> str:
        """
        Implementation of the Put procedure for strings [cite: 5390-5393].
        Formats the record into a space-delimited fixed-width string.
        """
        # Logic: Concatenate components with single space separators [cite: 5391]
        parts = [
            DecnRecordIOService.put_to_string(item.con),
            WhitEnumIOService.to_string(CaseType,item.of_case),
            WhitEnumIOService.to_string(NumberType,item.number),
            WhitEnumIOService.to_string(GenderType,item.gender)
        ]
        return " ".join(parts)

    @classmethod
    def read(cls, file: TextIO) -> SupineRecord:
        """Reads a SupineRecord from a text stream [cite: 5385-5387]."""
        line = file.read(cls.DEFAULT_WIDTH)
        if not line:
            raise EOFError("End of file reached while reading SupineRecord")
        record, _ = cls.get(line)
        return record

    @classmethod
    def write(cls, file: TextIO, item: SupineRecord) -> None:
        """Writes a SupineRecord to a text stream [cite: 5390-5392]."""
        file.write(cls.put_to_string(item))
    
    @staticmethod
    def from_bytes(data: bytes) -> Tuple[SupineRecord,int] :
        """
        Deserializes a SupineRecord directly from binary data to support Ada 
        Unchecked_Conversion or Stream_IO binary representations.
        """
        current_idx = 0
        
        con,current_idx  = DecnRecordIOService.from_bytes(data[current_idx : current_idx+8])
        
        case_val,_ = WhitEnumIOService.from_bytes(CaseType, data[current_idx : current_idx+1])
        current_idx += 1
        
        number,_ = WhitEnumIOService.from_bytes(NumberType, data[current_idx : current_idx+1])
        current_idx += 1
        
        gender,_ = WhitEnumIOService.from_bytes(GenderType, data[current_idx : current_idx+1])
        current_idx += 1
        
        return SupineRecord(
            con=con,
            of_case=case_val,
            number=number,
            gender=gender
        ),current_idx

    @staticmethod
    def to_bytes(item: SupineRecord) -> bytes:
        """
        Serializes a SupineRecord directly to binary data.
        """
        buffer = bytearray()
        buffer.extend(DecnRecordIOService.to_bytes(item.con))
        buffer.extend(WhitEnumIOService.to_bytes(item.of_case))
        buffer.extend(WhitEnumIOService.to_bytes(item.number))
        buffer.extend(WhitEnumIOService.to_bytes(item.gender))
        return bytes(buffer)
# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .inflections_package import SupineRecord

class SupineRecordIOService:
    DEFAULT_WIDTH: int
    @classmethod
    def get(cls, source: str) -> Tuple[SupineRecord, int]: ...
    @classmethod
    def put_to_string(cls, item: SupineRecord) -> str: ...
    @classmethod
    def read(cls, file: TextIO) -> SupineRecord: ...
    @classmethod
    def write(cls, file: TextIO, item: SupineRecord) -> None: ...
"""
