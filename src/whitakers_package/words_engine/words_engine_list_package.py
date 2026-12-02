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
#  --  SCROLL_LINE_NUMBER : INTEGER := 0;
#  --  OUTPUT_SCROLL_COUNT : INTEGER := 0;
#  --
#  -- This file contains the key routine `List_Stems`; this currently uses too
#  -- much state; ideally it should be a pure function, and making it so is
#  -- an important step in simplifying WORDS and exposing its engine to other
#  -- interfaces.
#  --
#  -- `List_Stems` contains a *lot* of duplicated code that could be factored
#  -- out, to be marked with "FACTOR OUT".

from __future__ import annotations
from typing import Final, List, Optional, Tuple, TextIO, Dict as PyDict, Any
from pydantic import BaseModel, Field, ConfigDict
from pathlib import Path
import functools
import logging
import traceback
import sys

# --- Dependencies (Simulated from Project Context) ---
from ..inflections_package import (
    StemType, InflectionRecord, InflectionRecordIOService,
    PartOfSpeechType, FrequencyType, AgeType, NullStemType, 
    NullInflectionRecord,  ComparisonType,MAX_ENDING_SIZE,
    MAX_MEANING_SIZE, DecnRecord, CaseType, NumberType, GenderType,NumeralSortType,
    TenseType, VoiceType, MoodType, QualityRecord,QualityRecordIOService,VerbKindType
)
from ..inflections_package.latin_utils_inflections_package import WhitEnumIOService
from ..dictionary_package import ParseRecord,DictionaryKind,Null_MNPC
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import DictionaryEntry,NullDictionaryEntry,DictionaryEntryIOService
from ..latin_utils import StringsPackage
from ..support_utils import CharUtils
from ..support_utils import dictionary_form,UniquesPackage
from .words_engine_explanation_package import Explanations  
from .words_engine_pearse_code import Symbol
from .words_engine_list_sweep import  ListSweepService
from .words_engine_pearse_code import PearseCodeService
from .words_engine_put_example_line import PutExampleLineService
from .words_engine_put_stat import PutStatService
from ..latin_utils.latin_utils_all_config import dev_params
from ..latin_utils.latin_utils_all_config import word_params
from ..latin_utils.latin_utils_all_config import config
from .words_context import word_package
from ..support_utils import support_utils_addons_package_suffix_entry_io
from ..inflections_package import EndingRecord
from ..inflections_package.latin_utils_inflections_package_adverb_record_io import AdverbRecordIOService,AdverbRecord
from ..inflections_package.latin_utils_inflections_package_adjective_record_io import AdjectiveRecordIOService,AdjectiveRecord

logger = logging.getLogger(__name__)


class ListPackageError(Exception):
    pass

class UnexpectedExceptionInListStems(ListPackageError):
    pass

class StemInflectionRecord(BaseModel):
    model_config = ConfigDict(validate_assignment=True, frozen=True)
    stem: StemType = NullStemType
    ir: InflectionRecord = Field(default_factory=lambda: NullInflectionRecord)
    def __str__(self) -> str :
        return StemInflectionRecordIOService.to_string(self)

class StemInflectionRecordIOService:
    @staticmethod
    def to_bytes(record: StemInflectionRecord) -> bytes:
        raise NotImplementedError("Binary struct packing for StemInflectionRecord required")
        
    @staticmethod
    def from_bytes(data: bytes) -> StemInflectionRecord:
        raise NotImplementedError("Binary struct unpacking for StemInflectionRecord required")
    @staticmethod 
    def to_string(item: StemInflectionRecord) -> str :
        return f"stem: {item.stem} ir: {InflectionRecordIOService.put_to_string(item.ir)}"

class DictionaryMNPCRecord(BaseModel):
    model_config = ConfigDict(validate_assignment=True, frozen=True)
    d_k: DictionaryKind = DictionaryKind.X
    mnpc: int = 0
    de: DictionaryEntry = Field(default_factory=lambda: NullDictionaryEntry)
    def __str__(self) -> str:
        return DictionaryMNPCRecordIOService.to_string(self)

class DictionaryMNPCRecordIOService:
    @staticmethod
    def to_bytes(record: DictionaryMNPCRecord) -> bytes:
        raise NotImplementedError("Binary struct packing for DictionaryMNPCRecord required")
        
    @staticmethod
    def from_bytes(data: bytes) -> DictionaryMNPCRecord:
        raise NotImplementedError("Binary struct unpacking for DictionaryMNPCRecord required")
    @staticmethod
    def to_string(record: DictionaryMNPCRecord) -> str:
        return f"{record.d_k.name} {record.mnpc} {DictionaryEntryIOService.put_to_string(record.de)}"

STEM_INFLECTION_ARRAY_SIZE: Final[int] = 12
STEM_INFLECTION_ARRAY_ARRAY_SIZE: Final[int] = 40
DICTIONARY_MNPC_ARRAY_SIZE: Final[int] = 40
# this was 79 in the original.  Increased to support testing.
MAX_MEANING_PRINT_SIZE: Final[int] = 79
MAX_STEM_SIZE: Final[int] = 18

