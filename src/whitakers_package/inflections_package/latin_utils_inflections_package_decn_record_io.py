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
from  ..inflections_package.latin_utils_inflections_package import get_parts_from_string
import struct

# --- Core Data Model ---

class DecnRecord(BaseModel):
    """
    Expert migration of the Decn_Record from Ada to Python 3.12+.
    Represents a declension (or conjugation) and its variant code#[cite: 2772, 2779, 2780].
    Used as the primary inflectional key for nouns and verbs in Whitaker's system.
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    which: int = Field(default=0, ge=0)
    var: int = Field(default=0, ge=0)

    def to_string(self) -> str:
        """Provides a standard space-separated representation of the record #[cite: 2775-2778]."""
        return f"{self.which} {self.var}"

    def __lt__(self, other: 'DecnRecord') -> bool:
        if self.which < other.which or (self.which == other.which and self.var < other.var):
            return True
        return False

    def __le__(self, other: 'DecnRecord') -> bool:
        # Replicates Ada's `Right = Decn_Record'(0, 0)` and `Right = Decn_Record'(Left.Which, 0)`
        if self == other or (other.which == 0 and other.var == 0 and self.which != 9) or (other.which == self.which and other.var == 0):
            return True
        return False
        
    def __eq__(self, other: 'DecnRecord') -> bool:
        if not isinstance(other, DecnRecord): 
            return False
        return self.which == other.which and self.var == other.var


# --- Migration Service ---

class DecnRecordIOService:
    """
    Migration of the Decn_Record_IO package body.
    Handles fixed-width parsing and formatting for declension/variant metadata #[cite: 2758-2760].
    """

    # Standard width for the two integers and their internal spacer #[cite: 2783-2785].
    DEFAULT_WIDTH: Final[int] = 3

    @staticmethod
    def get_from_string(source: str) -> Tuple[DecnRecord, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Decn_Record; Last : out Integer).
        Parses integers from a string slice, skipping leading and internal whitespace #[cite: 2778-2780].
        """
        # Ada uses Integer_Text_IO.Get which skips leading whitespace.
        # The logic consumes 'Which', moves past a spacer, then consumes 'Var' #[cite: 2779-2780].
        parts = get_parts_from_string(source,2,0)
        if len(parts) < 2:
            return DecnRecord(), 0

        try:
            which_val = int(parts[0][0])
            var_val = int(parts[1][0])
            target = DecnRecord(which=which_val, var=var_val)
            
            return target, parts[1][1]
        except (ValueError, IndexError):
            return DecnRecord(), 0

    @staticmethod
    def put_to_string(item: DecnRecord, length: int = 12) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Decn_Record).
        Serializes a DecnRecord into a fixed-width segment with explicit padding #[cite: 2781-2786].
        """
        # Formats Which (width 1) + Space + Var (width 1) #[cite: 2783-2785].
        result = f"{item.which:1} {item.var:1}"
        
        # Fill remainder of string buffer with spaces to maintain column alignment.
        # In Ada: Target (High + 1 .. Target'Last) := (others => ' ');
        return result.ljust(length)

    @staticmethod
    def put_to_file(file: TextIO, item: DecnRecord) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Decn_Record).
        Writes formatted declension metadata directly to an output stream #[cite: 2775-2776].
        """
        # Ada: Put(File, Item.Which, 1); Put(File, ' '); Put(File, Item.Var, 1); #[cite: 2775-2776]
        file.write(f"{item.which:1} {item.var:1}")
    @staticmethod
    def to_bytes(item:DecnRecord) -> bytes:
        """
        Serializes to binary format compatible with Ada's representation.
        Assumes two 32-bit signed integers (8 bytes total).
        """
        return struct.pack('ii', item.which, item.var)

    @staticmethod
    def from_bytes(data: bytes, offset:int =0 ) -> Tuple[DecnRecord, int]:
        """
        Deserializes from an 8-byte Ada record buffer.
        """
        which_val, var_val = struct.unpack('ii', data[offset:offset+8])
        return (DecnRecord(which=which_val, var=var_val), 8)

# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .inflections_package import DecnRecord

class DecnRecordIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[DecnRecord, int]: ...
    @staticmethod
    def put_to_string(item: DecnRecord, length: int = 12) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: DecnRecord) -> None: ...
"""
