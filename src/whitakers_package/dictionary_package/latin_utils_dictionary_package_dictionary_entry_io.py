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
from enum import Enum, auto
from typing import Final, List, Optional, Dict
from pydantic import BaseModel, Field, ConfigDict
from typing import Tuple
import logging

# --- Dependencies (Imported from previously migrated Inflections_Package) ---
from ..inflections_package import (
    DecnRecord
)
from ..inflections_package.latin_utils_inflections_package import  (
        StemKeyType,MAX_STEM_SIZE,MAX_MEANING_SIZE,NullStemType,
        PartOfSpeechType,NounKindType,PronounKindType,VerbKindType,CaseType,NumeralValueType,
        MeaningType,NullMeaningType,NumeralSortType,StemType
)
from ..inflections_package.latin_utils_inflections_package_stem_type_io import  StemTypeIOService
from ..inflections_package.latin_utils_inflections_package_inflection_record_io import InflectionRecord
from .latin_utils_dictionary_package_translation_record_io import TranslationRecord,TranslationRecordIOService

from .latin_utils_dictionary_package_kind_entry_io import KindEntry
from .latin_utils_dictionary_package_verb_entry_io import VerbEntry
from .latin_utils_dictionary_package_part_entry_io import PartEntryIOService,PartEntry
from .latin_utils_dictionary_package import DictionaryKind
from ..inflections_package.latin_utils_inflections_package import  get_parts_from_string
logger = logging.getLogger(__name__)
class DictionaryEntry(BaseModel):
    """The master record for a Whitaker's WORDS dictionary entry #[cite: 2243-2245]."""
    model_config = ConfigDict(frozen=True)
    stems: List[StemType] = Field(default_factory=lambda: [NullStemType] * 4) #[cite: 2243]
    part: PartEntry = Field(default_factory=lambda: PartEntry(Pofs=PartOfSpeechType.X)) #[cite: 2244]
    tran: TranslationRecord = Field(default_factory=TranslationRecord) #[cite: 2244]
    mean: MeaningType = Field(default=NullMeaningType) #[cite: 2245]

class ParseRecord(BaseModel):
    """Tracking structure used during Latin:w parsing #[cite: 2254-2256]."""
    model_config = ConfigDict(frozen=True)
    stem: StemType = NullStemType #[cite: 2254]
    # originall NullInflectionRecord
    ir: InflectionRecord  = InflectionRecord()
    d_k: DictionaryKind = DictionaryKind.X #[cite: 2255]
    mnpc: int = 0  # MNPC_Type (Direct_IO Count) #[cite: 2256]
    def __str__(self) -> str:
        from .latin_utils_dictionary_package_parse_record_io import ParseRecordIOService
        return ParseRecordIOService.put_to_string(self)

NullParseRecord   = ParseRecord();
NullInflectionRecord = InflectionRecord()
NullDictionaryEntry = DictionaryEntry()
Null_MNPC = 0

# --- Exceptions ---

class DictionaryEntryIOError(Exception):
    """Base exception for DictionaryEntry I/O operations[cite: 501]."""
    pass

# --- Migration Service ---

