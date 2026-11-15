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
from typing import Final, List, Optional, Tuple, TextIO, Any
from pydantic import BaseModel, Field, ConfigDict
import logging

from .latin_utils_inflections_package import PartOfSpeechType, get_parts_from_string,WhitEnumIOService
from .latin_utils_inflections_package_noun_record_io import NounRecord, NounRecordIOService
from .latin_utils_inflections_package_pronoun_record_io import PronounRecord, PronounRecordIOService
from .latin_utils_inflections_package_propack_record_io import PropackRecord, PropackRecordIOService
from .latin_utils_inflections_package_adjective_record_io import AdjectiveRecord, AdjectiveRecordIOService
from .latin_utils_inflections_package_numeral_record_io import NumeralRecord, NumeralRecordIOService
from .latin_utils_inflections_package_adverb_record_io import AdverbRecord, AdverbRecordIOService
from .latin_utils_inflections_package_verb_record_io import VerbRecord, VerbRecordIOService
from .latin_utils_inflections_package_vpar_record_io import VparRecord, VparRecordIOService
from .latin_utils_inflections_package_supine_record_io import SupineRecord, SupineRecordIOService
from .latin_utils_inflections_package_preposition_record_io import PrepositionRecord, PrepositionRecordIOService
from .latin_utils_inflections_package_conjunction_record_io import ConjunctionRecord, ConjunctionRecordIOService
from .latin_utils_inflections_package_interjection_record_io import InterjectionRecord, InterjectionRecordIOService
from .latin_utils_inflections_package_tackon_record_io import TackonRecord, TackonRecordIOService
from .latin_utils_inflections_package_prefix_record_io import PrefixRecord, PrefixRecordIOService
from .latin_utils_inflections_package_suffix_record_io import SuffixRecord, SuffixRecordIOService

# --- Core Enumerations and Constants (Dictionary Package Context) ---


# --- Data Models (Implementing Ada Records) ---

logger = logging.getLogger(__name__)