class WordAnalysis(BaseModel):
    model_config = ConfigDict(validate_assignment=True)
    stem_iaa: List[List[StemInflectionRecord]] = Field(
        default_factory=lambda: [[StemInflectionRecord() for _ in range(STEM_INFLECTION_ARRAY_SIZE)] 
                                 for _ in range(STEM_INFLECTION_ARRAY_ARRAY_SIZE)]
    )
    dict_array: List[DictionaryMNPCRecord] = Field(
        default_factory=lambda: [DictionaryMNPCRecord() for _ in range(DICTIONARY_MNPC_ARRAY_SIZE)]
    )
    i_is_pa_last: bool = False
    unknowns: bool = False
    the_word: str = ""
    was_trimmed: bool = False
    xp: Explanations = Field(default_factory=Explanations)
    def __str__(self) -> str :
        return WordAnalysisIOService.to_string(self)

class WordAnalysisIOService:
    @staticmethod
    def to_bytes(record: WordAnalysis) -> bytes:
        raise NotImplementedError("Binary struct packing for WordAnalysis required")
        
    @staticmethod
    def from_bytes(data: bytes) -> WordAnalysis:
        raise NotImplementedError("Binary struct unpacking for WordAnalysis required")
    @staticmethod
    def to_string(item: WordAnalysis) -> str :
        i=0
        ret_str = ""
        while i< len(item.dict_array) :
            ret_str += (f"{i}: {DictionaryMNPCRecordIOService.to_string(item.dict_array[i])}\n");
            j=0
            while j< len(item.stem_iaa[i]) :
                ret_str += (f"    STEMS {j}: {StemInflectionRecordIOService.to_string(item.stem_iaa[i][j])}\n");
                j=j+1
            i=i+1
        return ret_str
        


INFLECTION_FREQUENCY: Final[PyDict[FrequencyType, str]] = {
    FrequencyType.X: "        ", FrequencyType.A: "mostfreq", FrequencyType.B: "sometime",
    FrequencyType.C: "uncommon", FrequencyType.D: "infreq  ", FrequencyType.E: "rare    ",
    FrequencyType.F: "veryrare", FrequencyType.I: "inscript"
}

INFLECTION_AGE: Final[PyDict[AgeType, str]] = {
    AgeType.X: "Always  ", AgeType.A: "Archaic ", AgeType.B: "Early   ", AgeType.C: "Classic ",
    AgeType.D: "Late    ", AgeType.E: "Later   ", AgeType.F: "Medieval", AgeType.G: "Scholar ",
    AgeType.H: "Modern  "
}

DICTIONARY_FREQUENCY: Final[PyDict[FrequencyType, str]] = {
    FrequencyType.X: "        ", FrequencyType.A: "veryfreq", FrequencyType.B: "frequent",
    FrequencyType.C: "common  ", FrequencyType.D: "lesser  ", FrequencyType.E: "uncommon",
    FrequencyType.F: "veryrare", FrequencyType.I: "inscript", FrequencyType.M: "graffiti",
    FrequencyType.N: "Pliny   "
}

DICTIONARY_AGE: Final[PyDict[AgeType, str]] = {
    AgeType.X: "        ", AgeType.A: "Archaic ", AgeType.B: "Early   ", AgeType.C: "Classic ",
    AgeType.D: "Late    ", AgeType.E: "Later   ", AgeType.F: "Medieval", AgeType.G: "NeoLatin",
    AgeType.H: "Modern  "
}

class ListPackageService:

    def __init__(self):
        self.scroll_line_number: int = 0
        self.output_screen_size: int = 24  
        self.line_number: int = 0
        self.word_number: int = 0
        self.unknowns_file: Optional[TextIO] = None

    @staticmethod
    def get_max_meaning_size() -> int:
        # in the ADA, this was two different sizes but the way sys.stdout is redefined makes that no longer work.
        return MAX_MEANING_PRINT_SIZE

    @staticmethod
    def put_pearse_code( code: Symbol) -> None:
        if dev_params.state.get("Do_Pearse_Codes", False):
            sys.stdout.write(PearseCodeService.pearse_format(code))

    def put_dictionary_flags(self , de: DictionaryEntry) -> bool:
        hit = False
        if word_params.get_flag("Show_Age") or DICTIONARY_AGE.get(de.tran.age, "").strip():
            sys.stdout.write(f"  {DICTIONARY_AGE.get(de.tran.age, '')}")
            hit = True
        if (word_params.get_flag("Show_Frequency") or de.tran.freq.value >= FrequencyType.D.value) and \
           DICTIONARY_FREQUENCY.get(de.tran.freq, "").strip():
            sys.stdout.write(f"  {DICTIONARY_FREQUENCY.get(de.tran.freq, '')}")
            hit = True
        return hit

    def put_dictionary_form(self , d_k: DictionaryKind, mnpc: int, de: DictionaryEntry) -> None:
