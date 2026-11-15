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
    AgeType,
    FrequencyType,
    StemKeyType,
    WhitEnumIOService
)
from .latin_utils_inflections_package_quality_record_io import QualityRecordIOService,QualityRecord

from .latin_utils_inflections_package_ending_record_io import  EndingRecordIOService,EndingRecord
from ..inflections_package.latin_utils_inflections_package import  get_parts_from_string

logger = logging.getLogger(__name__)

# --- Migration Service ---
class InflectionRecord(BaseModel):
    """Expert migration of Inflection_Record #[cite: 4363, 4568, 4889]"""
    model_config = ConfigDict(frozen=True)
    qual: QualityRecord = Field(default_factory=QualityRecord) ##[cite: 4363, 4568, 4889]
    key: StemKeyType = 0 ##[cite: 4363, 4568, 4890#]
    ending: EndingRecord = Field(default_factory=EndingRecord) ##[cite: 4364, 4569, 4890]
    age: AgeType = AgeType.X ##[cite: 4364, 4569, 4891]
    freq: FrequencyType = FrequencyType.X ##[cite: 4364, 4569, 4892]
    def __str__(self):
        return InflectionRecordIOService.put_to_string(self)

NullInflectionRecord = InflectionRecord()
class InflectionRecordIOService:
    """
    Migration of the Inflection_Record_IO package body.
    Handles fixed-width parsing and formatting for composite inflection metadata.
    """

    # Field widths matching legacy IO packages to ensure bit-parity with INFLECT.LAT
    KEY_WIDTH: Final[int] = 1
    AGE_WIDTH: Final[int] = 1
    FREQ_WIDTH: Final[int] = 1

    @staticmethod
    def get_from_string(source: str) -> Tuple[InflectionRecord, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Inflection_Record; Last : out Integer).
        Sequentially parses quality, stem key, ending, age, and frequency fields #[cite: 2948-2954].
        """
        # Note: Ada logic tracks a 'Low' offset through the string buffer #[cite: 2949-2950].
        
        # 1. Parse Quality Record (Composite)
        qual_record, low = QualityRecordIOService.get_from_string(source)
        
        # 2. Skip Spacer and Parse Stem Key (Integer 1..4)
        parts = get_parts_from_string(source,1,low)
        if ( not parts ) :
            return (InflectionRecord(),0)
        
        low += 1
        key_segment = parts[0][0]
        stem_key = int(key_segment) if key_segment.isdigit() else 0
        
        # 3. Skip Spacer and Parse Ending Record (Composite)
        low = parts[0][1]
        ending_record, last_ending_pos = EndingRecordIOService.get_from_string(source[low:])
        low += last_ending_pos

        parts = get_parts_from_string(source,2,low)
        if ( len(parts) < 2 ) :
            return (InflectionRecord(),0)
        
        # 4. Skip Spacer and Parse Age
        low += 1
        age_segment = parts[0][0]
        age = WhitEnumIOService.from_string(AgeType,age_segment) 
        
        # 5. Skip Spacer and Parse Frequency
        freq_segment = parts[1][0]
        freq = WhitEnumIOService.from_string(FrequencyType,freq_segment)

        # Construct master record #[cite: 2950]
        target = InflectionRecord(
            qual=qual_record,
            key=stem_key,
            ending=ending_record,
            age=age,
            freq=freq
        )

        return target, parts[1][1]

    @staticmethod
    def put_to_string(item: InflectionRecord, buffer_length: int = 40) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Inflection_Record).
        Serializes an InflectionRecord into a fixed-width segment with space delimiters #[cite: 2955-2966].
        """
        # Formats record fields with explicit spacers to preserve column alignment #[cite: 2957-2964]
        qual_part = QualityRecordIOService.put_to_string(item.qual)
        key_part = f"{item.key:1}"
        ending_part = EndingRecordIOService.put_to_string(item.ending)
        age_part = f"{WhitEnumIOService.to_string(AgeType,item.age):1}"
        freq_part = f"{WhitEnumIOService.to_string(FrequencyType,item.freq):1}"
        
        # Assemble with single spaces
        result = f"{qual_part} {key_part} {ending_part} {age_part} {freq_part}"
        
        # Fill remainder of target string buffer with spaces #[cite: 2965]
        return result.ljust(buffer_length)

    @staticmethod
    def put_to_file(file: TextIO, item: InflectionRecord) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Inflection_Record).
        Writes formatted inflection metadata directly to a file stream #[cite: 2943-2945].
        """
        # Ada: Quality_Record_IO.Put(File, Item.Qual); Put(File, ' '); Stem_Key_Type_IO.Put(File, Item.Key, 1); ...
        QualityRecordIOService.put_to_file(file, item.qual)
        file.write(" ")
        file.write(f"{item.key:1} ")
        EndingRecordIOService.put_to_file(file, item.ending)
        file.write(f"{WhitEnumIOService.to_string(AgeType,item.age):1}")
        file.write(f"{WhitEnumIOService.to_string(FrequencyType,item.freq):1}")
        file.write(f" {item.age.value:1} {item.freq.value:1}")

    @staticmethod
    def to_bytes(item: InflectionRecord) -> bytes:
        """
        Replicates Ada's Direct_IO.Write for Inflection_Record[cite: 2652].
        Packs the record into a fixed-width binary sequence.
        """
        # Delegate to sub-component serializers
        qual_bytes = QualityRecordIOService.to_bytes(item.qual)
        key_val = struct.pack("<B", item.key)
        ending_bytes = EndingRecordIOService.to_bytes(item.ending)
        
        # Pack the primitive enum/integer types (assuming 1 byte each)
        # Format: < B B B (Key, Age, Freq)
        # Note: Padding bytes ('x') may need to be adjusted based on Ada compiler alignment
        age_byte = WhitEnumIOService.to_bytes(item.age)
        freq_byte = WhitEnumIOService.to_bytes(item.freq)
        # Concatenate into the final block
        return qual_bytes  +  key_val + ending_bytes + age_byte + freq_byte

    @staticmethod
    def from_bytes(raw_bytes: bytes) -> Tuple[InflectionRecord,int]:
        """
        Replicates Ada's Direct_IO.Read for Inflection_Record[cite: 2686].
        Unpacks the fixed-width binary sequence.
        """
        QUAL_SIZE = 20
        ENDING_SIZE = 14
        qual_record,c = QualityRecordIOService.from_bytes(raw_bytes)
        
        # Unpack primitive 1
        key_val = struct.unpack_from("<B", raw_bytes[c:c+1] )[0]
        
        ending_offset = c + 1
        ending_record,_ = EndingRecordIOService.from_bytes(raw_bytes[ending_offset : ending_offset + ENDING_SIZE])
        
        # Unpack primitives 2 and 3
        prim_offset = ending_offset + ENDING_SIZE
        age_val = raw_bytes[prim_offset : prim_offset + 1]
        freq_val = raw_bytes[prim_offset + 1 : prim_offset + 2]
        
        return InflectionRecord(
            qual=qual_record,
            key=key_val,
            ending=ending_record,
            age=WhitEnumIOService.from_bytes(AgeType,age_val)[0],
            freq=WhitEnumIOService.from_bytes(FrequencyType,freq_val)[0]
        ),prim_offset + 2
# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .inflections_package import InflectionRecord

class InflectionRecordIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[InflectionRecord, int]: ...
    @staticmethod
    def put_to_string(item: InflectionRecord, buffer_length: int = 40) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: InflectionRecord) -> None: ...
"""
