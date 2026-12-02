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

"""
WORDS, a Latin dictionary, by Colonel William Whitaker (USAF, Retired)

Copyright William A. Whitaker (1936-2010)

This is a free program, which means it is proper to copy it and pass
it on to your friends. Consider it a developmental item for which
there is no charge. However, just for form, it is Copyrighted
(c). Permission is hereby freely given for any and all use of program
and data. You can sell it as your own, but at least tell me.

This version is distributed without obligation, but the developer
would appreciate comments and suggestions.

All parts of the WORDS system, source code and data files, are made freely
available to anyone who wishes to use them, for whatever purpose.
"""

from __future__ import annotations
import struct
from typing import Final, List, Tuple, TextIO, Optional
from pydantic import BaseModel, Field, ConfigDict, field_validator
from pathlib import Path

# --- Dependencies (Simulated from previously migrated modules) ---
from ..inflections_package import (
    PartOfSpeechType, 
    FrequencyType, 
)
from ..inflections_package.latin_utils_inflections_package import get_parts_from_string, WhitEnumIOService

# --- Core Constants and Subtypes ---

# Fixed-width sizes for English word metadata
EWORD_SIZE: Final[int] = 24
AUX_WORD_SIZE: Final[int] = 12
LINE_NUMBER_WIDTH: Final[int] = 10
PRIORITY_WIDTH: Final[int] = 3
NWIDTH: Final[int] = 5  # For numeric segments semi, kind, rank

RECORD_BYTE_SIZE: Final[int] = EWORD_SIZE + AUX_WORD_SIZE + struct.calcsize("<iBBiii")  # 54 bytes per binary record

class PriorityType(int):
    """Expert migration of Priority_Type range 0 .. 99."""
    def __new__(cls, value: int):
        if not (0 <= value <= 99):
            raise ValueError("Priority must be in range 0..99")
        return super().__new__(cls, value)


# --- Core Data Models ---

class EwdsRecord(BaseModel):
    """
    Expert migration of Ewds_Record.
    Represents an entry in the English-to-Latin mapping database.
    """
    model_config = ConfigDict(validate_assignment=True)

    w: str = Field(default=" " * EWORD_SIZE, max_length=EWORD_SIZE)
    aux: str = Field(default=" " * AUX_WORD_SIZE, max_length=AUX_WORD_SIZE)
    n: int = 0
    pofs: PartOfSpeechType = Field(default=PartOfSpeechType.X)
    freq: FrequencyType = Field(default=FrequencyType.X)
    semi: int = 0
    kind: int = 0
    rank: int = 0

    @field_validator("w", "aux")
    @classmethod
    def pad_string_fields(cls, v: str, info) -> str:
        """Ensures string fields maintain fixed-width parity via space padding."""
        target_size = EWORD_SIZE if info.field_name == "w" else AUX_WORD_SIZE
        return v.ljust(target_size)[:target_size]
    def __str__(self) :
        return EwdsRecordIOService.put_to_string(self)

# Null record constant
NULL_EWDS_RECORD: Final[EwdsRecord] = EwdsRecord()


# --- Migration Service ---

class EwdsRecordIOService:
    """
    Migration of the Ewds_Record_IO package.
    Handles string and binary serialization/deserialization for EwdsRecord.
    """

    @staticmethod
    def get_from_string(source: str) -> Tuple[EwdsRecord, int]:
        """
        Implementation of Ewds_Record_Io.Get (S : String; P : out Ewds_Record; Last : out Integer).
        Parses a fixed-width string segment.
        """
        # Whitaker's fixed-width consumption logic
        low = 0
        
        # 1. Word
        w = source[low : low + EWORD_SIZE]
        low += EWORD_SIZE + 1  # Skip spacer
        
        # 2. Aux (12)
        aux = source[low : low + AUX_WORD_SIZE]
        low += AUX_WORD_SIZE + 1
        
        # 3. Line Number (10)
        n = int(source[low : low + LINE_NUMBER_WIDTH].strip() or 0)
        low += LINE_NUMBER_WIDTH + 1

        parts = get_parts_from_string(source, 5, low) 
        if len(parts) < 5:
            return EwdsRecord(), low
            
        # 4. Part of Speech (Enum Width)
        pofs_segment = parts[0][0]
        pofs = WhitEnumIOService.from_string(PartOfSpeechType, pofs_segment)
        low = parts[0][1]
        
        # 5. Frequency (Enum Width)
        freq_segment = parts[1][0]
        freq = WhitEnumIOService.from_string(FrequencyType, freq_segment)
        
        # 6. Numeric metadata fields (using NWIDTH=5)
        semi = int(parts[2][0])
        kind = int(parts[3][0])
        rank = int(parts[4][0])

        return EwdsRecord(
            w=w, aux=aux, n=n, pofs=pofs, 
            freq=freq, semi=semi, kind=kind, rank=rank
        ), parts[4][1]

    @staticmethod
    def put_to_string(item: EwdsRecord) -> str:
        """
        Implementation of Ewds_Record_Io.Put (S : out String; P : in Ewds_Record).
        Serializes a record into Whitaker's fixed-width string format.
        """
        # Building segments with spacers mimicking Ada body logic
        segments = [
            item.w.ljust(EWORD_SIZE),
            item.aux.ljust(AUX_WORD_SIZE),
            f"{item.n:>{LINE_NUMBER_WIDTH}}",
            f"{WhitEnumIOService.to_string(PartOfSpeechType, item.pofs):<{PartOfSpeechType.get_str_width()}}",
            f"{WhitEnumIOService.to_string(FrequencyType, item.freq):<{FrequencyType.get_str_width()}}",
            f"{item.semi:>{NWIDTH}}",
            f"{item.kind:>{NWIDTH}}",
            f"{item.rank:>{NWIDTH}}"
        ]
        return " ".join(segments)

    @staticmethod
    def to_bytes(item: EwdsRecord) -> bytes:
        """
        Serializes an EwdsRecord into binary format.
        """
        buffer = bytearray()
        w_bytes = item.w.ljust(EWORD_SIZE)[:EWORD_SIZE].encode("ascii")
        aux_bytes = item.aux.ljust(AUX_WORD_SIZE)[:AUX_WORD_SIZE].encode("ascii")
        buffer.extend(struct.pack(f"<{EWORD_SIZE}s{AUX_WORD_SIZE}si", w_bytes, aux_bytes, item.n))
        buffer.extend(WhitEnumIOService.to_bytes(item.pofs))
        buffer.extend(WhitEnumIOService.to_bytes(item.freq))
        buffer.extend(struct.pack("<iii", item.semi, item.kind, item.rank))
        return bytes(buffer)

    @staticmethod
    def from_bytes(data: bytes, offset: int = 0) -> Tuple[EwdsRecord, int]:
        """
        Deserializes an EwdsRecord from binary format starting at offset.
        Returns the EwdsRecord and the number of bytes read.
        """
        current_offset = offset
        header_fmt = f"<{EWORD_SIZE}s{AUX_WORD_SIZE}si"
        header_size = struct.calcsize(header_fmt)
        w_bytes, aux_bytes, n = struct.unpack_from(header_fmt, data, current_offset)
        current_offset += header_size

        pofs, bytes_read = WhitEnumIOService.from_bytes(PartOfSpeechType, data, current_offset)
        current_offset += bytes_read

        freq, bytes_read = WhitEnumIOService.from_bytes(FrequencyType, data, current_offset)
        current_offset += bytes_read

        tail_fmt = "<iii"
        tail_size = struct.calcsize(tail_fmt)
        semi, kind, rank = struct.unpack_from(tail_fmt, data, current_offset)
        current_offset += tail_size

        record = EwdsRecord(
            w=w_bytes.decode("ascii", errors="ignore"),
            aux=aux_bytes.decode("ascii", errors="ignore"),
            n=n,
            pofs=pofs,
            freq=freq,
            semi=semi,
            kind=kind,
            rank=rank,
        )
        return record, current_offset - offset