#  --  Things on this line?
        chit = dhit = ehit = fhit = lhit = False
        dict_line_num = int(mnpc)
        if  de == NullDictionaryEntry  :
            return


        if word_params.get_flag("Do_Dictionary_Forms"):
            self.put_pearse_code(Symbol.CITATION_FORM)
            if dev_params.state.get("Do_Pearse_Codes", False): 
                dhit = True
            
            form = dictionary_form(de)
            if form:
                sys.stdout.write(f"{form}  ")
                dhit = True

        if dev_params.state.get("Show_Dictionary_Codes", False) and de.part.pofs not in (PartOfSpeechType.TACKON, PartOfSpeechType.PREFIX, PartOfSpeechType.SUFFIX):
            sys.stdout.write(f" [{de.tran.age.name}{de.tran.area.name}{de.tran.geo.name}{de.tran.freq.name}{de.tran.source.name}]  ")
            chit = True

        if dev_params.state.get("Show_Dictionary", False):
            sys.stdout.write(f"{d_k.name[:3]}>")
            ehit = True

        if dev_params.state.get("Show_Dictionary_Line", False) and dict_line_num > 0:
            sys.stdout.write(f"({dict_line_num})")
            lhit = True

        fhit = self.put_dictionary_flags( de)

        if any([chit, dhit, ehit, fhit, lhit]):
            sys.stdout.write("\n")

    def constructed_meaning(self, sr: StemInflectionRecord, dm: DictionaryMNPCRecord) -> str:
#  --  Constructs the meaning for NUM from NUM.SORT and NUM_VALUE
        if dm.de.part.pofs != PartOfSpeechType.NUM:
            return ""
        
        n = dm.de.part.num.value
        if sr.ir.qual.pofs != PartOfSpeechType.NUM:
#  -- there is fix so POFS is not NUM
            return StringsPackage.head(f"Number {n}", MAX_MEANING_SIZE)

#  --  Normal parse
        match sr.ir.qual.num.sort:
            case NumeralSortType.Card: return StringsPackage.head(f"{n} - (CARD answers 'how many');", MAX_MEANING_SIZE)
            case NumeralSortType.Ord:  return StringsPackage.head(f"{n}th - (ORD, 'in series'); (a/the) {n}th (part) (fract w/pars?);", MAX_MEANING_SIZE)
            case NumeralSortType.Dist: return StringsPackage.head(f"{n} each/apiece/times/fold/together/at a time - 'how many each'; by {n}s; ", MAX_MEANING_SIZE)
            case NumeralSortType.Adverb: return StringsPackage.head(f"{n} times, on {n} occasions - (ADVERB answers 'how often');", MAX_MEANING_SIZE)
            case _: return ""

    def put_meaning_line(self , sr: StemInflectionRecord, dm: DictionaryMNPCRecord, 
                         mm: int, xp: Explanations, used_meanings: List[bool]) -> None:
        
        def _put_meaning(raw: str):
#  --  Takes vertical bars from beginning of MEAN and TRIMs
#  --  Handles the MM screen line limit and TRIM_BAR, then TRIMs
            clean = raw.replace('|', '').strip()
            sys.stdout.write(StringsPackage.head(clean, mm).strip() + "\n")

        def _put_word_meaning(meaning: str, code: Symbol):
            if not used_meanings[dm.d_k.value]:
                self.put_pearse_code(code)
                _put_meaning(meaning)
                used_meanings[dm.d_k.value] = True

        match dm.d_k:
            case DictionaryKind.Rrr: _put_word_meaning(xp.rrr_meaning, Symbol.GLOSS)
            case DictionaryKind.Nnn: _put_word_meaning(xp.nnn_meaning, Symbol.TRICK)
            case DictionaryKind.Xxx: _put_word_meaning(xp.xxx_meaning, Symbol.TRICK)
            case DictionaryKind.Yyy: _put_word_meaning(xp.yyy_meaning, Symbol.TRICK)
            case DictionaryKind.Ppp: _put_word_meaning(xp.ppp_meaning, Symbol.TRICK) 
            case DictionaryKind.Addons:
                self.put_pearse_code(Symbol.TRICK)
                # Fallback to general meaning lookup if specific Addon means missing
                _put_meaning(word_package.addons.means[dm.mnpc])
            case _:
                self.put_pearse_code(Symbol.GLOSS)
                if dm.de.part.pofs == PartOfSpeechType.NUM and dm.de.part.num.value > 0:
#  --  Constructed MEANING
                    sys.stdout.write(self.constructed_meaning(sr, dm) + "\n")
                elif dm.d_k == DictionaryKind.Unique:
                    _put_meaning(word_package.uniques.uniques_de[dm.mnpc].mean)
                else:
                    _put_meaning(dm.de.mean)

    def cycle_over_pa(self, pa: List[ParseRecord], pa_last: int, raw_word: str) -> Tuple[List[List[StemInflectionRecord]], List[DictionaryMNPCRecord], bool]:
