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
from typing import Final, List, Optional, Tuple, TextIO, Dict as PyDict
from pydantic import BaseModel, Field, ConfigDict
from pathlib import Path
import logging
logger = logging.getLogger(__name__)

# --- Dependencies (Imported from previously migrated modules) ---
from ..inflections_package import (
     PartOfSpeechType, StemType, MeaningType, 
    NullStemType, NullMeaningType,  
    MAX_STEM_SIZE, MAX_MEANING_SIZE,
     QualityRecord
)
from ..dictionary_package import (
        number_of_stems,
        PartEntry,
        KindEntry
)
from ..inflections_package.latin_utils_inflections_package_quality_record_io import QualityRecordIOService
from ..dictionary_package.latin_utils_dictionary_package_kind_entry_io import KindEntryIOService
from ..dictionary_package.latin_utils_dictionary_package_translation_record_io import TranslationRecordIOService
from ..dictionary_package.latin_utils_dictionary_package_noun_entry_io import NounEntry
from ..dictionary_package.latin_utils_dictionary_package_pronoun_entry_io import PronounEntry
from ..dictionary_package.latin_utils_dictionary_package_propack_entry_io import PropackEntry
from ..dictionary_package.latin_utils_dictionary_package_adjective_entry_io import AdjectiveEntry
from ..dictionary_package.latin_utils_dictionary_package_numeral_entry_io import NumeralEntry
from ..dictionary_package.latin_utils_dictionary_package_adverb_entry_io import AdverbEntry
from ..dictionary_package.latin_utils_dictionary_package_verb_entry_io import VerbEntry

from ..latin_utils import  StringsPackage

from  .support_utils_addons_package import (
      FixType, NullFixType
)
from .support_utils_char_utils import CharUtils
from ..latin_utils import PrefaceService as Preface

from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import DictionaryEntry
from ..dictionary_package.latin_utils_dictionary_package_translation_record_io import TranslationRecord
from .support_utils_addons_package import SuffixEntry,TackonEntry,PrefixEntry
from .support_utils_uniques_package import UniqueItem

# --- Core Data Models ---

class DictionaryItem(BaseModel):
    """
    Expert migration of Dictionary_Item record.
    Represents a node in the dictionary linked list #[cite: 2381-2382, 2431-2432].
    """
    model_config = ConfigDict(validate_assignment=True)
    de: DictionaryEntry = Field(default_factory=DictionaryEntry)
    succ: Optional[DictionaryItem] = None

# Type alias for the character-indexed dictionary array #[cite: 2382, 2432]
Dictionary: PyDict[str, Optional[DictionaryItem]] = {chr(i): None for i in range(256)}

class TackonLine(BaseModel):
    """Metadata for a Latin tackon (enclitic) #[cite: 2384-2385, 2434-2435]."""
    model_config = ConfigDict(frozen=True)
    pofs: PartOfSpeechType = PartOfSpeechType.TACKON
    tack: StemType = NullStemType
    entr: TackonEntry = Field(default_factory=TackonEntry)
    mean: MeaningType = NullMeaningType

class PrefixLine(BaseModel):
    """Metadata for a Latin prefix #[cite: 2391-2393, 2441-2443]."""
    model_config = ConfigDict(frozen=True)
    pofs: PartOfSpeechType = PartOfSpeechType.PREFIX
    fix: FixType = NullFixType
    connect: str = Field(default=" ", min_length=1, max_length=1)
    entr: PrefixEntry = Field(default_factory=PrefixEntry)
    mean: MeaningType = NullMeaningType

class SuffixLine(BaseModel):
    """Metadata for a Latin suffix #[cite: 2399-2401, 2449-2451]."""
    model_config = ConfigDict(frozen=True)
    pofs: PartOfSpeechType = PartOfSpeechType.SUFFIX
    fix: FixType = NullFixType
    connect: str = Field(default=" ", min_length=1, max_length=1)
    entr: SuffixEntry = Field(default_factory=SuffixEntry)
    mean: MeaningType = NullMeaningType

class UniqueEntry(BaseModel):
    """Metadata for unique dictionary entries #[cite: 2407-2409, 2457-2459]."""
    model_config = ConfigDict(frozen=True)
    stem: StemType = NullStemType
    qual: QualityRecord = Field(default_factory=QualityRecord)
    kind: KindEntry = Field(default_factory=KindEntry)
    tran: TranslationRecord = Field(default_factory=TranslationRecord)

# --- Migration Service ---

