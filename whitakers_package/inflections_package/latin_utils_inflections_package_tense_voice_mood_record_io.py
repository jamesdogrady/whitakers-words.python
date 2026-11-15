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
    TenseType,
    VoiceType,
    MoodType
)
from ..inflections_package.latin_utils_inflections_package import  get_parts_from_string,WhitEnumIOService

logger = logging.getLogger(__name__)
# --- Core Data Model ---

class TenseVoiceMoodRecord(BaseModel):
    """
    Expert migration of Tense_Voice_Mood_Record from Ada to Python 3.12+.
    Represents the composite verbal qualities of a Latin verb instance.
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    tense: TenseType = Field(default=TenseType.X)
    voice: VoiceType = Field(default=VoiceType.X)
    mood: MoodType = Field(default=MoodType.X)
    def __le__(self, other: 'TenseVoiceMoodRecord') -> bool:
        if ((other.tense == self.tense or other.tense == TenseType.X) and
            (other.voice == self.voice or other.voice == VoiceType.X) and
            (other.mood == self.mood or other.mood == MoodType.X)):
            return True
        return False

# --- Migration Service ---

class TenseVoiceMoodRecordIOService:
    """
    Migration of Tense_Voice_Mood_Record_IO package body.
    Handles fixed-width parsing and formatting for verbal metadata.
    """

    # Width constants matching legacy IO defaults to ensure bit-parity with INFLECT.LAT
    TENSE_WIDTH: Final[int] = 1
    VOICE_WIDTH: Final[int] = 1
    MOOD_WIDTH: Final[int] = 1

    @staticmethod
    def get_from_string(source: str) -> Tuple[TenseVoiceMoodRecord, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Tense_Voice_Mood_Record; Last : out Integer).
        Sequentially parses tense, voice, and mood separated by single-character spacers #[cite: 1149-1152].
        """
        # Note: Ada logic tracks a 'Low' offset through the string buffer #[cite: 1149-1150].
        
        # 1. Parse Tense
        parts = get_parts_from_string(source,3,0)
        if ( len(parts) != 3 ) :
            return(TenseVoiceMoodRecord(),0)
        
        # Low := Low + 1;)
        tense_segment = parts[0][0]
        tense = WhitEnumIOService.from_string(TenseType,tense_segment)
        
        # 2. Skip Spacer and Parse Voice #[cite: 1150-1151]
        # Low := Low + 1;
        voice_segment = parts[1][0]
        voice = WhitEnumIOService.from_string(VoiceType,voice_segment)
        
        # 3. Skip Spacer and Parse Mood #[cite: 1151-1152]
        # Low := Low + 1;
        mood_segment = parts[2][0]
        mood = WhitEnumIOService.from_string(MoodType,mood_segment)

        target = TenseVoiceMoodRecord(tense=tense, voice=voice, mood=mood)
        
        # Return record and last character position processed #[cite: 1152]
        return target, parts[2][1]

    @staticmethod
    def put_to_string(item: TenseVoiceMoodRecord, buffer_length: int = 20) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Tense_Voice_Mood_Record).
        Serializes verbal metadata into a fixed-width segment with space delimiters #[cite: 1153-1160].
        """
        # Replicates sequential field + space assignment #[cite: 1155-1158]
        tense_part = f"{WhitEnumIOService.to_string(TenseType,item.tense):>{TenseVoiceMoodRecordIOService.TENSE_WIDTH}}"
        voice_part = f"{WhitEnumIOService.to_string(VoiceType,item.voice):>{TenseVoiceMoodRecordIOService.VOICE_WIDTH}}"
        mood_part = f"{WhitEnumIOService.to_string(MoodType,item.mood):>{TenseVoiceMoodRecordIOService.MOOD_WIDTH}}"
        
        # Assemble with single spaces #[cite: 1156, 1158]
        result = f"{tense_part} {voice_part} {mood_part}"
        
        # Fill remainder of string with spaces #[cite: 1159-1160]
        # Target (High + 1 .. Target'Last) := (others => ' ');
        return result.ljust(buffer_length)

    @staticmethod
    def put_to_file(file: TextIO, item: TenseVoiceMoodRecord) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Tense_Voice_Mood_Record).
        Writes formatted verbal metadata directly to a file stream #[cite: 1145-1146].
        """
        # Ada: Tense_Type_IO.Put(File, Item.Tense); Put(File, ' '); Voice_Type_IO.Put(File, Item.Voice); ... #[cite: 1145-1146]
        file.write(f"{WhitEnumIOService.to_string(TenseType,item.tense):>{TenseVoiceMoodRecordIOService.TENSE_WIDTH}}")
        file.write(f"{WhitEnumIOService.to_string(VoiceType,item.voice):>{TenseVoiceMoodRecordIOService.VOICE_WIDTH}}")
        file.write(f"{WhitEnumIOService.to_string(MoodType,item.mood):>{TenseVoiceMoodRecordIOService.MOOD_WIDTH}}")

    @staticmethod
    def to_bytes(item: TenseVoiceMoodRecord) -> bytes:
        from ..inflections_package.latin_utils_inflections_package import WhitEnumIOService
        return (
            WhitEnumIOService.to_bytes(item.tense) +
            WhitEnumIOService.to_bytes(item.voice) +
            WhitEnumIOService.to_bytes(item.mood)
        )

    @staticmethod
    def from_bytes(data: bytes) -> TenseVoiceMoodRecord:
        from ..inflections_package.latin_utils_inflections_package import WhitEnumIOService
        return TenseVoiceMoodRecord(
            tense=WhitEnumIOService.from_bytes(TenseType, data[0:1])[0],
            voice=WhitEnumIOService.from_bytes(VoiceType, data[1:2])[0],
            mood=WhitEnumIOService.from_bytes(MoodType, data[2:3])[0]
        )

# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .inflections_package import TenseVoiceMoodRecord

class TenseVoiceMoodRecordIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[TenseVoiceMoodRecord, int]: ...
    @staticmethod
    def put_to_string(item: TenseVoiceMoodRecord, buffer_length: int = 20) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: TenseVoiceMoodRecord) -> None: ...
"""