#  --  Convert from PARSE_RECORDs to DICTIONARY_MNPC_RECORD
#  --    and STEM_INFLECTION_RECORD
        sraa = [[StemInflectionRecord() for _ in range(STEM_INFLECTION_ARRAY_SIZE)] for _ in range(STEM_INFLECTION_ARRAY_ARRAY_SIZE)]
        dma = [DictionaryMNPCRecord() for _ in range(DICTIONARY_MNPC_ARRAY_SIZE)]
        i_idx = 0
        j_idx = -1  
        odm = DictionaryMNPCRecord()
        dea = NullDictionaryEntry

        try:
            while i_idx < pa_last:
#  --  I cycles over full PA array
                rec = pa[i_idx]
                odm = DictionaryMNPCRecord()

                if rec.d_k == DictionaryKind.Unique:
                    j_idx += 1
                    sraa[j_idx][0] = StemInflectionRecord(stem=rec.stem, ir=rec.ir)
                    dma[j_idx] = DictionaryMNPCRecord(d_k=DictionaryKind.Unique, mnpc=rec.mnpc, de=word_package.uniques.uniques_de[rec.mnpc])
                    i_idx += 1
                else:
                    k_idx = 0
                    pofs = rec.ir.qual.pofs
                    while i_idx < pa_last and pa[i_idx].ir.qual.pofs == pofs:
                        curr = pa[i_idx]
                        
                        if pofs in (PartOfSpeechType.N, PartOfSpeechType.PRON, PartOfSpeechType.PACK, PartOfSpeechType.ADJ, PartOfSpeechType.NUM):
                            if pofs == PartOfSpeechType.NUM and curr.d_k == DictionaryKind.Rrr:
#  -- Roman numeral
                                dea = NullDictionaryEntry
#  -- K indexes within the MNPCA array -- Initialise
#  -- J indexes the number of MNPCA arrays - Next MNPCA
                                j_idx += 1
                                k_idx = 0
                                sraa[j_idx][k_idx] = StemInflectionRecord(stem=curr.stem, ir=curr.ir)
                                dma[j_idx] = DictionaryMNPCRecord(d_k=curr.d_k, mnpc=curr.mnpc, de=dea)
                                odm = dma[j_idx]
                            elif curr.mnpc != odm.mnpc:
                                # Mock Read
                                dea = word_package.read_dictionary_entry(curr.d_k,curr.mnpc)
#  -- K indexes within the MNPCA array -- Initialise
#  -- J indexes the number of MNPCA arrays - Next MNPCA
                                j_idx += 1
                                k_idx = 0
                                sraa[j_idx][k_idx] = StemInflectionRecord(stem=curr.stem, ir=curr.ir)
                                dma[j_idx] = DictionaryMNPCRecord(d_k=curr.d_k, mnpc=curr.mnpc, de=dea)
                                odm = dma[j_idx]
                            else:
#  -- K indexes within the MNPCA array -- Next MNPC
                                k_idx += 1
                                sraa[j_idx][k_idx] = StemInflectionRecord(stem=curr.stem, ir=curr.ir)

                        elif pofs in (PartOfSpeechType.V, PartOfSpeechType.VPAR, PartOfSpeechType.SUPINE):
                            if curr.mnpc != odm.mnpc and curr.d_k != DictionaryKind.Ppp:
#  --  Encountering new MNPC
                                if curr.d_k != DictionaryKind.Ppp:
                                    dea = word_package.read_dictionary_entry(curr.d_k,curr.mnpc)
                                else:
                                    dea = NullDictionaryEntry
#  --  use previous DEA
#  -- K indexes within the MNPCA array -- Initialise
#  -- J indexes the number of MNPCA arrays - Next MNPCA
                                j_idx += 1
                                k_idx = 0
                                sraa[j_idx][k_idx] = StemInflectionRecord(stem=curr.stem, ir=curr.ir)
                                dma[j_idx] = DictionaryMNPCRecord(d_k=curr.d_k, mnpc=curr.mnpc, de=dea)
                                odm = dma[j_idx]
                            else:
#  --  K indexes within the MNPCA array  - Next MNPC
                                k_idx += 1
                                sraa[j_idx][k_idx] = StemInflectionRecord(stem=curr.stem, ir=curr.ir)

                        else:
#  --TEXT_IO.PUT_LINE ("Others");
                            if odm.d_k != curr.d_k or odm.mnpc != curr.mnpc:
#  --  Encountering new single (K only 1)
                                if curr.mnpc != 0:
                                    if curr.d_k == DictionaryKind.Addons:
                                        dea = NullDictionaryEntry
#  --  Fix for ADDONS in MEANS, not DICT_IO
                                    else:
                                        dea = word_package.read_dictionary_entry(curr.d_k,curr.mnpc)
                                else:
#  --  Has no dictionary to read
                                    dea = NullDictionaryEntry
#  -- K indexes within the MNPCA array -- Initialise
#  -- J indexes the number of MNPCA arrays - Next MNPCA
                                j_idx += 1
                                k_idx = 0
                                sraa[j_idx][k_idx] = StemInflectionRecord(stem=curr.stem, ir=curr.ir)
                                dma[j_idx] = DictionaryMNPCRecord(d_k=curr.d_k, mnpc=curr.mnpc, de=dea)
                                odm = dma[j_idx]