class EnglishSupportService:
    """
    Expert migration of Words_Engine.English_Support_Package logic.
    Handles I/O and state management for the English dictionary lookup.
    """

    def __init__(self, ewds_file: Optional[TextIO] = None):
        """
        Initializes the service with an optional file stream for reading EWDS records.
        """
        self._ewds_file = ewds_file
        
        # Global state migrated to instance attributes
        # Includes Ada comment: don't SEARCH mapped out to index 7
        self.english_dictionary_available: List[bool] = [
            False, False, False, False, False, False, False,  # don't SEARCH
            False, False, False, False
        ]
        self.number_of_ewords: int = 0

    @property
    def ewds_file(self):
        if self._ewds_file is not None:
            return self._ewds_file
        from .words_context import word_package
        return word_package.ewds_file

    @ewds_file.setter
    def ewds_file(self, value) -> None:
        self._ewds_file = value
        
    def get_file_size(self) -> int:
        """
        Simulates Ada's Size(Ewds_File) from Direct_IO.
        Returns the total number of records by dividing the file size by RECORD_BYTE_SIZE.
        """
        if not self.ewds_file:
            return 0
            
        current_pos = self.ewds_file.tell()
        self.ewds_file.seek(0, 2)  # Seek to the end of the file
        file_size = self.ewds_file.tell()
        self.ewds_file.seek(current_pos)  # Restore original file pointer
        
        return file_size // RECORD_BYTE_SIZE
        
    def read_record(self, index: int) -> EwdsRecord:
        """
        Simulates Ada's Read(Ewds_File, Ewds) and Set_Index.
        Provides random access to the file using a binary search offset.
        Note: Ada Direct_IO uses 1-based indexing.
        """
        if not self.ewds_file:
            raise ValueError("EnglishSupportService requires 'ewds_file' to be initialized.")
            
        # Seek to the calculated offset based on RECORD_BYTE_SIZE
        offset = (index - 1) * RECORD_BYTE_SIZE
        self.ewds_file.seek(offset)
        
        # Read the binary record data
        raw_data = self.ewds_file.read(RECORD_BYTE_SIZE)
        if not raw_data:
            return EwdsRecord()
        if isinstance(raw_data, bytes):
            if len(raw_data) < RECORD_BYTE_SIZE:
                return EwdsRecord()
            record, _ = EwdsRecordIOService.from_bytes(raw_data)
            return record
            
        record, _ = EwdsRecordIOService.get_from_string(raw_data)
        return record

    def get_from_file(self) -> Optional[EwdsRecord]:
        """
        Implementation of Ewds_Record_Io.Get (F : in Ada.Text_IO.File_Type; P : out Ewds_Record).
        Reads the next sequential record directly from the initialized ewds_file.
        """
        if not self.ewds_file:
            raise ValueError("EnglishSupportService requires 'ewds_file' to be initialized.")
            
        line = self.ewds_file.readline()
        if not line:
            return None
            
        record, _ = EwdsRecordIOService.get_from_string(line)
        return record

    def write_to_file(self, file: TextIO, item: EwdsRecord) -> None:
        """
        Implementation of procedure Put (F : File_Type; P : in Ewds_Record).
        Writes formatted entry with spacers to a text stream.
        """
        file.write(EwdsRecordIOService.put_to_string(item) + "\n")