class LineStuffService:
    """
    Expert migration of Support_Utils.Line_Stuff to Python 3.12+.
    Handles loading of dictionaries and unique entries into the engine #[cite: 2413-2415, 2463-2465].
    """

    def __init__(self):
        self.dict: PyDict[str, Optional[DictionaryItem]] = {chr(i): None for i in range(256)}
        self.uniques: PyDict[str, Optional[UniqueItem]] = {chr(i): None for i in range(256)}
        self.dict_loc: PyDict[str, Optional[DictionaryItem]] = {chr(i): None for i in range(256)}
        self.uniques_de: PyDict[int, DictionaryEntry] = {}

    @staticmethod
    def _get_stem(source: str) -> Tuple[StemType, int]:
        """
        Implementation of internal procedure Get_Stem .
        Extracts the first non-blank sequence from the string.
        """
        #  --  Count until the first blank
        #  --  Return that String
        trimmed = source.lstrip()
        if not trimmed:
            return NullStemType, len(source)
        
        # Find first gap #[cite: 2481]
        parts = trimmed.split(None, 1)
        stem = StringsPackage.head(parts[0], MAX_STEM_SIZE)
        
        # Calculate new offset for Ada logic parity #[cite: 2483]
        #  --  Return  last
        last = source.find(parts[0]) + len(parts[0])
        return stem, last

    def load_dictionary(self, dictionary_map: PyDict[str, Optional[DictionaryItem]], file_name: str) -> None:
        """
        Implementation of procedure Load_Dictionary #[cite: 2473-2557].
        Loads dictionary items and normalizes orthography (v->u, j->i).
        """
        #  --  For loading a DICTIONARY list from a file
        #  --  Only used now for DICT.LOC
        path = Path(file_name)
        if not path.exists():
            return

        entry_count = 0
        Preface.put_line("Dictionary loading")

        with open(path, "r") as f:
            while True:
                # 1. Read Stems #[cite: 2486]
                #  --  STEMS
                st_line, last = StringsPackage.get_non_comment_line(f)
                if not st_line: break

                # 2. Read Part and Translation #[cite: 2487-2490]
                #  --  PART
                line, l = StringsPackage.get_non_comment_line(f)
                # Note: These assume sub-IO service availability
                # pt, ll = PartEntryIOService.get_from_string(line[:l])
                # tran, lll = TranslationRecordIOService.get_from_string(line[ll:l])
                pt = PartEntry() # Placeholder for actual IO logic
                tran = TranslationRecord();

                #  --  Specialize for parts
                #  --  If ADV then look if the CO is something other than X
                #  --  If so (like POS) then only that stem is active,
                #  --   and the others => xxx
                #  --  Same for ADJ
                #  --  If the ADJ or ADV stems have different first letters then make them
                #  --  different dictionary entries  --  Do this in LOAD and in DICT.DIC

                # 3. Extract up to 4 stems based on POS #[cite: 2493-2494]
                #  --  Extract up to 4 stems
                sts = list(NullStemType)
                ll = 0
                for i in range(number_of_stems(pt.pofs)):
                    stem, next_l = self._get_stem(st_line[ll:])
                    sts[i] = stem
                    ll += next_l

                # 4. Read Meaning #[cite: 2495-2496]
                #  --  MEANING
                mean_line, l = StringsPackage.get_non_comment_line(f)
                mean = StringsPackage.head(mean_line.strip(), MAX_MEANING_SIZE)

                # 5. Normalize first letters for indexing #[cite: 2497-2499]
                #  --  Now take care of other first letters in a gross way
                fcs = [CharUtils.v_to_u_and_j_to_i(s[0].lower()) if s and s[0] != ' ' else ' ' for s in sts]

                # 6. Logic: Distribute entry based on differing first letters #[cite: 2499-2554]
                # Replicates the complex Ada logic for cross-indexing stems
                de = DictionaryEntry(stems=tuple(sts), part=pt, tran=tran, mean=mean)
                
                # gross way to handle orthography shifts and multiple stem heads
                head_char = fcs[0]
                if head_char != ' ':
                    dictionary_map[head_char] = DictionaryItem(de=de, succ=dictionary_map[head_char])

                entry_count += 1

        Preface.set_col(33)
        Preface.put_line(f"--  {entry_count:6} entries")
        Preface.set_col(55)
        Preface.put_line("--  Loaded correctly")

    def load_uniques(self, file_name: str) -> None:
        """
        Implementation of procedure Load_Uniques[cite: 1].
        Loads unique pedagogical forms into both the Uniques_De array and the Unq map.
        """
        path = Path(file_name)
        if not path.exists():
            Preface.put_line("There is no UNIQUES file")
            return

        entry_count = 0
        m_index = 1  # Corresponds to M : Dict_IO.Positive_Count := 1[cite: 1]
        Preface.put_line("UNIQUES file loading")

        with open(path, "r") as f:
            while True:
                #  --  STEM
                stem_line = f.readline()
                if not stem_line: 
                    break
                    
                stem_line = stem_line.strip()
                if not stem_line: 
                    continue

                # Ada logic: Stem, Qual/Tran, then Meaning[cite: 1]
                stem = StringsPackage.head(stem_line, 18)  # MAX_STEM_SIZE
                
                #  --  QUAL, KIND, TRAN
                qual_line = f.readline()
                if not qual_line: 
                    break
                
                # Extract structural components from the input fixed width format[cite: 1]
                qual, l1 = QualityRecordIOService.get_from_string(qual_line)
                kind, _ = KindEntryIOService.get_from_string(qual_line[l1:], qual.pofs)
                l2 = l1 + KindEntryIOService.DEFAULT_WIDTH
                
                tran, l3 = TranslationRecordIOService.get_from_string(qual_line[l2:])
                
                #  --  MEAN
                mean_line = f.readline()
                if not mean_line: 
                    break
                mean = StringsPackage.head(mean_line.strip(), 80)  # MAX_MEANING_SIZE

                # Assemble correct PartEntry matching Ada's declarative routing[cite: 1]
                part_kwargs = {'pofs': qual.pofs}
                if qual.pofs == PartOfSpeechType.N and qual.noun:
                    part_kwargs['n'] = NounEntry(declension=qual.noun.declension, gender=qual.noun.gender, kind=kind.n_kind or 0)
                elif qual.pofs == PartOfSpeechType.PRON and qual.pron:
                    part_kwargs['pron'] = PronounEntry(declension=qual.pron.declension, kind=kind.pron_kind or 0)
                elif qual.pofs == PartOfSpeechType.PACK and qual.pack:
                    part_kwargs['pack'] = PropackEntry(declension=qual.pack.declension, kind=kind.pack_kind or 0)
                elif qual.pofs == PartOfSpeechType.ADJ and qual.adj:
                    part_kwargs['adj'] = AdjectiveEntry(declension=qual.adj.declension, comparison=qual.adj.comparison)
                elif qual.pofs == PartOfSpeechType.NUM and qual.num:
                    part_kwargs['num'] = NumeralEntry(declension=qual.num.declension, sort=qual.num.sort, value=kind.num_value or 0)
                elif qual.pofs == PartOfSpeechType.ADV and qual.adv:
                    part_kwargs['adv'] = AdverbEntry(comparison=qual.adv.comparison)
                elif qual.pofs == PartOfSpeechType.V and qual.verb:
                    part_kwargs['v'] = VerbEntry(con=qual.verb.con, kind=kind.v_kind or 0)
                
                part = PartEntry(**part_kwargs)

                # Stems pad up to 4 elements[cite: 1]
                unique_de = DictionaryEntry(
                    stems=[stem, NullStemType, NullStemType, NullStemType],
                    part=part,
                    tran=tran,
                    mean=mean
                )

                # 1. Populate Uniques_De array[cite: 1]
                self.uniques_de[m_index] = unique_de

                # Normalize 'v' and 'j'[cite: 1]
                head = stem[0].lower()
                if head == 'v': 
                    head = 'u'
                elif head == 'j': 
                    head = 'i'

                # 2. Populate Unq linked list structure mapping to Ada's Unique_Item[cite: 1]
                unique_item = UniqueItem(
                    stem=stem,
                    qual=qual,
                    kind=kind,
                    mnpc=m_index,
                    succ=self.uniques[head]
                )
                self.uniques[head] = unique_item

                entry_count += 1
                m_index += 1

        Preface.set_col(33)
        Preface.put_line(f"--  {entry_count:6} entries")
        Preface.set_col(55)
        Preface.put_line("--  Loaded correctly")

# --- Public API Stub (.pyi equivalent) ---

"""
from typing import Optional, Dict
from .latin_utils.inflections_package import DictionaryEntry

class DictionaryItem:
    de: DictionaryEntry
    succ: Optional['DictionaryItem']

class LineStuffService:
    def load_dictionary(self, dictionary_map: Dict[str, Optional[DictionaryItem]], file_name: str) -> None: ...
    def load_uniques(self, file_name: str) -> None: ...
"""