#  --else
#  --  K := K + 1;
#  --  K indexes within the MNPCA array  - Next MNPC
#  --  SRAA (J)(K) := (PA (I).STEM, PA (I).IR);
                            
                            i_idx += 1
#  --  I cycles over full PA array
#  --  Since Other is only one, don't loop
                            break

                        i_idx += 1
#  --  I cycles over full PA array

            return sraa, dma, i_idx == pa_last
        except Exception as e:
            PutStatService.put_stat(dev_params,f"EXCEPTION LS at {raw_word} - {e}")
            traceback.print_exc()
            raise

    def put_inflection(self, config: Any , sr: StemInflectionRecord, dm: DictionaryMNPCRecord) -> None:
#  --  Handles Putting ONLY_MEAN, PEARSE_CODES, CAPS, QUAL, V_KIND, FLAGS
#  --TEXT_IO.PUT_LINE ("PUT_INFLECTION ");
        if word_params.get_flag("Do_Only_Meanings") or config == "ONLY_MEANINGS":
            return

        if dm.d_k == DictionaryKind.Addons: 
            self.put_pearse_code(Symbol.AFFIX)
        elif dm.d_k in (DictionaryKind.Xxx, DictionaryKind.Yyy): 
            self.put_pearse_code(Symbol.TRICK)
        else: 
            self.put_pearse_code( Symbol.INFLECTION)

        sys.stdout.write(sr.stem.strip())
        if sr.ir.ending.size > 0:
            sys.stdout.write(f".{sr.ir.ending.suf.strip()}")

        col = 25 if dev_params.state.get("Do_Pearse_Codes", False) else 22
        sys.stdout.write(" " * max(1, col - len(sr.stem.strip()) - (sr.ir.ending.size + 1 if sr.ir.ending.size > 0 else 0)))

        if sr.ir != NullInflectionRecord:
            qual_str_list = []
            qs = QualityRecordIOService.put_to_string(sr.ir.qual).ljust(35)
            qual_str_list.append(qs)
            
            passive_start = 15  
            passive_finish = passive_start + 4
            ppl_start = 23
            ppl_finish = ppl_start + 6 # PASSIVE
            
            if dm.d_k in (DictionaryKind.General, DictionaryKind.Special, DictionaryKind.Local):
                if sr.ir.qual.pofs == PartOfSpeechType.V and dm.de.part.v.kind == VerbKindType.Dep:
                    qual_str_list.clear()
                    nqs = qs.replace("PASSIVE","       ")
                    qual_str_list.append(nqs)
                    # not sure what this is doing.  PASSIVE is removed below by the ADA not PPL
                elif sr.ir.qual.pofs == PartOfSpeechType.VPAR and dm.de.part.v.kind == VerbKindType.Dep and sr.ir.qual.vpar.tense_voice_mood.mood == MoodType.Ppl:
                    svstr = qual_str_list
                    qual_str_list.clear()
                    nqs = qs.replace("PASSIVE","       ")
                    tqs = nqs.replace("ACTIVE","       ")
                    qual_str_list.append(tqs)
            
            sys.stdout.write("".join(qual_str_list))

            if word_params.get_flag("Show_Age") or sr.ir.age != AgeType.X:
#  --  Warn even if not to show AGE
                sys.stdout.write(f"  {INFLECTION_AGE.get(sr.ir.age, '')}")
            if (word_params.get_flag("Show_Frequency") or sr.ir.freq.value >= FrequencyType.C.value):
#  --  Warn regardless
                sys.stdout.write(f"  {INFLECTION_FREQUENCY.get(sr.ir.freq, '')}")
            
            sys.stdout.write("\n")
#  --  SPR:  This fixes exceptions on some UNIQUES (e.g., mavis)
#  --        which do not have PART entries.
            if dm.de != NullDictionaryEntry:
                PutExampleLineService.put_example_line(config,  sr.ir, dm.de)
#  --  Only full when DO_EXAMPLES
        else:
            sys.stdout.write("\n")

    def put_parse_details(self, config: Any , wa: WordAnalysis) -> None:
#  -- output the details of a word or group of words
#  --
#  -- this might handle a group of words, e.g., "factus est"
        mm = self.get_max_meaning_size()
        osra = [StemInflectionRecord() for _ in range(STEM_INFLECTION_ARRAY_SIZE)]
        used_meanings = [False] * 40

        for j in range(DICTIONARY_MNPC_ARRAY_SIZE):
            dm = wa.dict_array[j]
#  -- hack to work around static/dynamic schizophrenia
            if dm.mnpc == 0 and dm.d_k == DictionaryKind.X:
                return

            sra = wa.stem_iaa[j]
#  --  Skips one identical SRA no matter what comes next
            if sra != osra:
                for k in range(STEM_INFLECTION_ARRAY_SIZE):
                    if sra[k].stem == NullStemType and sra[k].ir == NullInflectionRecord:
                        break
                    self.put_inflection(config, sra[k], dm)
                    if sra[k].stem.startswith("PPL"):
                        sys.stdout.write(StringsPackage.head(wa.xp.ppp_meaning, mm) + "\n")
                osra = sra

            if j == 0 or dictionary_form(dm.de) != dictionary_form(wa.dict_array[j-1].de):
