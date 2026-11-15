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

# --- Dependencies (Imported from previously migrated modules) ---
from ..inflections_package import (
    DecnRecord, DecnRecordIOService
)

from  ..inflections_package.latin_utils_inflections_package import VerbKindType,get_parts_from_string,WhitEnumIOService

logger = logging.getLogger(__name__)
# --- Core Data Model ---

class VerbEntry(BaseModel):
    """
    Expert migration of the Verb_Entry record from Ada to Python 3.12+.
    Represents the grammatical properties of a Latin verb #[cite: 833-835].
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    # In Whitaker's system, Con (Conjugation) uses the same structure as DecnRecord #[cite: 846-847].
    con: DecnRecord = Field(default_factory=DecnRecord) #[cite: 846-847]
    kind: VerbKindType = Field(default=VerbKindType.X) #[cite: 847]

# --- Migration Service ---

class VerbEntryIOService:
    """
    Migration of the Verb_Entry_IO package body.
    Handles fixed-width parsing and formatting for verb metadata in dictionary files #[cite: 833-836].
    """

    # Field widths matching legacy IO packages #[cite: 856, 858]
    DECN_WIDTH: Final[int] = 2
    KIND_WIDTH: Final[int] = 2

    @staticmethod
    def get_from_string(source: str) -> Tuple[VerbEntry, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Verb_Entry; Last : out Integer).
        Parses verb metadata from a fixed-width string segment #[cite: 852-854].
        """
        # Note: Ada logic uses a 'Low' offset to track progress through the buffer #[cite: 852-853].
        
        # 1. Parse Conjugation Record (mapped to DecnRecord structure) #[cite: 853]
        decn_record,last =DecnRecordIOService.get_from_string(source);
        parts = get_parts_from_string(source,1,last);
        if ( len(parts) != 1 ) :
            return(VerbEntry(),0)


        kind_segment = parts[0][0]
        
        # Mapping to Enums/Models (Simulation of sub-service calls) #[cite: 853-854]
        entry = VerbEntry(
            con=decn_record,
            kind=WhitEnumIOService.from_string(VerbKindType,kind_segment) 
        )
        
        # Last index returned based on the end of the Kind field#[cite: 854].
        return entry, parts[0][1]

    @staticmethod
    def put_to_string(item: VerbEntry) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Verb_Entry).
        Serializes a VerbEntry into a fixed-width DICTLINE segment #[cite: 855-860].
        """
        # Replicates the Ada pattern: Con + Space + Kind #[cite: 857-859].
        
        # Put Conjugation Record (using DecnRecord spacing) #[cite: 856-857]
        con_part = f"{item.con.to_string():<{VerbEntryIOService.DECN_WIDTH}}" #[cite: 857]
        
        # Put Verb_Kind_Type #[cite: 858-859]
        kind_part = f"{WhitEnumIOService.to_string(VerbKindType,item.kind):>{VerbKindType.get_str_width()}}" #[cite: 859]
        
        result = f"{con_part} {kind_part}" #[cite: 857-859]
        
        # Fill remainder of string with spaces 
        # Target (High + 1 .. Target'Last) := (others => ' ');
        return result.ljust(12) 

    @staticmethod
    def put_to_file(file: TextIO, item: VerbEntry) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Verb_Entry).
        Writes formatted verb metadata directly to a file stream #[cite: 850-852].
        """
        # Ada: Decn_Record_IO.Put (File, Item.Con); Put (File, ' '); Verb_Kind_Type_IO.Put (File, Item.Kind); #[cite: 850-851]
        file.write(f"{item.con.to_string()} ") #[cite: 851]
        file.write( f"{WhitEnumIOService.to_string(VerbKindType,item.kind):>{VerbKindType.get_str_width()}}") #[cite: 859]
    @staticmethod
    def to_bytes(item: VerbEntry) -> bytes:
        """
        Serializes VerbEntry into binary structure for direct Ada binary file parity.
        """
        con_bytes = DecnRecordIOService.to_bytes(item.con)
        
        # Format string, encode to ASCII, and pad to required byte width
        kind_str = WhitEnumIOService.to_string(VerbKindType, item.kind)
        kind_bytes = kind_str.rjust(VerbKindType.get_str_width()).encode('ascii')
        
        # Join with spacer byte
        return con_bytes + b' ' + kind_bytes

    @staticmethod
    def from_bytes(data: bytes) -> Tuple[VerbEntry, int]:
        """
        Deserializes VerbEntry from binary structure for direct Ada binary file parity.
        """
        con, low = DecnRecordIOService.from_bytes(data)
        
        # Manual byte cursor increment to skip the spacer byte
        low += 1 
        
        # Extract based on column alignments and decode
        width = VerbKindType.get_str_width()
        kind_bytes = data[low:low + width]
        kind = WhitEnumIOService.from_string(VerbKindType, kind_bytes.decode('ascii').strip())
        
        return VerbEntry(con=con, kind=kind), low + width

# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .dictionary_package import VerbEntry

class VerbEntryIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[VerbEntry, int]: ...
    @staticmethod
    def put_to_string(item: VerbEntry) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: VerbEntry) -> None: ...
"""
