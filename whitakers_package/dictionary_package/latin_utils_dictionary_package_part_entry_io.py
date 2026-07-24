from __future__ import annotations
from typing import Final, TextIO, Tuple, Optional
from pydantic import BaseModel, Field, ConfigDict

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
# --- Core Data Model ---

class PartEntry(BaseModel):
    """
    Expert migration of the Part_Entry variant record.
    Represents the grammatical classification and part-of-speech specific metadata 
    for a Latin dictionary entry.
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    pofs: PartOfSpeechType = Field(..., alias="Pofs")
    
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

    @staticmethod
    def get_from_string(source: str) -> Tuple[PartEntry, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Part_Entry; Last : out Integer).
        Parses the part-of-speech and its variant data from a fixed-width segment.
        """
        # Note: Ada code uses a 'Low' offset to track progress through the metadata string.
        
        # 1. Parse the Part of Speech identifier (typically first field)
        # Using a slice to simulate Part_Of_Speech_Type_IO behavior
        parts = get_parts_from_string(source,2,0) 
        if ( len(parts) != 2 ) :
            return (PartEntry(),0);
        pofs_str =parts[0][0]
        pofs = WhitEnumIOService.from_string(PartOfSpeechType,pofs_str);
        # parts[1] is the first entry in the varient string which starts at 
        # parts[1][1] - len (parts[1][0])

        # next non white space
        index = parts[1][1] - len(parts[1][0])
        
        # Segment for variant data starts after POFS
        variant_source = source[index:]
        last_idx = index;
        
        # 2. Case-based delegation to specific POS IO services
        print("Start of case",pofs,pofs==PartOfSpeechType.PREP)
        match pofs:
            case PartOfSpeechType.N:
                n_entry, last = NounEntryIOService.get_from_string(variant_source)
                return PartEntry(Pofs=pofs, n=n_entry), last_idx + last
            case PartOfSpeechType.V:
                # Note: SUPINE and VPAR also use VerbEntry data in the original engine
                v_entry, last = VerbEntryIOService.get_from_string(variant_source)
                print("Making Verb entry last is ",last,last_idx)
                return PartEntry(Pofs=pofs, v=v_entry), last_idx + last
            case PartOfSpeechType.ADJ:
                (adj_entry,last)  = AdjectiveEntryIOService.get(variant_source)
                print("Creating partEntry");
                return PartEntry(Pofs=pofs, adj=adj_entry), last_idx + last
            case PartOfSpeechType.ADV:
                adv_entry, last = AdverbEntryIOService.get(variant_source)
                print("Made adv",last_idx,last);
                return PartEntry(Pofs=pofs, adv=adv_entry), last_idx + last
            case PartOfSpeechType.NUM:
                num_entry, last = NumeralEntryIOService.get_from_string(variant_source)
                return PartEntry(Pofs=pofs, num=num_entry), last_idx + last
            case PartOfSpeechType.PREP:
                prep_entry, last = PrepositionEntryIOService.get_from_string(variant_source)
                return  PartEntry(Pofs=pofs, prep=prep_entry), last_idx + last
            case PartOfSpeechType.CONJ:
                conj_entry, last = ConjunctionEntryIOService.get_from_string(variant_source)
                return PartEntry(Pofs=pofs, conj=conj_entry), last_idx - 1
            case PartOfSpeechType.INTERJ:
                int_entry= InterjectionEntryIOService.get(variant_source)
                # we skip to the first char
                return PartEntry(Pofs=pofs, interj=int_entry), last_idx -1
            case PartOfSpeechType.PRON:
                (pron_entry,last) = PronounEntryIOService.get_from_string(variant_source)
                print(type(pron_entry))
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
        result = f"{item.pofs.value:<2} "
        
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