class DictionaryEntryIOService:
    """
    Expert migration of Dictionary_Entry_IO.
    Handles the fixed-width parsing and serialization of Latin dictionary entries[cite: 501].
    """

    # the implementation doesn't have white space between the stems.  The DICTLINE.GEN does.
    START_STEM_1: Final[int] = 0
    START_STEM_2: Final[int] = START_STEM_1 + MAX_STEM_SIZE  +1
    START_STEM_3: Final[int] = START_STEM_2 + MAX_STEM_SIZE   +1
    START_STEM_4: Final[int] = START_STEM_3 + MAX_STEM_SIZE  +1
    START_PART: Final[int] = START_STEM_4 + MAX_STEM_SIZE  +  1
    @classmethod
    def get_from_string(cls, source: str) -> Tuple[DictionaryEntry, int]:
        """
        Implementation of the Get procedure for strings [cite: 517-524].
        Sequentially parses stems, grammatical parts, translation metadata, and meanings.
        """
        # Note: We import DictionaryEntry locally to avoid circular dependencies in __init__.py
        
        try:
            low = 0
            stems: List[StemType] = []
            stem1,last = StemTypeIOService.get_from_string(source[DictionaryEntryIOService.START_STEM_1 : DictionaryEntryIOService.START_STEM_1 + MAX_STEM_SIZE])
            stem2,last=  StemTypeIOService.get_from_string(source[DictionaryEntryIOService.START_STEM_2 : DictionaryEntryIOService.START_STEM_2 + MAX_STEM_SIZE])
            stem3,last =  StemTypeIOService.get_from_string(source[DictionaryEntryIOService.START_STEM_3 : DictionaryEntryIOService.START_STEM_3 + MAX_STEM_SIZE])
            stem4,last =   StemTypeIOService.get_from_string(source[DictionaryEntryIOService.START_STEM_4 : DictionaryEntryIOService.START_STEM_4 ++MAX_STEM_SIZE])
            stems = [ stem1,stem2,stem3,stem4 ]

            (part,last) = PartEntryIOService.get_from_string(source[DictionaryEntryIOService.START_PART:])

            low += DictionaryEntryIOService.START_PART + last +  1 # Skip spacer 

            # 3. Parse TranslationRecord [cite: 521]
            tran_instance, delta = TranslationRecordIOService.get_from_string(source[low:])
            low += delta + 1 # Skip spacer 

            # 4. Extract Meaning string 
            # Replicates: Head (Source (Low + 1 .. Source'Last), Max_Meaning_Size)
            mean_raw = source[low : low + MAX_MEANING_SIZE]
            low += MAX_MEANING_SIZE

            # 5. Handle trailing whitespace cursor [cite: 523-524]
            high = low
            while high < len(source) and source[high] == ' ':
                high += 1

            return DictionaryEntry(
                stems=stems,
                part=part,
                tran=tran_instance,
                mean=mean_raw.strip()
            ), high

        except (ValueError, IndexError) as e:
            raise DictionaryEntryIOError(f"Failed to parse DictionaryEntry: {e}")

    @classmethod
    def put_to_string(cls, item: DictionaryEntry) -> str:
        """
        Implementation of the Put procedure for strings [cite: 524-534].
        Constructs a fixed-width record with precise alignment for dictionary files.
        """
        buffer: List[str] = []
        # Logic: Fixed-width Max_Stem_Size + space
        for stem in item.stems[:4]:
            #buffer.append(f"{stem:<{MAX_STEM_SIZE}} ")
            buffer.append(StemTypeIOService.put_to_string(stem))
            buffer.append(" ")

        # 2. Put PartEntry [cite: 528-529]
        # Uses the default width established in Part_Entry_IO
        buffer.append(PartEntryIOService.put_to_string(item.part))
        buffer.append(" ") # Spacer [cite: 529]

        # 3. Put TranslationRecord [cite: 530]
        buffer.append(TranslationRecordIOService.put_to_string(item.tran))
        buffer.append(" ") # Spacer [cite: 531]

        # 4. Put Meaning_Type 
        # Logic: Left-aligned, padded to Max_Meaning_Size
        buffer.append(f"{item.mean:<{MAX_MEANING_SIZE}}")
        return "".join(buffer)

    @staticmethod
    def from_bytes( data: bytes, offset: int = 0) -> Tuple[DictionaryEntry, int]:
        """
        Direct binary interface for reading Ada records from binary streams.
        Takes a byte offset and returns the structure and number of bytes read.
        """
        start_offset = offset
        stems: List[StemType] = []
        
        for _ in range(4):
            stem, bytes_read = StemTypeIOService.from_bytes(data, offset)
            stems.append(stem)
            offset += bytes_read
            
        part, bytes_read = PartEntryIOService.from_bytes(data[offset:])
        offset += bytes_read
        
        tran, bytes_read = TranslationRecordIOService.from_bytes(data, offset)
        offset += bytes_read
        
        # Read fixed-width meaning type (assuming ASCII standard for Ada strings)
        mean_bytes = data[offset : offset + MAX_MEANING_SIZE]
        mean_raw = mean_bytes.decode('ascii', errors='ignore').strip()
        offset += MAX_MEANING_SIZE
        
        entry = DictionaryEntry(
            stems=stems,
            part=part,
            tran=tran,
            mean=mean_raw
        )
        return entry, offset - start_offset

    @staticmethod
    def to_bytes( item: DictionaryEntry) -> bytes:
        """
        Direct binary interface for writing Ada records to binary streams.
        Serializes the internal structures into packed byte arrays.
        """
        buffer = bytearray()
        
        for stem in item.stems[:4]:
            buffer.extend(StemTypeIOService.to_bytes(stem))
            
        buffer.extend(PartEntryIOService.to_bytes(item.part))
        buffer.extend(TranslationRecordIOService.to_bytes(item.tran))
        
        # Pack meaning type fixed size
        mean_encoded = item.mean.encode('ascii', errors='ignore')
        mean_padded = mean_encoded.ljust(MAX_MEANING_SIZE, b' ')[:MAX_MEANING_SIZE]
        buffer.extend(mean_padded)
        return bytes(buffer)
# --- Public API Stub (.pyi equivalent) ---

"""
from typing import Tuple

class DictionaryEntryIOService:
    @classmethod
    def get(cls, source: str) -> Tuple[DictionaryEntry, int]: ...
    @classmethod
    def put_to_string(cls, item: DictionaryEntry) -> str: ...
"""

