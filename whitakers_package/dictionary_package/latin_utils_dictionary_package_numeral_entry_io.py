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
from typing import Final, TextIO, Tuple
import struct
from pydantic import BaseModel, Field, ConfigDict

# --- Dependencies (Imported from previously migrated modules) ---
from ..inflections_package import DecnRecord,DecnRecordIOService

from ..inflections_package.latin_utils_inflections_package import NumeralSortType,get_parts_from_string
from ..inflections_package.latin_utils_inflections_package import WhitEnumIOService
# --- Core Data Model ---

class NumeralEntry(BaseModel):
    """
    Expert migration of the Numeral_Entry record from Ada to Python 3.12+.
    Represents the grammatical properties and numeric value of a Latin numeral #[cite: 3329-3332].
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    declension: DecnRecord = Field(default_factory=DecnRecord)
    sort: NumeralSortType = Field(default=NumeralSortType.X)
    value: int = Field(default=0, ge=0)

# --- Migration Service ---

class NumeralEntryIOService:
    """
    Migration of the Numeral_Entry_IO package body.
    Handles fixed-width parsing and formatting for numeral metadata #[cite: 3342-3344].
    """

    # Corresponds to Num_Out_Size in the Ada body 
    NUM_OUT_SIZE: Final[int] = 5
    
    # Standard width for single-character spacers/delimiters
    SPACER_WIDTH: Final[int] = 1
    DEFAULT_WIDTH: Final[int]  = 12

    @staticmethod
    def get_from_string(source: str) -> Tuple[NumeralEntry, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Numeral_Entry; Last : out Integer).
        Decomposes a fixed-width string segment into a NumeralEntry #[cite: 3353-3357].
        """
        # Note: Ada implementation uses a 'Low' offset to track progress through the buffer #[cite: 3353-3354].
        
        # 1. Parse Decn Record (typically using Decn_Record_IO)
        # We simulate the offset logic: Low is updated after each field #[cite: 3354-3356].
        # Assuming Decn_Record_IO.Default_Width is 2
        decn_record ,last = DecnRecordIOService.get_from_string(source)
        parts = get_parts_from_string(source,2,last);
        if ( len(parts) != 2 ) :
            return(NumeralEntry(),0);
        
        # 2. Skip Spacer and Parse Numeral Sort Type
        # Assuming Numeral_Sort_Type_IO.Default_Width is 1
        sort_str = parts[0][0]
        
        # 3. Skip Spacer and Parse Integer Value
        # Uses Ada.Integer_Text_IO.Get which reads until the end of the integer segment.
        value_str = parts[1][0]
        
        # Construct record (actual conversion logic delegated to specific type services in full system)
        entry = NumeralEntry(
            declension=decn_record,
            sort = WhitEnumIOService.from_string(NumeralSortType,sort_str),
            value=int(value_str)
        )
        
        # Return the record and the 'Last' position consumed.
        return entry, parts[1][1]

    @staticmethod
    def put_to_string(item: NumeralEntry) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Numeral_Entry).
        Serializes a NumeralEntry into a fixed-width DICTLINE segment #[cite: 3357-3364].
        """
        # Mirroring the Ada logic: Decl + Space + Sort + Space + Value (Width 5) #[cite: 3358-3363].
        
        # Assuming .to_string() methods provide fixed-width representations
        decl_part = f"{item.declension.to_string():<2}"
        sort_part = f"{WhitEnumIOService.to_string(NumeralSortType,item.sort):>1}"
        # Numeric value is right-justified to Num_Out_Size #[cite: 3362-3363].
        value_part = f"{item.value:>{NumeralEntryIOService.NUM_OUT_SIZE}}"
        
        result = f"{decl_part} {sort_part} {value_part}"
        
        # Fill remainder of string with spaces as per Ada 'others => ' ''#[cite: 3364].
        return result.ljust(12)

    @staticmethod
    def put_to_file(file: TextIO, item: NumeralEntry) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Numeral_Entry).
        Writes formatted numeral metadata to a file stream #[cite: 3349-3350].
        """
        # Ada: Put(File, Item.Decl); Put(File, ' '); Put(File, Item.Sort); ... #[cite: 3350]
        file.write(f"{item.declension.to_string()} ")
        file.write( f"{WhitEnumIOService.to_string(NumeralSortType,item.sort):>1}")
        # Writing integer with specific width#[cite: 3350].
        file.write(f"{item.value:>{NumeralEntryIOService.NUM_OUT_SIZE}}")

    
    @staticmethod
    def from_bytes(data: bytes, offset: int = 0) -> Tuple[NumeralEntry, int]:
        """
        Deserializes a NumeralEntry from binary structure layout mapping Ada records.
        """
        decn_record, offset = DecnRecordIOService.from_bytes(data, offset)
        sort, offset1 = WhitEnumIOService.from_bytes(NumeralSortType, data, offset)
        
        # Assuming Ada Integer maps to a standard 4-byte signed integer
        value = struct.unpack_from('<i', data, offset+offset1 )[0]
        offset += offset1 + struct.calcsize('<i')
        
        return NumeralEntry(declension=decn_record, sort=sort, value=value), offset

    @staticmethod
    def to_bytes(item: NumeralEntry) -> bytes:
        """
        Serializes a NumeralEntry to binary structure format equivalent to memory layout.
        """
        buffer = bytearray()
        buffer.extend(DecnRecordIOService.to_bytes(item.declension))
        buffer.extend(WhitEnumIOService.to_bytes(item.sort))
        buffer.extend(struct.pack('<i', item.value))
        return bytes(buffer)
# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .dictionary_package import NumeralEntry

class NumeralEntryIOService:
    NUM_OUT_SIZE: int = 5
    @staticmethod
    def get_from_string(source: str) -> Tuple[NumeralEntry, int]: ...
    @staticmethod
    def put_to_string(item: NumeralEntry) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: NumeralEntry) -> None: ...
"""
