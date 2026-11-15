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
from  ..inflections_package.latin_utils_inflections_package import AgeType,FrequencyType,get_parts_from_string,WhitEnumIOService

from .latin_utils_dictionary_package import (
    AreaType,
    GeoType,
    SourceType
)

# --- Core Data Model ---

class TranslationRecord(BaseModel):
    """
    Expert migration of the Translation_Record from Ada to Python 3.12+.
    Represents metadata regarding the usage, era, and frequency of a dictionary entry.
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    age: AgeType = Field(default=AgeType.X)
    area: AreaType = Field(default=AreaType.X)
    geo: GeoType = Field(default=GeoType.X)
    freq: FrequencyType = Field(default=FrequencyType.X)
    source: SourceType = Field(default=SourceType.X)

# --- Migration Service ---

class TranslationRecordIOService:
    """
    Migration of the Translation_Record_IO package body.
    Handles fixed-width parsing and formatting for translation metadata.
    """

    # Field widths matching the Default_Width of legacy IO packages
    DEFAULT_WIDTH: Final[int] = 1  # Standard for single-character codes

    @staticmethod
    def get_from_string(source: str) -> Tuple[TranslationRecord, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Translation_Record; Last : out Integer).
        Parses the metadata string into a TranslationRecord using sequential offsets.
        """
        # Note: Ada code uses a 'Low' offset to skip leading whitespace and spacers.
        # 1. Parse Age
        parts = get_parts_from_string(source,5,0)
        if ( len(parts) != 5 ) :
            return TranslationRecord(),0;
        age_str = parts[0][0]
        
        # 2. Skip Spacer and Parse Area
        area_str = parts[1][0]
        
        # 3. Skip Spacer and Parse Geography
        geo_str = parts[2][0]
        
        # 4. Skip Spacer and Parse Frequency
        freq_str = parts[3][0]
        
        # 5. Skip Spacer and Parse Source
        src_str = parts[4][0]

        target = TranslationRecord(
            age=WhitEnumIOService.from_string(AgeType,age_str),
            area=AreaType(area_str) if area_str else AreaType.X,
            geo=GeoType(geo_str) if geo_str else GeoType.X,
            freq=WhitEnumIOService.from_string(FrequencyType,freq_str),
            source=SourceType(src_str) if src_str else SourceType.X
        )

        return target,parts[4][1]

    @staticmethod
    def put_to_string(item: TranslationRecord) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Translation_Record).
        Serializes a TranslationRecord into a fixed-width segment with space delimiters.
        """
        # Replicates the sequential field + spacer logic
        parts = [
            f"{WhitEnumIOService.to_string(AgeType,item.age):1}",
            f"{item.area.value:1}",
            f"{item.geo.value:1}",
            f"{WhitEnumIOService.to_string(FrequencyType, item.freq):1}",
            f"{item.source.value:1}"
        ]
        
        # Each part is separated by a single space spacer
        result = " ".join(parts)
        
        # Fill remainder of string with spaces
        return result.ljust(10)

    @staticmethod
    def put_to_file(file: TextIO, item: TranslationRecord) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Translation_Record).
        Writes formatted translation metadata directly to a file stream.
        """
        # Ada: Age_Type_IO.Put(File, Item.Age); Put(File, ' '); Area_Type_IO.Put(File, Item.Area); ...
        file.write(f"{WhitEnumIOService.to_string(AgeType,item.age):1}")
        file.write(f"{item.area.value} ")
        file.write(f"{item.geo.value} ")
        file.write(f"{item.freq.value} ")
        file.write(f"{WhitEnumIOService.to_string(FrequencyType, item.freq):1}")
        file.write(f"{item.source.value}")
 
    @staticmethod
    def from_bytes(data: bytes, offset: int) -> Tuple[TranslationRecord, int]:
        """
        Extracts a TranslationRecord from a byte array starting at the given offset.
        Returns the populated TranslationRecord and the number of bytes read.
        """
        # The structure takes exactly 9 bytes (5 fields + 4 spacers)
        bytes_to_read = 9
        if offset + bytes_to_read > len(data):
            # Fallback or error handling for truncated data
            return TranslationRecord(), 0

        source_str = data[offset:offset+bytes_to_read].decode('ascii', errors='ignore')
        record, _ = TranslationRecordIOService.get_from_string(source_str)
        
        return record, bytes_to_read

    @staticmethod
    def to_bytes(item: TranslationRecord) -> bytes:
        """
        Serializes a TranslationRecord into fixed-width bytes for binary outputs.
        """
        # Formats to the exact 9-character required representation
        record_str = TranslationRecordIOService.put_to_string(item)
        return record_str[0:9].encode('ascii')





# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .dictionary_package import TranslationRecord

class TranslationRecordIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[TranslationRecord, int]: ...
    @staticmethod
    def put_to_string(item: TranslationRecord) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: TranslationRecord) -> None: ...
"""
