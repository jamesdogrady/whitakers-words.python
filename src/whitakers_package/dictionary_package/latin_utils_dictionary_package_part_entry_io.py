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
from  ..inflections_package.latin_utils_inflections_package import PartOfSpeechType
from .latin_utils_dictionary_package_noun_entry_io import NounEntry, NounEntryIOService
from .latin_utils_dictionary_package_verb_entry_io import VerbEntry, VerbEntryIOService
from .latin_utils_dictionary_package_adjective_entry_io import AdjectiveEntry, AdjectiveEntryIOService
from .latin_utils_dictionary_package_adverb_entry_io import AdverbEntry, AdverbEntryIOService
from .latin_utils_dictionary_package_numeral_entry_io import NumeralEntry, NumeralEntryIOService
from .latin_utils_dictionary_package_preposition_entry_io import PrepositionEntry, PrepositionEntryIOService
from .latin_utils_dictionary_package_conjunction_entry_io import ConjunctionEntry, ConjunctionEntryIOService
from .latin_utils_dictionary_package_interjection_entry_io import InterjectionEntry, InterjectionEntryIOService
from .latin_utils_dictionary_package_pronoun_entry_io import PronounEntry, PronounEntryIOService
from .latin_utils_dictionary_package_propack_entry_io import PropackEntry,PropackEntryIOService 

from ..inflections_package.latin_utils_inflections_package import  get_parts_from_string, WhitEnumIOService
logger = logging.getLogger(__name__)
# --- Core Data Model ---