#  --  Handles PEARSE_CODES and DICTIONARY_FORM (which has FLAGS) and D_K
#  --  The Pearse 02 is handled in PUT_DICTIONARY_FORM
#  --  Put at first chance, skip duplicates
                self.put_dictionary_form( dm.d_k, dm.mnpc, dm.de)

            if dm.d_k not in (DictionaryKind.General, DictionaryKind.Special, DictionaryKind.Unique) or \
               j + 1 >= DICTIONARY_MNPC_ARRAY_SIZE or dm.de.mean != wa.dict_array[j+1].de.mean:
#  --  Handle simple multiple MEAN with same IR and FORM
#  --  by anticipating duplicates and waiting until change
                self.put_meaning_line( sra[0], dm, mm, wa.xp, used_meanings)

            if not wa.i_is_pa_last and self.scroll_line_number > self.output_screen_size:
                input("Press Enter to continue...")
                self.scroll_line_number = 0

    '''
    def fix_adverb(self, pa: List[ParseRecord], pa_last: int, xp: Explanations) -> Tuple[List[ParseRecord], int, Explanations]:
        j1 = j2 = j = 0
        
        for i in range(pa_last - 1, -1, -1):
            if pa[i].ir.qual.pofs == PartOfSpeechType.ADJ and \
               (pa[i].ir.qual.adj.case == CaseType.Voc and pa[i].ir.qual.adj.number == NumberType.S and \
                pa[i].ir.qual.adj.gender == GenderType.M):
                
                j = i
                while j >= 0:
                    if pa[j].ir.qual.pofs != PartOfSpeechType.ADJ:
                        j2 = j
                        break
                    j -= 1
                    
                while j >= 0:
                    if pa[j].ir.qual.pofs not in (PartOfSpeechType.TACKON, PartOfSpeechType.PREFIX, PartOfSpeechType.SUFFIX):
                        j1 = j
                        break
                    j -= 1

                for j_idx in range(j1 + 1, j2 + 1):
                    pa[pa_last + j_idx - j1] = pa[j_idx]
                    
                pa_last = pa_last + j2 - j1 + 1
                pa.insert(pa_last, pa[j2 + 1])
                
                # Mock appending PPP record
                pa.insert(pa_last, ParseRecord(stem="e", d_k=DictionaryKind.Ppp))
                pa_last += 1

                if pa[j2 + 1].ir.qual.adj.comparison == ComparisonType.Pos:
                    xp.ppp_meaning = StringsPackage.head("-ly; -ily;  Converting ADJ to ADV", MAX_MEANING_SIZE)
                elif pa[j2 + 1].ir.qual.adj.comparison == ComparisonType.Super:
                    xp.ppp_meaning = StringsPackage.head("-estly; -estily; most -ly, very -ly  Converting ADJ to ADV", MAX_MEANING_SIZE)
        return pa, pa_last, xp
    '''
    def fix_adverb(self, pa: List[ParseRecord], pa_last: int, xp: Explanations) -> Tuple[List[ParseRecord], int, Explanations]:
        j1 =  j = 0
        j2=-1
    
        for i in range(pa_last - 1, -1, -1):
            qual = pa[i].ir.qual
            if qual.pofs == PartOfSpeechType.ADJ:
                adj = qual.adj
            
                # ADA: (Pa(I).IR.Qual.Adj = ((1, 1), Voc, S, M, Pos)
                is_pos_match = (
                    adj.declension.which == 1 and 
                    adj.declension.var == 1 and
                    adj.case == CaseType.Voc and 
                    adj.number == NumberType.S and
                    adj.gender == GenderType.M and 
                    adj.comparison == ComparisonType.Pos
                )
            
                # ADA: OR (Of_Case = Voc and Number = S and Gender = M and Comparison = Super)
                is_super_match = (
                    adj.case == CaseType.Voc and 
                    adj.number == NumberType.S and
                    adj.gender == GenderType.M and 
                    adj.comparison == ComparisonType.Super
                )
            
                if is_pos_match or is_super_match:
                    j = i
                
                    # Back through other ADJ cases
#  --Back through other ADJ cases
                    while j >= 0:
                        if pa[j].ir.qual.pofs != PartOfSpeechType.ADJ:
                            j2 = j
#  --  J2 is first (reverse) that is not ADJ
                            break
                        j -= 1
                    
                    # Sweep up associated fixes (Prefixes/Tackons/Suffixes)
#  --  Sweep up associated fixes
                    while j >= 0:
                        if pa[j].ir.qual.pofs not in (PartOfSpeechType.TACKON, PartOfSpeechType.PREFIX, PartOfSpeechType.SUFFIX):
                            j1 = j
