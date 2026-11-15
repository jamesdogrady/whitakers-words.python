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
from pydantic import BaseModel, Field, ConfigDict
import struct
import logging
from .latin_utils_inflections_package import  get_parts_from_string

logger = logging.getLogger(__name__)

# --- Constants (Normally imported from Inflections_Package context) ---
# Whitaker's system defines the maximum length of a word ending suffix.
MAX_ENDING_SIZE: Final[int] = 10 

# Structural format for binary packing/unpacking:
# '<i'  = Little-endian 32-bit integer (Standard Ada Integer representation on x86)
# '10s' = 10-byte string (MAX_ENDING_SIZE)
# Total size = 14 bytes
BINARY_STRUCT_FORMAT: Final[str] = f'<i{MAX_ENDING_SIZE}s'
BINARY_STRUCT_SIZE: Final[int] = struct.calcsize(BINARY_STRUCT_FORMAT)

# --- Custom Exceptions ---

class EndingRecordError(Exception):
    """Raised when an error occurs during Ending_Record I/O operations#[cite: 2869]."""
    pass

# --- Core Data Model ---

class EndingRecord(BaseModel):
    """
    Expert migration of the Ending_Record from Ada to Python 3.12+.
    Represents a Latin word ending and its actual character count#[cite: 2835, 2847].
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    size: int = Field(default=0, ge=0, le=MAX_ENDING_SIZE) #[cite: 2836, 2847]
    suf: str = Field(default=" " * MAX_ENDING_SIZE, max_length=MAX_ENDING_SIZE) #[cite: 2846, 2848]

    @property
    def suffix(self) -> str:
        """Returns the active suffix string based on the recorded size."""
        return self.suf[:self.size].strip()

NullEndingRecord = EndingRecord();
# --- Migration Service ---

class EndingRecordIOService:
    """
    Migration of the Ending_Record_IO package body.
    Handles fixed-width parsing and formatting for word ending metadata#[cite: 2835].
    """

    @staticmethod
    def get_from_string(source: str) -> Tuple[EndingRecord, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Ending_Record; Last : out Integer).
        Parses suffix metadata from a fixed-width string segment #[cite: 2861-2868].
        """
        try:
            # 1. Parse the integer size (skipping leading whitespace) #[cite: 2864]
            # Simulating Ada's Integer_Text_IO.Get behavior
            parts = get_parts_from_string(source,1,0)
            if not parts:
                return EndingRecord(), 0
            
            #parts[0]  is the length which can be zero
            ending_length = int(parts[0][0])

            if ending_length == 0:
                # Target := NullEndingRecord; Last := Low; #[cite: 2865]
                return EndingRecord(), parts[0][1]

            parts = get_parts_from_string(source,1,parts[0][1])
            if not parts:
                return EndingRecord(),0
            ending_suf = parts[0][0]
            # 3. Construct record and pad internal buffer with blanks #[cite: 2867-2868]
            target = EndingRecord(
                size=ending_length,
                suf=ending_suf.ljust(MAX_ENDING_SIZE)
            )
            
            last_pos = parts[0][1]
            return target, last_pos

        except Exception as e:
            # Ada: exception when others => PUT_LINE ("ENDING ERROR " & Source); raise; 
            raise EndingRecordError(str(e)) from e

    @staticmethod
    def put_to_string(item: EndingRecord, buffer_length: int = 20) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Ending_Record).
        Serializes an EndingRecord into a padded DICTLINE segment #[cite: 2870-2878].
        """
        # Formats Size (Width 2) + Space + Suffix (Padded to MAX_ENDING_SIZE) #[cite: 2871-2876]
        result = f"{item.size:>2} {item.suf[:item.size]:<{MAX_ENDING_SIZE}}"
        
        # Fill remainder of the target string with spaces #[cite: 2877]
        return result.ljust(buffer_length)

    @staticmethod
    def put_to_file(file: TextIO, item: EndingRecord) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Ending_Record).
        Writes formatted ending metadata directly to a file stream #[cite: 2857-2858].
        """
        # Ada: Put(File, Item.Size, 1); Put(File, ' '); Put(File, Suf_With_Blanks); #[cite: 2857-2858]
        suf_segment = item.suf[:item.size].ljust(MAX_ENDING_SIZE)
        file.write(f"{item.size:1} {suf_segment}")

# --- Public API Stub (.pyi equivalent) ---

    @staticmethod
    def from_bytes(data: bytes) -> Tuple[EndingRecord,int]:
        """
        Unpacks an EndingRecord from its binary representation.
        Expects a 32-bit integer followed by exactly MAX_ENDING_SIZE bytes for the suffix.
        """
        #if len(data) != BINARY_STRUCT_SIZE:
        #     raise EndingRecordError(f"Binary unpack failed. Expected {BINARY_STRUCT_SIZE} bytes, got {len(data)} bytes.")
        
        try:
            er_data = data[0:BINARY_STRUCT_SIZE ];
            size, suf_bytes = struct.unpack(BINARY_STRUCT_FORMAT, er_data);
            return EndingRecord(
                size=size,
                suf=suf_bytes.decode('ascii').ljust(MAX_ENDING_SIZE)
            ),BINARY_STRUCT_SIZE
        except struct.error as e:
            raise EndingRecordError(f"Failed to unpack binary struct: {e}") from e
        except UnicodeDecodeError as e:
            raise EndingRecordError(f"Failed to decode binary suffix as ASCII: {e}") from e

    @staticmethod
    def to_bytes(item: EndingRecord) -> bytes:
        """
        Packs an EndingRecord into a binary format.
        Stores the size as a 32-bit integer and pads the suffix to exactly MAX_ENDING_SIZE bytes.
        """
        try:
            suf_bytes = item.suf.ljust(MAX_ENDING_SIZE)[:MAX_ENDING_SIZE].encode('ascii')
            return struct.pack(BINARY_STRUCT_FORMAT, item.size, suf_bytes)
        except struct.error as e:
            raise EndingRecordError(f"Failed to pack binary struct: {e}") from e
        except UnicodeEncodeError as e:
            raise EndingRecordError(f"Failed to encode suffix to ASCII: {e}") from e
"""
from typing import TextIO, Tuple
from .inflections_package import EndingRecord

class EndingRecordIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[EndingRecord, int]: ...
    @staticmethod
    def put_to_string(item: EndingRecord, buffer_length: int = 20) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: EndingRecord) -> None: ...
"""