class PartEntry(BaseModel):
    """
    Expert migration of the Part_Entry variant record.
    Represents the grammatical classification and part-of-speech specific metadata 
    for a Latin dictionary entry.
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    pofs: PartOfSpeechType = Field(default=PartOfSpeechType.X, alias="Pofs")
    
    # Variant fields
    n: Optional[NounEntry] = None
    v: Optional[VerbEntry] = None
    adj: Optional[AdjectiveEntry] = None
    adv: Optional[AdverbEntry] = None
    num: Optional[NumeralEntry] = None
    prep: Optional[PrepositionEntry] = None
    pron : Optional[PronounEntry] = None
    conj: Optional[ConjunctionEntry] = None
    interj: Optional[InterjectionEntry] = None
    pack: Optional[PropackEntry] = None

# --- Migration Service ---

class PartEntryIOService:
    """
    Expert migration of the Part_Entry_IO package body.
    Handles the composite parsing and formatting of part-of-speech records.
    """

    # Corresponds to Default_Width in the Ada specification
    DEFAULT_WIDTH: Final[int] = 15
    # calculated from the sum of the sizes of the variant records
    BINARY_WIDTH = 18

    @staticmethod
    def get_from_string(source: str) -> Tuple[PartEntry, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Part_Entry; Last : out Integer).
        Parses the part-of-speech and its variant data from a fixed-width segment.
        """
        # Note: Ada code uses a 'Low' offset to track progress through the metadata string.
        
        # 1. Parse the Part of Speech identifier (typically first field)
        # Using a slice to simulate Part_Of_Speech_Type_IO behavior
        parts = get_parts_from_string(source,1,0) 
        if ( len(parts) != 1 ) :
            return (PartEntry(),0);
        pofs_str =parts[0][0]
        pofs = WhitEnumIOService.from_string(PartOfSpeechType,pofs_str);
        # next non white space
        index = parts[0][1]
        
        # Segment for variant data starts after POFS
        variant_source = source[index:]
        last_idx = index;
        
        # 2. Case-based delegation to specific POS IO services
        match pofs:
            case PartOfSpeechType.N:
                n_entry, last = NounEntryIOService.get_from_string(variant_source)
                return PartEntry(Pofs=pofs, n=n_entry), last_idx + last
            case PartOfSpeechType.V:
                # Note: SUPINE and VPAR also use VerbEntry data in the original engine
                v_entry, last = VerbEntryIOService.get_from_string(variant_source)
                return PartEntry(Pofs=pofs, v=v_entry), last_idx + last
            case PartOfSpeechType.ADJ:
                adj_entry, last = AdjectiveEntryIOService.get_from_string(variant_source)
                return PartEntry(Pofs=pofs, adj=adj_entry), last_idx + last
            case PartOfSpeechType.ADV:
                adv_entry, last = AdverbEntryIOService.get_from_string(variant_source)
                return PartEntry(Pofs=pofs, adv=adv_entry), last_idx + last
            case PartOfSpeechType.NUM:
                num_entry, last = NumeralEntryIOService.get_from_string(variant_source)
                return PartEntry(Pofs=pofs, num=num_entry), last_idx + last
            case PartOfSpeechType.PREP:
                prep_entry, last = PrepositionEntryIOService.get_from_string(variant_source)
                return  PartEntry(Pofs=pofs, prep=prep_entry), last_idx + last
            case PartOfSpeechType.CONJ:
                conj_entry, last = ConjunctionEntryIOService.get_from_string(variant_source)
                return PartEntry(Pofs=pofs, conj=conj_entry), last_idx 
            case PartOfSpeechType.INTERJ:
                int_entry,last= InterjectionEntryIOService.get_from_string(variant_source)
                # we skip to the first char
                return PartEntry(Pofs=pofs, interj=int_entry), last_idx 
            case PartOfSpeechType.PRON:
                (pron_entry,last) = PronounEntryIOService.get_from_string(variant_source)
                return PartEntry(Pofs=pofs, pron=pron_entry), last_idx +last 
            case PartOfSpeechType.PACK:
                (pack_entry,last) = PropackEntryIOService.get_from_string(variant_source)
                return PartEntry(Pofs=pofs, pack=pack_entry), last_idx +last 
            case _:
                # Handle X, TACKON, PREFIX, SUFFIX (which have null record metadata)
                return PartEntry(Pofs=pofs), last_idx

    @staticmethod
    def put_to_string(item: PartEntry) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Part_Entry).
        Serializes a PartEntry into a fixed-width DICTLINE segment.
        """
        # Starts with the POFS string
        result =f"{WhitEnumIOService.to_string(PartOfSpeechType,item.pofs):>{PartOfSpeechType.get_str_width()}}"
        result += " "
        
        # Appends formatted variant data based on active POFS
        match item.pofs:
            case PartOfSpeechType.N if item.n:
                result += NounEntryIOService.put_to_string(item.n)
            case PartOfSpeechType.V if item.v:
                result += VerbEntryIOService.put_to_string(item.v)
            case PartOfSpeechType.ADJ if item.adj:
                result += AdjectiveEntryIOService.put_to_string(item.adj)
            case PartOfSpeechType.NUM if item.num:
                result += NumeralEntryIOService.put_to_string(item.num)
            case PartOfSpeechType.ADV if item.adv:
                result += AdverbEntryIOService.put_to_string(item.adv)
            case PartOfSpeechType.PREP if item.prep:
                result += PrepositionEntryIOService.put_to_string(item.prep)
            case PartOfSpeechType.CONJ if item.conj:
                result += ConjunctionEntryIOService.put_to_string(item.conj)
            case PartOfSpeechType.INTERJ if item.interj:
                result += InterjectionEntryIOService.put_to_string(item.interj)
            case PartOfSpeechType.PRON if item.pron:
                result += PronounEntryIOService.put_to_string(item.pron)
            case PartOfSpeechType.PACK if item.pack:
                result += PropackEntryIOService.put_to_string(item.pack)
            case _:
                # X, VPAR, SUPINE, etc. provide no additional entry data
                pass

        # Pad the entire record to Default_Width
        return result.ljust(PartEntryIOService.DEFAULT_WIDTH)

    @staticmethod
    def put_to_file(file: TextIO, item: PartEntry) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Part_Entry).
        Writes the PartEntry and its variant metadata to a file stream.
        """
        # Ada: Part_Of_Speech_Type_IO.Put (File, Item.Pofs);
        file.write(f"{item.pofs.value} ")
        
        # Delegates to specific record IO
        match item.pofs:
            case PartOfSpeechType.N if item.n:
                NounEntryIOService.put_to_file(file, item.n)
            case PartOfSpeechType.V if item.v:
                VerbEntryIOService.put_to_file(file, item.v)
            case PartOfSpeechType.ADJ if item.adj:
                AdjectiveEntryIOService.put_to_file(file, item.adj)
            # ... and so on for all parts of speech
            case _:
                pass

    @staticmethod
    def to_bytes(item: PartEntry) -> bytes:
        """Writes structural binary data for the PartEntry variant record."""
        result = WhitEnumIOService.to_bytes(item.pofs)
        match item.pofs:
            case PartOfSpeechType.N if item.n:
                result += NounEntryIOService.to_bytes(item.n)
            case PartOfSpeechType.V if item.v:
                result += VerbEntryIOService.to_bytes(item.v)
            case PartOfSpeechType.ADJ if item.adj:
                result += AdjectiveEntryIOService.to_bytes(item.adj)
            case PartOfSpeechType.NUM if item.num:
                result += NumeralEntryIOService.to_bytes(item.num)
            case PartOfSpeechType.ADV if item.adv:
                result += AdverbEntryIOService.to_bytes(item.adv)
            case PartOfSpeechType.PREP if item.prep:
                result += PrepositionEntryIOService.to_bytes(item.prep)
            case PartOfSpeechType.CONJ if item.conj:
                result += ConjunctionEntryIOService.to_bytes(item.conj)
            case PartOfSpeechType.INTERJ if item.interj:
                result += InterjectionEntryIOService.to_bytes(item.interj)
            case PartOfSpeechType.PRON if item.pron:
                result += PronounEntryIOService.to_bytes(item.pron)
            case PartOfSpeechType.PACK if item.pack:
                result += PropackEntryIOService.to_bytes(item.pack)
        return result.ljust(PartEntryIOService.BINARY_WIDTH, b'\x00')

    @staticmethod
    def from_bytes(data: bytes) -> Tuple[PartEntry, int]:
        """Reads structural binary data for the PartEntry variant record."""
        (pofs,bytes_read) = WhitEnumIOService.from_bytes(PartOfSpeechType, data)
        variant_data = data[bytes_read:]
        
        match pofs:
            case PartOfSpeechType.N:
                entry, last = NounEntryIOService.from_bytes(variant_data)
                return PartEntry(Pofs=pofs, n=entry), PartEntryIOService.BINARY_WIDTH
            case PartOfSpeechType.V:
                entry, last = VerbEntryIOService.from_bytes(variant_data)
                return PartEntry(Pofs=pofs, v=entry), PartEntryIOService.BINARY_WIDTH
            case PartOfSpeechType.ADJ:
                entry, last = AdjectiveEntryIOService.from_bytes(variant_data)
                return PartEntry(Pofs=pofs, adj=entry), PartEntryIOService.BINARY_WIDTH
            case PartOfSpeechType.ADV:
                entry, last = AdverbEntryIOService.from_bytes(variant_data)
                return PartEntry(Pofs=pofs, adv=entry), PartEntryIOService.BINARY_WIDTH
            case PartOfSpeechType.NUM:
                entry, last = NumeralEntryIOService.from_bytes(variant_data)
                return PartEntry(Pofs=pofs, num=entry), PartEntryIOService.BINARY_WIDTH
            case PartOfSpeechType.PREP:
                entry, last = PrepositionEntryIOService.from_bytes(variant_data)
                return PartEntry(Pofs=pofs, prep=entry), PartEntryIOService.BINARY_WIDTH
            case PartOfSpeechType.CONJ:
                entry, last = ConjunctionEntryIOService.from_bytes(variant_data)
                return PartEntry(Pofs=pofs, conj=entry), PartEntryIOService.BINARY_WIDTH
            case PartOfSpeechType.INTERJ:
                entry, last = InterjectionEntryIOService.from_bytes(variant_data)
                return PartEntry(Pofs=pofs, interj=entry), PartEntryIOService.BINARY_WIDTH
            case PartOfSpeechType.PRON:
                entry, last = PronounEntryIOService.from_bytes(variant_data)
                return PartEntry(Pofs=pofs, pron=entry), PartEntryIOService.BINARY_WIDTH
            case PartOfSpeechType.PACK:
                entry, last = PropackEntryIOService.from_bytes(variant_data)
                return PartEntry(Pofs=pofs, pack=entry), PartEntryIOService.BINARY_WIDTH
            case _:
                return PartEntry(Pofs=pofs), PartEntryIOService.BINARY_WIDTH
# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .dictionary_package import PartEntry

class PartEntryIOService:
    DEFAULT_WIDTH: int = 15
    @staticmethod
    def get_from_string(source: str) -> Tuple[PartEntry, int]: ...
    @staticmethod
    def put_to_string(item: PartEntry) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: PartEntry) -> None: ...
"""