#  --  J1 is first (reverse) that is not XONS
                            break
                        j -= 1

                    # Safely copy the identified prefix sequence and the stem to the end 
                    # (Fixing ADA's off-by-one overwrite bug by cleanly iterating j1+1 to j2+1)
                    # this was ported as j2+2 but j1 and j2 can be zero.
                    for j_idx in range(j1 + 1, j2  + 1):
                        if pa_last < len(pa):
                            pa[pa_last] = pa[j_idx]
                        else:
                            pa.append(pa[j_idx])
                        pa_last += 1
                
                    # Full parity generation of the PPP ParseRecord
#  --PARSE_RECORD_IO.PUT (PA (PA_LAST)); TEXT_IO.NEW_LINE;
                    ppp_ir = InflectionRecord(
                        qual=QualityRecord(Pofs=PartOfSpeechType.SUFFIX),
                        key=0,
                        ending=EndingRecord(),
                        age=AgeType.X,
                        freq=FrequencyType.B
                    )
                    ppp_rec = ParseRecord(
                        stem="e".ljust(MAX_STEM_SIZE),
                        ir=ppp_ir,
                        d_k=DictionaryKind.Ppp,
                        mnpc=Null_MNPC
                    )
                    if pa_last < len(pa):
                        pa[pa_last] = ppp_rec
                    else:
                        pa.append(ppp_rec)
                    pa_last += 1

                    # Handle_Degree parity: Determine Adv comparison and append Adv record
                    base_adj_rec = pa[j2 + 1]
                    adv_comp = base_adj_rec.ir.qual.adj.comparison

                    if adv_comp == ComparisonType.Pos:
                        ending = EndingRecord(size=1, suf="e".ljust(MAX_ENDING_SIZE))
                        caption = "-ly; -ily;  Converting ADJ to ADV"
                    elif adv_comp == ComparisonType.Super:
                        ending = EndingRecord(size=2, suf="me".ljust(MAX_ENDING_SIZE))
                        caption = "-estly; -estily; most -ly, very -ly  Converting ADJ to ADV"
                    else:
                        continue  # Failsafe; unreachable based on prior matches

                    adv_ir = InflectionRecord(
                        qual=QualityRecord(
                            Pofs=PartOfSpeechType.ADV,
                            adv=AdverbRecord(comparison=adv_comp)
                        ),
                        key=0,
                        ending=ending,
                        age=AgeType.X,
                        freq=FrequencyType.B
                    )
                    adv_rec = ParseRecord(
                        stem=base_adj_rec.stem,
                        ir=adv_ir,
                        d_k=base_adj_rec.d_k,
                        mnpc=base_adj_rec.mnpc
                    )

                    if pa_last < len(pa):
                        pa[pa_last] = adv_rec
                    else:
                        pa.append(adv_rec)
                    pa_last += 1

                    xp.ppp_meaning = StringsPackage.head(caption, MAX_MEANING_SIZE)
#  --  PA (I).IR.QUAL.POFS = ADJ
                    
        return pa, pa_last, xp

    def handle_adverb(self, pa: List[ParseRecord], pa_last: int, xp: Explanations) -> Tuple[List[ParseRecord], int, Explanations]:
#  -------  The gimick of adding an ADV if there is only ADJ VOC  ----
#  --TEXT_IO.PUT_LINE ("About to do the ADJ -> ADV kludge");
        has_adverb = any(rec.ir.qual.pofs == PartOfSpeechType.ADV for rec in pa[:pa_last])
        if not has_adverb and word_params.get_flag("Do_Fixes") :
            return self.fix_adverb(pa, pa_last, xp)
        return pa, pa_last, xp

    def write_addons_stats(self, w: str, pa: List[ParseRecord], pa_last: int) -> None:
        if not dev_params.state.get("Write_Statistics_File", False):
            return
            
#  --  Omit rest of Output
#  --  Just to PUT_STAT
        for i in range(pa_last):
            if pa[i].d_k == DictionaryKind.Addons:
                pofs = pa[i].ir.qual.pofs
                caption = ""
                if pofs == PartOfSpeechType.PREFIX: caption = "PREFIX"
                elif pofs == PartOfSpeechType.SUFFIX: caption = "SUFFIX"
                elif pofs == PartOfSpeechType.TACKON: caption = "TACKON"
                
                if caption:
                    PutStatService.put_stat(dev_params,f"ADDON {caption} at {self.line_number:08} {self.word_number:04}   {w[:20]}   {pa[i].stem}  {pa[i].mnpc}")

    def list_unknowns(self , input_line: str, raw_word: str) -> None:
#  -- update local dictionary, and handling of caps, temporarily disabled
        if word_params.get_flag("Write_Output_To_File"):
            self.put_pearse_code(Symbol.UNKNOWNS_2)
            sys.stdout.write(f"{raw_word}".ljust(30))
            sys.stdout.write(f"{self.line_number:7}{self.word_number:7}    ========   UNKNOWN    \n")
        else:
