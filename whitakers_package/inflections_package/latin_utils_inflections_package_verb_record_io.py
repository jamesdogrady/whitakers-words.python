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
#from .latin_utils_inflections_package import (
#   DecnRecord,
#   PersonType,
#   NumberType,
#   TenseVoiceMoodRecord
#
from .latin_utils_inflections_package_decn_record_io import  DecnRecord

from .latin_utils_inflections_package_decn_record_io import  DecnRecordIOService
from .latin_utils_inflections_package import  NumberType
from .latin_utils_inflections_package_tense_voice_mood_record_io import  TenseVoiceMoodRecord

from .latin_utils_inflections_package_tense_voice_mood_record_io import  TenseVoiceMoodRecordIOService
from .latin_utils_inflections_package import PersonType

from ..inflections_package.latin_utils_inflections_package import  get_parts_from_string,WhitEnumIOService
logger = logging.getLogger(__name__)
# --- Core Data Model ---

class VerbRecord(BaseModel):
    """
    Expert migration of Verb_Record from Ada to Python 3.12+.
    Represents the full inflectional identity of a Latin verb instance #[cite: 1174-1176].
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    con: DecnRecord = Field(default_factory=DecnRecord)
    tense_voice_mood: TenseVoiceMoodRecord = Field(default_factory=TenseVoiceMoodRecord)
    #person: PersonType = Field(default=PersonType.X)
    # I''m not sure what the default should be
    person: PersonType = Field(default=0)
    number: NumberType = Field(default=NumberType.X)

# --- Migration Service ---

class VerbRecordIOService:
    """
    Migration of Verb_Record_IO package body.
    Handles fixed-width parsing and formatting for verbal inflection metadata.
    """

    # Field widths matching legacy IO packages to ensure bit-parity with INFLECT.LAT
    # Based on Whitaker's standard column alignments #[cite: 1190-1197].
    PERS_WIDTH: Final[int] = 1
    NUM_WIDTH: Final[int] = 1

    @staticmethod
    def get_from_string(source: str) -> Tuple[VerbRecord, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Verb_Record; Last : out Integer).
        Sequentially parses conjugation, tense/voice/mood, person, and number #[cite: 1184-1188].
        """
        # Note: Ada logic tracks a 'Low' offset through the string buffer #[cite: 1184-1185].
        
        # 1. Parse Conjugation Record (DecnRecord)
        con, low = DecnRecordIOService.get_from_string(source)
        
        # 2. Skip Spacer and Parse Tense/Voice/Mood composite record #[cite: 1185-1186]
        tvm, last_tvm_pos = TenseVoiceMoodRecordIOService.get_from_string(source[low:])
        low += last_tvm_pos
        
        parts = get_parts_from_string(source,2,low)
        if ( len(parts) != 2 ) :
            return(VerbRecord(),low)
        person_segment = parts[0][0]
        person = PersonType(person_segment) 
        
        # 4. Skip Spacer and Parse Number #[cite: 1187-1188]
        num_segment = parts[1][0]
        number = WhitEnumIOService.from_string(NumberType,num_segment)

        target = VerbRecord(
            con=con,
            tense_voice_mood=tvm,
            person=person,
            number=number
        )

        return target, parts[1][1]

    @staticmethod
    def put_to_string(item: VerbRecord, buffer_length: int = 25) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Verb_Record).
        Serializes a VerbRecord into a fixed-width segment with space delimiters #[cite: 1189-1199].
        """
        # Replicates sequential field + space assignment #[cite: 1191-1197]
        con_part = DecnRecordIOService.put_to_string(item.con, length=3)
        tvm_part = TenseVoiceMoodRecordIOService.put_to_string(item.tense_voice_mood, buffer_length=5)
        pers_part = f"{item.person:>{VerbRecordIOService.PERS_WIDTH}}"
        num_part = f"{WhitEnumIOService.to_string(NumberType,item.number):>{NumberType.get_str_width()}}"
        
        # Assemble with single spaces
        result = f"{con_part} {tvm_part} {pers_part} {num_part}"
        
        # Fill remainder of string with spaces #[cite: 1198-1199]
        # Target (High + 1 .. Target'Last) := (others => ' ');
        return result.ljust(buffer_length)

    @staticmethod
    def put_to_file(file: TextIO, item: VerbRecord) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Verb_Record).
        Writes formatted verb metadata directly to a file stream #[cite: 1180-1182].
        """
        # Ada: Decn_Record_IO.Put(File, Item.Con); Put(File, ' '); ... #[cite: 1180-1181]
        DecnRecordIOService.put_to_file(file, item.con)
        file.write(" ")
        TenseVoiceMoodRecordIOService.put_to_file(file, item.tense_voice_mood)
        file.write(f" {item.person:>{VerbRecordIOService.PERS_WIDTH}} ")
        file.write(f"{WhitEnumIOService.to_string(NumberType,item.number):>{NumberType.get_str_width()}}")
        file.write(f"{item.number.value:>{VerbRecordIOService.NUM_WIDTH}}")

    @staticmethod
    def to_bytes(item: VerbRecord) -> bytes:
        """Serializes to binary format approximating Ada memory layout."""
        return (
            DecnRecordIOService.to_bytes(item.con) + 
            TenseVoiceMoodRecordIOService.to_bytes(item.tense_voice_mood) + 
            struct.pack("B", item.person) + 
            WhitEnumIOService.to_bytes(item.number)
        )

    @staticmethod
    def from_bytes(data: bytes) -> Tuple[VerbRecord,int]:
        """Deserializes from binary format."""
        con_size = 8
        tvm_size = 3
        con, _ = DecnRecordIOService.from_bytes(data[:con_size])
        tvm = TenseVoiceMoodRecordIOService.from_bytes(data[con_size:con_size+tvm_size])
        
        offset = con_size + tvm_size
        p_bytes = data[offset : offset+1]
        n_bytes = data[offset+1 : offset+2]
        
        p = struct.unpack("B", p_bytes)[0]
        
        return VerbRecord(
            con=con, 
            tense_voice_mood=tvm, 
            person=PersonType(p), 
            number=WhitEnumIOService.from_bytes(NumberType, n_bytes)[0]
        ),offset+2

# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .inflections_package import VerbRecord

class VerbRecordIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[VerbRecord, int]: ...
    @staticmethod
    def put_to_string(item: VerbRecord, buffer_length: int = 25) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: VerbRecord) -> None: ...
"""