class QualityRecord(BaseModel):
    """
    Master record for Part-of-Speech specific inflectional metadata.
    Coordinates various sub-records (Noun, Verb, etc.) based on POFS #[cite: 2954-2956, 2967-2971].
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    # Discriminant (The "Tag") [cite: 582, 609]
    pofs: PartOfSpeechType = Field(default=PartOfSpeechType.X, alias="Pofs")

    # Variant fields 
    # Only one of these is typically populated based on the value of pofs.
    noun: Optional[NounRecord] = None
    pron: Optional[PronounRecord] = None
    pack: Optional[PropackRecord] = None
    adj: Optional[AdjectiveRecord] = None
    num: Optional[NumeralRecord] = None
    adv: Optional[AdverbRecord] = None
    verb: Optional[VerbRecord] = None
    vpar: Optional[VparRecord] = None
    supine: Optional[SupineRecord] = None
    prep: Optional[PrepositionRecord] = None
    conj: Optional[ConjunctionRecord] = None
    interj: Optional[InterjectionRecord] = None
    tackon: Optional[TackonRecord] = None
    prefix: Optional[PrefixRecord] = None
    suffix: Optional[SuffixRecord] = None

    def __lt__(self, other: "QualityRecord") -> bool:
        if not isinstance(other, QualityRecord):
            return NotImplemented

        # If primary POFS tags differ, compare them directly.
        # Note: If PartOfSpeechType is a standard Enum, use .value. If it's an IntEnum, you can omit .value.
        if self.pofs != other.pofs:
            return self.pofs.value < other.pofs.value
            
        try:
            # Match the Part of Speech and compare variant fields using Python's native tuple comparison
            match self.pofs.name.upper(): # Assuming Enum, mapping by name (e.g., 'N', 'PRON', 'V')
                case "N" if self.noun and other.noun:
                    return (self.noun.declension.which, self.noun.declension.var, self.noun.number, self.noun.nCase, self.noun.gender) < \
                           (other.noun.declension.which, other.noun.declension.var, other.noun.number, other.noun.nCase, other.noun.gender)
                           
                case "PRON" if self.pron and other.pron:
                    return (self.pron.declension.which, self.pron.declension.var, self.pron.number, self.pron.case, self.pron.gender) < \
                           (other.pron.declension.which, other.pron.declension.var, other.pron.number, other.pron.case, other.pron.gender)
                           
                case "PACK" if self.pack and other.pack:
                    return (self.pack.declension.which, self.pack.declension.var, self.pack.number, self.pack.case, self.pack.gender) < \
                           (other.pack.declension.which, other.pack.declension.var, other.pack.number, other.pack.case, other.pack.gender)
                           
                case "ADJ" if self.adj and other.adj:
                    logger.parse("QualityRecord.__lt__ %d %d %s", self.adj.case,other.adj.case,self.adj.case < other.adj.case)
                    return (self.adj.declension.which, self.adj.declension.var, self.adj.number, self.adj.case, self.adj.gender, self.adj.comparison) < \
                           (other.adj.declension.which, other.adj.declension.var, other.adj.number, other.adj.case, other.adj.gender, other.adj.comparison)
                           
                case "ADV" if self.adv and other.adv:
                    return self.adv.comparison < other.adv.comparison
                    
                case "V" if self.verb and other.verb:
                    # Adjust 'tense_voice_mood' based on how you flattened/nested it in your Python VerbRecord
                    return (self.verb.con.which, self.verb.con.var, self.verb.number, 
                            self.verb.tense_voice_mood.tense, self.verb.tense_voice_mood.voice, 
                            self.verb.tense_voice_mood.mood, self.verb.person) < \
                           (other.verb.con.which, other.verb.con.var, other.verb.number, 
                            other.verb.tense_voice_mood.tense, other.verb.tense_voice_mood.voice, 
                            other.verb.tense_voice_mood.mood, other.verb.person)
                            
                case "VPAR" if self.vpar and other.vpar:
                    return (self.vpar.con.which, self.vpar.con.var, self.vpar.number, self.vpar.case, self.vpar.gender) < \
                           (other.vpar.con.which, other.vpar.con.var, other.vpar.number, other.vpar.case, other.vpar.gender)
                           
                case "SUPINE" if self.supine and other.supine:
                    return (self.supine.con.which, self.supine.con.var, self.supine.number, self.supine.of_case, self.supine.gender) < \
                           (other.supine.con.which, other.supine.con.var, other.supine.number, other.supine.of_case, other.supine.gender)
                           
                case "PREP" if self.prep and other.prep:
                    return self.prep.of_case < other.prep.of_case
                    
                case "NUM" if self.num and other.num:
                    return (self.num.declension.which, self.num.declension.var, self.num.number, self.num.case, self.num.gender, self.num.sort) < \
                           (other.num.declension.which, other.num.declension.var, other.num.number, other.num.case, other.num.gender, other.num.sort)
                           
                case "CONJ" | "INTERJ" | "TACKON" | "SUFFIX" | "PREFIX" | "X":
                    return False
                    
        except (AttributeError, TypeError):
            # This replicates the Ada 'exception when Constraint_Error' block
            return self.pofs.value < other.pofs.value
            
        return False

# --- I/O Service Implementation ---

NullQualityRecord = QualityRecord()

class QualityRecordIOService:
    """
    Migration of the Quality_Record_IO package body.
    Coordinates composite parsing for all parts of speech #[cite: 2954-2956, 2967].
    """

    # Corresponds to Default_Width in the Ada package specification #[cite: 3030, 3048]
    # This ensures column alignment in INFLECT.LAT files.
    DEFAULT_WIDTH: Final[int] = 20

    @staticmethod
    def get_from_string(source: str) -> Tuple[QualityRecord, int]:
        """
        Implementation of the Get procedure for strings [cite: 664-686].
        Parses the POFS discriminant and delegates to the appropriate sub-record service.
        """
        # 1. Get the Part of Speech (Discriminant) [cite: 669]
        parts = get_parts_from_string(source,1,0)
        if ( len(parts) != 1 ) :
            return(QualityRecord(),0)
        pofs = WhitEnumIOService.from_string(PartOfSpeechType,parts[0][0]) 
        last = parts[0][1]
        
        # 2. Dispatch based on POFS [cite: 670-686]
        # 'Last' is updated by the sub-service to tell the caller where parsing ended.
        last_idx = last
        match pofs:
            case PartOfSpeechType.N:
                data,last = NounRecordIOService.get_from_string(source[last:])
                return QualityRecord(Pofs=pofs, noun=data), last + last_idx
            case PartOfSpeechType.PRON:
                data, last = PronounRecordIOService.get_from_string(source[last:])
                return QualityRecord(Pofs=pofs, pron=data), last + last_idx
            case PartOfSpeechType.PACK:
                data, last = PropackRecordIOService.get_from_string(source[last:])
                return QualityRecord(Pofs=pofs, pack=data), last + last_idx
            case PartOfSpeechType.ADJ:
                data, last = AdjectiveRecordIOService.get_from_string(source[last:])
                return QualityRecord(Pofs=pofs, adj=data), last + last_idx
            case PartOfSpeechType.NUM:
                data, last = NumeralRecordIOService.get_from_string(source[last:])
                return QualityRecord(Pofs=pofs, num=data), last + last_idx
            case PartOfSpeechType.ADV:
                data, last = AdverbRecordIOService.get_from_string(source[last:])
                return QualityRecord(Pofs=pofs, adv=data), last + last_idx
            case PartOfSpeechType.V:
                data, last = VerbRecordIOService.get_from_string(source[last:])
                return QualityRecord(Pofs=pofs, verb=data), last + last_idx
            case PartOfSpeechType.VPAR:
                data, last = VparRecordIOService.get_from_string(source[last:])
                return QualityRecord(Pofs=pofs, vpar=data), last + last_idx
            case PartOfSpeechType.SUPINE:
                data, last = SupineRecordIOService.get_from_string(source[last:])
                return QualityRecord(Pofs=pofs, supine=data), last + last_idx
            case PartOfSpeechType.PREP:
                data, last = PrepositionRecordIOService.get_from_string(source[last:])
                return QualityRecord(Pofs=pofs, prep=data), last + last_idx
            case PartOfSpeechType.CONJ:
                data, last = ConjunctionRecordIOService.get_from_string(source[last:])
                return QualityRecord(Pofs=pofs, conj=data), last + last_idx
            case PartOfSpeechType.INTERJ:
                data, last = InterjectionRecordIOService.get_from_string(source[last:])
                return QualityRecord(Pofs=pofs, interj=data), last + last_idx
            case PartOfSpeechType.TACKON:
                data, last = TackonRecordIOService.get_from_string(source[last:])
                return QualityRecord(Pofs=pofs, tackon=data), last + last_idx
            case PartOfSpeechType.PREFIX:
                data, last = PrefixRecordIOService.get_from_string(source[last:])
                return QualityRecord(Pofs=pofs, prefix=data), last + last_idx
            case PartOfSpeechType.SUFFIX:
                data, last = SuffixRecordIOService.get_from_string(source[last:])
                return QualityRecord(Pofs=pofs, suffix=data), last + last_idx
            case PartOfSpeechType.X:
                return QualityRecord(Pofs=PartOfSpeechType.X), last + last_idx
            case _:
                return QualityRecord(Pofs=pofs), last + last_idx

    @staticmethod
    def get_from_file(file: TextIO) -> QualityRecord:
        """
        Implementation of the Get procedure for files [cite: 582-604].
        """
        # 1. Read POFS and skip the spacer character [cite: 587]
        #pofs = PartOfSpeechIOService.get_from_file(file)
        #file.read(1) # Replaces Spacer reading [cite: 587]
        pofs = PartOfSpeechType.X
        
        # 2. Dispatch [cite: 588-604]
        match pofs:
            case PartOfSpeechType.N:
                return QualityRecord(Pofs=pofs, noun=NounRecordIOService.get_from_file(file))
            case PartOfSpeechType.PRON:
                return QualityRecord(Pofs=pofs, pron=PronounRecordIOService.get_from_file(file))
            case PartOfSpeechType.PACK:
                return QualityRecord(Pofs=pofs, pack=PropackRecordIOService.get_from_file(file))
            case PartOfSpeechType.ADJ:
                return QualityRecord(Pofs=pofs, adj=AdjectiveRecordIOService.get_from_file(file))
            case PartOfSpeechType.NUM:
                return QualityRecord(Pofs=pofs, num=NumeralRecordIOService.get_from_file(file))
            case PartOfSpeechType.ADV:
                return QualityRecord(Pofs=pofs, adv=AdverbRecordIOService.get_from_file(file))
            case PartOfSpeechType.V:
                return QualityRecord(Pofs=pofs, verb=VerbRecordIOService.get_from_file(file))
            case PartOfSpeechType.VPAR:
                return QualityRecord(Pofs=pofs, vpar=VparRecordIOService.get_from_file(file))
            case PartOfSpeechType.SUPINE:
                return QualityRecord(Pofs=pofs, supine=SupineRecordIOService.get_from_file(file))
            case PartOfSpeechType.PREP:
                return QualityRecord(Pofs=pofs, prep=PrepositionRecordIOService.get_from_file(file))
            case PartOfSpeechType.CONJ:
                return QualityRecord(Pofs=pofs, conj=ConjunctionRecordIOService.get_from_file(file))
            case PartOfSpeechType.INTERJ:
                return QualityRecord(Pofs=pofs, interj=InterjectionRecordIOService.get_from_file(file))
            case PartOfSpeechType.TACKON:
                return QualityRecord(Pofs=pofs, tackon=TackonRecordIOService.get_from_file(file))
            case PartOfSpeechType.PREFIX:
                return QualityRecord(Pofs=pofs, prefix=PrefixRecordIOService.get_from_file(file))
            case PartOfSpeechType.SUFFIX:
                return QualityRecord(Pofs=pofs, suffix=SuffixRecordIOService.get_from_file(file))
            case PartOfSpeechType.X:
                return QualityRecord(Pofs=PartOfSpeechType.X)
            case _:
                return QualityRecord(Pofs=pofs)

    @staticmethod
    def put_to_string(item: QualityRecord) -> str:
        """
        Implementation of the Put procedure for strings [cite: 687-707].
        Note: Fixed-width padding is handled at the end to match Ada behavior[cite: 706].
        """
        # 1. Put POFS and a spacer [cite: 688-689]
        res = f"{WhitEnumIOService.to_string(PartOfSpeechType,item.pofs)} "
        
        # 2. Append sub-record data [cite: 690-705]
        match item.pofs:
            case PartOfSpeechType.N: res += NounRecordIOService.put_to_string(item.noun)
            case PartOfSpeechType.PRON: res += PronounRecordIOService.put_to_string(item.pron)
            case PartOfSpeechType.PACK: res += PropackRecordIOService.put_to_string(item.pack)
            case PartOfSpeechType.ADJ: res += AdjectiveRecordIOService.put_to_string(item.adj)
            case PartOfSpeechType.NUM: res += NumeralRecordIOService.put_to_string(item.num)
            case PartOfSpeechType.ADV: res += AdverbRecordIOService.put_to_string(item.adv)
            case PartOfSpeechType.V: res += VerbRecordIOService.put_to_string(item.verb)
            case PartOfSpeechType.VPAR: res += VparRecordIOService.put_to_string(item.vpar)
            case PartOfSpeechType.SUPINE: res += SupineRecordIOService.put_to_string(item.supine)
            case PartOfSpeechType.PREP: res += PrepositionRecordIOService.put_to_string(item.prep)
            case PartOfSpeechType.CONJ: res += ConjunctionRecordIOService.put_to_string(item.conj)
            case PartOfSpeechType.INTERJ: res += InterjectionRecordIOService.put_to_string(item.interj)
            case PartOfSpeechType.TACKON: res += TackonRecordIOService.put_to_string(item.tackon)
            case PartOfSpeechType.PREFIX: res += PrefixRecordIOService.put_to_string(item.prefix)
            case PartOfSpeechType.SUFFIX: res += SuffixRecordIOService.put_to_string(item.suffix)

        # 3. Fill remainder with spaces [cite: 706]
        return res.ljust(QualityRecordIOService.DEFAULT_WIDTH)

    @staticmethod
    def put_to_file(file: TextIO, item: QualityRecord):
        """
        Implementation of the Put procedure for files [cite: 627-645].
        """
        # 1. Write POFS and spacer [cite: 627]
        file.write(f"{item.pofs.value} ")
        
        # 2. Dispatch to sub-record Put [cite: 628-643]
        match item.pofs:
            case PartOfSpeechType.N: NounRecordIOService.put_to_file(file, item.noun)
            case PartOfSpeechType.PRON: PronounRecordIOService.put_to_file(file, item.pron)
            case PartOfSpeechType.PACK: PropackRecordIOService.put_to_file(file, item.pack)
            case PartOfSpeechType.ADJ: AdjectiveRecordIOService.put_to_file(file, item.adj)
            case PartOfSpeechType.NUM: NumeralRecordIOService.put_to_file(file, item.num)
            case PartOfSpeechType.ADV: AdverbRecordIOService.put_to_file(file, item.adv)
            case PartOfSpeechType.V: VerbRecordIOService.put_to_file(file, item.verb)
            case PartOfSpeechType.VPAR: VparRecordIOService.put_to_file(file, item.vpar)
            case PartOfSpeechType.SUPINE: SupineRecordIOService.put_to_file(file, item.supine)
            case PartOfSpeechType.PREP: PrepositionRecordIOService.put_to_file(file, item.prep)
            case PartOfSpeechType.CONJ: ConjunctionRecordIOService.put_to_file(file, item.conj)
            case PartOfSpeechType.INTERJ: InterjectionRecordIOService.put_to_file(file, item.interj)
            case PartOfSpeechType.TACKON: TackonRecordIOService.put_to_file(file, item.tackon)
            case PartOfSpeechType.PREFIX: PrefixRecordIOService.put_to_file(file, item.prefix)
            case PartOfSpeechType.SUFFIX: SuffixRecordIOService.put_to_file(file, item.suffix)

        # 3. Padding logic: Replicates the spacer fill in Source 644
        # Since we don't have Col(File) natively, the logic is typically handled by 
        # the parent record padding its whole line.

    @staticmethod
    def to_bytes(item: QualityRecord) -> bytes:
        res = WhitEnumIOService.to_bytes(item.pofs)
        match item.pofs:
            case PartOfSpeechType.N: res += NounRecordIOService.to_bytes(item.noun)
            case PartOfSpeechType.PRON: res += PronounRecordIOService.to_bytes(item.pron)
            case PartOfSpeechType.PACK: res += PropackRecordIOService.to_bytes(item.pack)
            case PartOfSpeechType.ADJ: res += AdjectiveRecordIOService.to_bytes(item.adj)
            case PartOfSpeechType.NUM: res += NumeralRecordIOService.to_bytes(item.num)
            case PartOfSpeechType.ADV: res += AdverbRecordIOService.to_bytes(item.adv)
            case PartOfSpeechType.V: res += VerbRecordIOService.to_bytes(item.verb)
            case PartOfSpeechType.VPAR: res += VparRecordIOService.to_bytes(item.vpar)
            case PartOfSpeechType.SUPINE: res += SupineRecordIOService.to_bytes(item.supine)
            case PartOfSpeechType.PREP: res += PrepositionRecordIOService.to_bytes(item.prep)
            case PartOfSpeechType.CONJ: res += ConjunctionRecordIOService.to_bytes(item.conj)
            case PartOfSpeechType.INTERJ: res += InterjectionRecordIOService.to_bytes(item.interj)
            case PartOfSpeechType.TACKON: res += TackonRecordIOService.to_bytes(item.tackon)
            case PartOfSpeechType.PREFIX: res += PrefixRecordIOService.to_bytes(item.prefix)
            case PartOfSpeechType.SUFFIX: res += SuffixRecordIOService.to_bytes(item.suffix)
        return res.ljust(QualityRecordIOService.DEFAULT_WIDTH, b' ')
    @staticmethod
    def from_bytes(data: bytes) -> Tuple[QualityRecord,int]:
        pofs, _ = WhitEnumIOService.from_bytes(PartOfSpeechType,data[:1])
        remaining_data = data[1:]
        match pofs:
            case PartOfSpeechType.N:
                record_data, c = NounRecordIOService.from_bytes(remaining_data)
                return QualityRecord(Pofs=pofs, noun=record_data),QualityRecordIOService.DEFAULT_WIDTH
            case PartOfSpeechType.PRON:
                record_data, c = PronounRecordIOService.from_bytes(remaining_data)
                return QualityRecord(Pofs=pofs, pron=record_data),QualityRecordIOService.DEFAULT_WIDTH
            case PartOfSpeechType.PACK:
                record_data, c = PropackRecordIOService.from_bytes(remaining_data)
                return QualityRecord(Pofs=pofs, pack=record_data),QualityRecordIOService.DEFAULT_WIDTH
            case PartOfSpeechType.ADJ:
                record_data, c = AdjectiveRecordIOService.from_bytes(remaining_data)
                return QualityRecord(Pofs=pofs, adj=record_data),QualityRecordIOService.DEFAULT_WIDTH
            case PartOfSpeechType.NUM:
                record_data, c = NumeralRecordIOService.from_bytes(remaining_data)
                return QualityRecord(Pofs=pofs, num=record_data),QualityRecordIOService.DEFAULT_WIDTH
            case PartOfSpeechType.ADV:
                record_data, c = AdverbRecordIOService.from_bytes(remaining_data)
                return QualityRecord(Pofs=pofs, adv=record_data),QualityRecordIOService.DEFAULT_WIDTH
            case PartOfSpeechType.V:
                record_data,c = VerbRecordIOService.from_bytes(remaining_data)
                return QualityRecord(Pofs=pofs, verb=record_data),QualityRecordIOService.DEFAULT_WIDTH
            case PartOfSpeechType.VPAR:
                record_data, c = VparRecordIOService.from_bytes(remaining_data)
                return QualityRecord(Pofs=pofs, vpar=record_data),QualityRecordIOService.DEFAULT_WIDTH
            case PartOfSpeechType.SUPINE:
                record_data, c = SupineRecordIOService.from_bytes(remaining_data)
                return QualityRecord(Pofs=pofs, supine=record_data),QualityRecordIOService.DEFAULT_WIDTH
            case PartOfSpeechType.PREP:
                record_data, c = PrepositionRecordIOService.from_bytes(remaining_data)
                return QualityRecord(Pofs=pofs, prep=record_data),QualityRecordIOService.DEFAULT_WIDTH
            case PartOfSpeechType.CONJ:
                record_data, c = ConjunctionRecordIOService.from_bytes(remaining_data)
                return QualityRecord(Pofs=pofs, conj=record_data),QualityRecordIOService.DEFAULT_WIDTH
            case PartOfSpeechType.INTERJ:
                record_data, c = InterjectionRecordIOService.from_bytes(remaining_data)
                return QualityRecord(Pofs=pofs, interj=record_data),QualityRecordIOService.DEFAULT_WIDTH
            case PartOfSpeechType.TACKON:
                record_data, c = TackonRecordIOService.from_bytes(remaining_data)
                return QualityRecord(Pofs=pofs, tackon=record_data),QualityRecordIOService.DEFAULT_WIDTH
            case PartOfSpeechType.PREFIX:
                record_data, c = PrefixRecordIOService.from_bytes(remaining_data)
                return QualityRecord(Pofs=pofs, prefix=record_data),QualityRecordIOService.DEFAULT_WIDTH
            case PartOfSpeechType.SUFFIX:
                record_data, c = SuffixRecordIOService.from_bytes(remaining_data)
                return QualityRecord(Pofs=pofs, suffix=record_data),QualityRecordIOService.DEFAULT_WIDTH
            case _:
                return QualityRecord(Pofs=pofs),QualityRecordIOService.DEFAULT_WIDTH

# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple, Any

class QualityRecordIOService:
    DEFAULT_WIDTH: int = 20
    @staticmethod
    def get_from_file(file: TextIO) -> QualityRecord: ...
    @staticmethod
    def put_to_string(item: Any) -> str: ...
"""
def load_dictionary_selection() -> DictionaryKind:
        """Interactively determines dictionary kind from user input #[cite: 2466-2468]."""
        prompt = "What dictionary to use, GENERAL or SPECIAL (Reply G or S) => "
        # In modern Python, we'd use an async console reader or standard input
        user_choice = input(prompt).strip().upper()
        if user_choice.startswith("G"):
            return DictionaryKind.General
        elif user_choice.startswith("S"):
            return DictionaryKind.Special
        else:
            raise ValueError("No such dictionary #[cite: 2469]")

def number_of_stems(part: PartOfSpeechType) -> int:
    """Returns the expected number of stems for a given POS #[cite: 2391-2398]."""
    mapping = {
        PartOfSpeechType.N: 2, PartOfSpeechType.PRON: 2, PartOfSpeechType.PACK: 2,
        PartOfSpeechType.ADJ: 4, PartOfSpeechType.NUM: 4, PartOfSpeechType.ADV: 3, PartOfSpeechType.V: 4,
        PartOfSpeechType.PREP: 1, PartOfSpeechType.CONJ: 1, PartOfSpeechType.INTERJ: 1
    }
    return mapping.get(part, 0)