#  --  Just screen Output
            if dev_params.state.get("Do_Pearse_Codes", False):
                sys.stdout.write("04 ")
            sys.stdout.write(f"{raw_word}".ljust(30))
            sys.stdout.write("    ========   UNKNOWN    \n")

        if word_params.get_flag("Write_Unknowns_To_File") and self.unknowns_file:
            if dev_params.state.get("Include_Unknown_Context", False):
                sys.stdout.write(f"{input_line}\n")
                self.unknowns_file.write(f"{input_line}\n")
            
            self.put_pearse_code(Symbol.UNKNOWNS_2)
            self.unknowns_file.write(f"{raw_word}".ljust(30))
            self.unknowns_file.write(f"{self.line_number:7}{self.word_number:7}    ========   UNKNOWN    \n")

        if word_params.get_flag("Do_Stems_For_Unknown"):
            self.list_neighborhood(output, raw_word)
            if word_params.get_flag("Write_Unknowns_To_File") and self.unknowns_file:
                self.list_neighborhood(self.unknowns_file, raw_word)

    def unknown_search(self, unknown: str) -> int:
        index_on = unknown.lower()
        
        def first_two(w: str) -> str:
#  --  'v' could be represented by 'u'
#  --  like the new Oxford Latin Dictionary
#  --  Fixes the first two letters of a word/stem which can be done right
            s = w.lower()
            chars = list(w)
            if len(s) == 1:
                chars[0] = CharUtils.v_to_u_and_j_to_i(w[0])
            elif len(s) > 1:
                chars[0] = CharUtils.v_to_u_and_j_to_i(w[0])
                chars[1] = CharUtils.v_to_u_and_j_to_i(w[1])
            return "".join(chars)
            
        search_term = first_two(index_on)
#  --######################
        # Mock binary search on legacy struct file returning MNPC index
        return 1

    def list_entry(self , d_k: DictionaryKind, mn: int, mm: int) -> None:
        de = DictionaryEntry() # Mock read
        sys.stdout.write("=>  ")
#  --TEXT_IO.PUT_LINE (OUTPUT, DICTIONARY_FORM (DE));
        self.put_dictionary_form(d_k, mn, de)
#  --  so it won't line wrap/Put CR
        sys.stdout.write(StringsPackage.head(de.mean, mm).strip() + "\n")

    def list_neighborhood(self , input_word: str) -> None:
        mm = self.get_max_meaning_size(output)
        unk_mnpc = self.unknown_search(StringsPackage.head(input_word, MAX_STEM_SIZE))
        
        if unk_mnpc > 0:
            sys.stdout.write("----------  Entries in GENERAL Dictionary around the UNKNOWN  ----------\n")
            for mn in range(unk_mnpc - 5, unk_mnpc + 4):
                self.list_entry(output, DictionaryKind.General, mn, mm)

    def analyse_word(self, pa: List[ParseRecord], pa_last: int, raw_word: str, xp: Explanations) -> WordAnalysis:
#  --  Since this procedure weeds out possible parses, if it weeds out all
#  --  (or all of a class) it must fix up the rest of the parse array,
#  --  e.g., it must clean out dangling prefixes and suffixes
        ListSweepService.set_trimmed(False)
        var_pa, var_pa_last, var_xp = self.handle_adverb(pa, pa_last, xp)
        new_pa = var_pa[:var_pa_last]
        new_pa_last  = ListSweepService.list_sweep(new_pa, var_pa_last)
        self.write_addons_stats(raw_word, new_pa, new_pa_last)
        sraa, dma, i_pa_last = self.cycle_over_pa(new_pa, new_pa_last, raw_word)

        return WordAnalysis(
            stem_iaa=sraa, dict_array=dma, i_is_pa_last=i_pa_last,
            was_trimmed = ListSweepService.get_trimmed(),
            unknowns=var_pa_last == 0, the_word=raw_word, xp=var_xp
        )

    def list_stems(self, config: Any , wa: WordAnalysis, input_line: str) -> None:
#  --  This has involved STEMFILE and INFLECTS, no DICTFILE
#  --  PARSE_RECORD is put through the LIST_SWEEP procedure that does TRIMing
#  --  Then, for processing for Output, the data is converted to arrays of
#  --  type STEM_INFLECTION_RECORD, defined above, and
#  --  type DICTIONARY_MNPC_RECORD,
#  --  containing the same data plus the DICTFILE data DICTIONARY_ENTRY
#  --  but breaking it into two arrays allows different manipulation
#  --  These are only within this routine, used to clean up the Output
#  --  Sets + if capitalized
#  --  Strangely enough, it may enter LIST_STEMS with PA_LAST /= 0
#  --  but be weeded and end up with no parse after
#  --                    LIST_SWEEP  -  PA_LAST = 0
        try:
            if wa.unknowns:
#  --  WORD failed
                self.list_unknowns( input_line, wa.the_word)

#  --  Exit if UNKNOWNS ONLY (but had to do STATS above)
            if word_params.get_flag("Do_Unknowns_Only"):
#  --  Omit rest of output
                return

            self.put_parse_details(config, wa)

            if wa.was_trimmed:
                sys.stdout.write('*')
            sys.stdout.write('\n')
        except Exception as e:
            PutStatService.put_stat(dev_params,f"EXCEPTION LS at {self.line_number:08}{self.word_number:04}   {wa.the_word[:20]}")
            raise UnexpectedExceptionInListStems(f"Processing {wa.the_word}") from e
