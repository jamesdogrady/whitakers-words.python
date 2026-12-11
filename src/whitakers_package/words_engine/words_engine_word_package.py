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
#  --
#  -- This file still needs a lot of work.
#  -- To do:
#  --
#  --  * analyse all the things which can be factored back together
#  --  * factor together the 9 instances of "Sxx (M) := "
#  --  * factor together the two branches of Apply_Suffix ()
#  --
from pydantic import annotated_handlers
from enum import Enum, auto
from typing import Final, List, Optional, Tuple, TYPE_CHECKING, TextIO, Any, Dict
from pydantic import BaseModel, Field, ConfigDict
from pathlib import Path
import traceback
import os
import struct
import sys
import logging 
logger = logging.getLogger(__name__)

# --- Dependencies (Simulated from Project Context) ---
if TYPE_CHECKING:
    from ..inflections_package import (
        StemType, EndingRecord, InflectionRecord, InflectionRecordIOService,
        LelType, UniqueList
    )
    from ..support_utils import PrefixItem, SuffixItem, Suffixes, Prefixes, Packons, Tickons
    from ..support_utils import UniquesPackage

from ..inflections_package import (
    PartOfSpeechType, NullStemType,ComparisonType,NumeralSortType,DecnRecord,
    MAX_STEM_SIZE, MAX_MEANING_SIZE, MAX_ENDING_SIZE, NullEndingRecord, InflectionRecord, StemTypeIOService, InflectionsPackage,QualityRecord
)
from ..inflections_package.latin_utils_inflections_package import WhitEnumIOService
from ..inflections_package import InflectionRecordIOService
from ..dictionary_package import NullParseRecord, DictionaryKind,PartEntry
from ..dictionary_package.latin_utils_dictionary_package_parse_record_io import  ParseRecordIOService
from ..latin_utils import StringsPackage
from ..latin_utils import MethodType
from ..latin_utils.latin_utils_all_config import word_params,dev_params,config
from ..latin_utils.support_utils_developer_parameters import MdevType
from ..support_utils import dictionary_form, UniquesPackage, AddonsPackage, LineStuffService,WordSupportPackage,DictionaryStemIOService
from ..support_utils.support_utils_addons_package import SuffixEntryIOService
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import ParseRecord, DictionaryEntryIOService, Null_MNPC, StemType

# --- Exceptions ---
class WordPackageError(Exception):
    pass

class StorageError(WordPackageError):
    pass

class DictRestriction(Enum):
    X = auto()
    REGULAR = auto()
    QU_PRON_ONLY = auto()
    PACK_ONLY = auto()

# --- Binary Serialization Protocol ---
class PrunedDictionaryItem(BaseModel):
    ds: Any = Field(alias="Ds")
    d_k: DictionaryKind = Field(default=DictionaryKind.General, alias="D_K")
    def __str__(self) :
        return PrunedDictionaryItemIOService.to_string(self)

class PrunedDictionaryItemIOService:
    @staticmethod
    def to_bytes(item: PrunedDictionaryItem) -> bytes:
        d_k_val = item.d_k.value
        # Pack enum first, followed by serialized  payload
        # Actual size depends on  mapping
        return struct.pack("i", d_k_val) # + IOService.to_bytes(item.ds)

    @staticmethod
    def from_bytes(data: bytes) -> PrunedDictionaryItem:
        d_k_val = struct.unpack("i", data[:4])[0]
        # ds_val = IOService.from_bytes(data[4:])
        return PrunedDictionaryItem(Ds=None, D_K=DictionaryKind(d_k_val))

    @staticmethod
    def to_string(item: PrunedDictionaryItem) -> str:
        ds_str = DictionaryStemIOService.to_string(item.ds)
        return f"D_K: {item.d_k.name}, DS: {ds_str}"

    @staticmethod
    def from_string(data: str) -> PrunedDictionaryItem:
        prefix = "D_K: "
        separator = ", DS: "
        
        # Ensure the string matches the expected format
        if not data.startswith(prefix) or separator not in data:
            raise ValueError(f"Invalid string format for PrunedDictionaryItem: {data}")
            
        # Split on the first occurrence of the separator
        # using maxsplit=1 in case the DS string representation also contains commas
        parts = data[len(prefix):].split(separator, 1)
        dk_name = parts[0]
        ds_str = parts[1]
        
        # 1. Reconstruct the DictionaryKind Enum
        try:
            d_k_enum = DictionaryKind[dk_name]
        except KeyError:
            raise ValueError(f"Unknown DictionaryKind enum member: {dk_name}")
            
        # 2. Reconstruct the  (ds)
        # Note: Because `item.ds` could be a complex object, `ds_str` is currently 
        # just its string representation. If you have a IOService, 
        # you should wrap ds_str in its respective from_string method here.
        # e.g., ds_val = IOService.from_string(ds_str)
        ds_val = ds_str 
        return PrunedDictionaryItem(Ds=ds_val, D_K=d_k_enum)



# --- Main Engine Service ---
class WordPackageService:
    DICT_RECORD_SIZE = 179
    STEM_RECORD_SIZE =  64

    def __init__(self, package_dictionary_path: str, user_dictionary_path: str):
        self.package_dictionary_path = Path(package_dictionary_path)
        self.user_dictionary_path = Path(user_dictionary_path)
        
        self.pdl: List[PrunedDictionaryItem] = []
        self.sa: List[str] = [""] * 100
        self.ssa: List[str] = []
        
        self.dict_files: Dict[DictionaryKind, Any] = {}
        self.stem_files: Dict[DictionaryKind, Any] = {}
        self.inflections_file: Optional[Any] = None
        self.ewds_file: Optional[Any] = None
        self.word_support = WordSupportPackage()
        self.dictionary_available: Dict[DictionaryKind, bool] = {
            DictionaryKind.General: False,
            DictionaryKind.Special: False,
            DictionaryKind.Local: False
        }
        self.english_dictionary_available: Dict[DictionaryKind, bool] = {
            DictionaryKind.General: False
        }
        
        self.uniques = LineStuffService()
        self.addons = AddonsPackage()
        self.inflections = InflectionsPackage()
        
        #self.words_mdev = {"Pause_In_Screen_Output": False, "Do_Fixes": True, "Write_Unknowns_To_File": False, "Use_Prefixes": True, "Do_Only_Fixes": False, "Do_Fixes_Anyway": False}
        #self.words_mode = {"Do_Fixes": True, "Write_Unknowns_To_File": False}
        self.language = "Latin_To_English"
        self.method = config.get_method_type()

    # ==========================================
    # 0. UI & I/O SUPPORT
    # ==========================================
    
    def pause(self, output: TextIO) -> None:
        if dev_params.get_mdev_flag(MdevType.Pause_In_Screen_Output):
            self.method = config.get_method_type()
            if self.method in (MethodType.Interactive, MethodType.Command_Line_Input):
                if output.name == sys.stdout.name:
                    print("                          MORE - hit RETURN/ENTER to continue")
                    sys.stdin.readline()

    def change_language(self, c: str) -> None:
        upper_c = c.upper()
        if upper_c == 'L':
            self.language = "Latin_To_English"
            print(f"Language changed to {self.language}")
        elif upper_c == 'E':
            if self.english_dictionary_available.get(DictionaryKind.General):
                self.language = "English_To_Latin"
                print(f"Language changed to {self.language}\nInput a single English word (+ part of speech - N, ADJ, V, PREP, ... )")
            else:
                print("No English dictionary available")
        else:
            print(f"Bad LANGUAGE Input - no change, remains {self.language}")


    # ==========================================
    # 1. FILE I/O AND DICTIONARY HANDLING
    # ==========================================

    def open_dictionary_file(self, d_k: DictionaryKind):
        base_path = self.user_dictionary_path if d_k == DictionaryKind.Local else self.package_dictionary_path
        file_path = base_path / f"DICTFILE.{d_k.name[:3].upper()}"
        if file_path.exists():
            self.dict_files[d_k] = open(file_path, "rb")

    def open_stem_file(self, d_k: DictionaryKind):
        base_path = self.user_dictionary_path if d_k == DictionaryKind.Local else self.package_dictionary_path
        file_path = base_path / f"STEMFILE.{d_k.name[:3].upper()}"
        if file_path.exists():
            self.stem_files[d_k] = open(file_path, "rb")


    def read_dictionary_entry(self, d_k: DictionaryKind, mnpc: int) -> Any:
        offset = (mnpc - 1) * self.DICT_RECORD_SIZE
        file_handle = self.dict_files.get(d_k)
        if not file_handle:
            raise FileNotFoundError(f"Dictionary file for {d_k} is not open.")
        try:
            file_handle.seek(offset)
            raw_bytes = file_handle.read(self.DICT_RECORD_SIZE)
            if len(raw_bytes) < self.DICT_RECORD_SIZE:
                raise EOFError
            e,c = DictionaryEntryIOService.from_bytes(raw_bytes)
            return e
        except Exception as e:
            raise StorageError(f"Error reading dictionary entry at MNPC {mnpc}: {e}")

    def read_dictionary_stem(self, d_k: DictionaryKind, index: int) -> DictionaryStem:
        # Assumes an implementation of IOService exists
        offset = (index - 1) * DictionaryStemIOService.DICT_STEM_BINARY_WIDTH
        file_handle = self.stem_files.get(d_k)
        if not file_handle: return None
        file_handle.seek(offset)
        raw_bytes = file_handle.read(DictionaryStemIOService.DICT_STEM_BINARY_WIDTH)
        stem, _ = DictionaryStemIOService.from_bytes(raw_bytes) # Placeholder for IOService.from_bytes(raw_bytes)
        return stem

    def establish_inflections(self) -> None:
        self.inflections.establish_inflections_section()
        inflects_path = self.package_dictionary_path / "INFLECTS.SEC"
        try:
            self.inflections_file = open(inflects_path, "rb")
        except FileNotFoundError:
            raise WordPackageError(f"Critical inflections file missing: {inflects_path}")

    def try_to_load_dictionary(self, d_k: DictionaryKind) -> None:
        try:
            self.open_stem_file(d_k) 
            self.open_dictionary_file(d_k) 
            self.word_support.load_indices_from_indx_file(d_k)
            self.dictionary_available[d_k] = True
        except Exception as e:
            print("Exception loading dictionary",d_k,e)
            traceback.print_exc()
            self.dictionary_available[d_k] = False


    def initialize_word_package(self) -> None:
#  --  Initializing WORD_PACKAGE
        self.establish_inflections()
        self.try_to_load_dictionary(DictionaryKind.General)
        self.try_to_load_dictionary(DictionaryKind.Special)

        if (self.user_dictionary_path / "DICTFILE.LOC").exists():
#  --  First check if there is a LOC dictionary
#  --  Failure to OPEN will raise an exception, to be handled below
#  --  If the above does not exception out, we can load LOC
#  --  Need to carry LOC through consistently on LOAD_D and LOAD_D_FILE
            self.try_to_load_dictionary(DictionaryKind.Local)

        self.uniques.load_uniques(self.package_dictionary_path / "UNIQUES.LAT")
        self.addons.load_addons(self.package_dictionary_path / "ADDONS.LAT")
        self.word_support.load_bdl_from_disk()

        try:
            self.ewds_file = open(self.package_dictionary_path / "EWDSFILE.GEN", "rb")
            self.english_dictionary_available[DictionaryKind.General] = True
        except Exception:
            self.english_dictionary_available[DictionaryKind.General] = False

        if not any(self.dictionary_available.values()):
            print("WARNING: There are no main dictionaries - program will not do much.")

    # ==========================================
    # 2. PHONETIC CHARACTER & STRING LOGIC
    # ==========================================

    @staticmethod
    def _ltu_char(c: str, d: str) -> bool:
        if d == 'v': return c < 'u'
        if d == 'j': return c < 'i'
        if d == 'V': return c < 'U'
        if d == 'J': return c < 'I'
        return c < d

    @staticmethod
    def _gtu_char(c: str, d: str) -> bool:
        if d == 'u': return c > 'v'
        if d == 'i': return c > 'j'
        if d == 'U': return c > 'V'
        if d == 'I': return c > 'J'
        return c > d

    @staticmethod
    def _equ_char(c: str, d: str) -> bool:
        if d in ('u', 'v'): return c in ('u', 'v')
        if d in ('i', 'j'): return c in ('i', 'j')
        if d in ('U', 'V'): return c in ('U', 'V')
        if d in ('I', 'J'): return c in ('I', 'J')
        return c == d

    def ltu_str(self, s: str, t: str) -> bool:
#  --  Not TRIMed, so same length
        s_padded = s.ljust(MAX_STEM_SIZE, ' ')
        t_padded = t.ljust(MAX_STEM_SIZE, ' ')
        for i in range(MAX_STEM_SIZE):
            if self._equ_char(s_padded[i], t_padded[i]): continue
            if self._gtu_char(s_padded[i], t_padded[i]): return False
            if self._ltu_char(s_padded[i], t_padded[i]): return True
        return False

    def gtu_str(self, s: str, t: str) -> bool:
#  --  Not TRIMed, so same length
        s_padded = s.ljust(MAX_STEM_SIZE, ' ')
        t_padded = t.ljust(MAX_STEM_SIZE, ' ')
        for i in range(MAX_STEM_SIZE):
            if self._equ_char(s_padded[i], t_padded[i]): continue
            if self._ltu_char(s_padded[i], t_padded[i]): return False
            if self._gtu_char(s_padded[i], t_padded[i]): return True
        return False

    def equ_str(self, s: str, t: str) -> bool:
        if len(s) != len(t): return False
        return all(self._equ_char(s[i], t[i]) for i in range(len(s)))

    # ==========================================
    # 3. SEARCH AND LOGIC
    # ==========================================
    def run_uniques(self, s: str, pa: List[ParseRecord], pa_last: int):
        sl = s.strip().lower()
        if not sl: 
            return
            
        st = sl

        # Translate 'v' -> 'u' and 'j' -> 'i' for the bucket lookup
#  --  Unique list for a letter
        first_char = sl[0]
        lookup_char = {'v': 'u', 'j': 'i'}.get(first_char, first_char)
        
        # Access the linked list of unique items for this character
        # (Assuming self.uniques is an instance of UniquesPackage)
        # the line below fails and is a side effect of the port and is not in the ADA
        current_item = getattr(self.uniques, 'get_unique_list', lambda c: None)(lookup_char)
        
        # Fallback if get_unique_list isn't directly exposed but internal dict is
        if current_item is None and hasattr(self.uniques, 'uniques'):
            current_item = self.uniques.uniques.get(lookup_char)

        while current_item is not None:
            unql = current_item
            
            # DictionaryEntry contains a list of stems; unique entries use the first one
            stem_val = unql.stem if unql.stem else ""
            
            stem_lower = stem_val.strip().lower()
            
#  --  If there is a match, add to PA
            if self.equ_str(st, stem_lower):
                # We must build an InflectionRecord, which requires a QualityRecord.
                # Since we have a DictionaryEntry, its POS data lives in unql.part.
                # We initialize a QualityRecord using the PartEntry's POFS.
                qual_record = unql.qual
                
                # Construct the InflectionRecord matching Ada: (Qual, 0, Null_Ending, X, X)
                ir = InflectionRecord(
                    qual=qual_record,
                    key=0
                )
                
                # Fetch MNPC safely (in case it was dynamically attached to the item or the entry)
                mnpc_val = getattr(current_item, 'mnpc', getattr(unql, 'mnpc', 0))
                
                pa.append(ParseRecord(
                    stem=stem_val,
                    ir=ir, 
                    d_k=DictionaryKind.Unique, 
                    mnpc=mnpc_val
                ))
                logger.parse("run_uniques:  added item [%s]",str(pa[-1]))
                
            current_item = current_item.succ

    def dictionary_search(self, ssa: List[str], d_k: DictionaryKind, restriction: DictRestriction = DictRestriction.REGULAR):
#  --  Prepares a PDL list of possible dictionary hits
#  --  Search a dictionary (D_K) looking for all stems that match
#  --  any of the stems that are physically possible with Latin inflections
        if not ssa: 
            return

        def first_two(w: str) -> str:
            #  'v' could be represented by 'u', like the
            #  new Oxford Latin Dictionary
#  --  Fixes the first two letters of a word/stem which can be done right
            w_low = w.lower()
            def ui(c: str) -> str:
                if c in ('v', 'V'): return 'u'
                if c in ('j', 'J'): return 'i'
                return c

            if len(w_low) == 0:
                return ""
            elif len(w_low) == 1:
                return ui(w_low[0])
            else:
                return ui(w_low[0]) + ui(w_low[1]) + w_low[2:]

        def load_pdl(ds: Any):
            if not isinstance(ds.part, PartEntry):
                return
            pofs = ds.part.pofs
            
            # Safe evaluation utilizing short-circuit logic
            decl_which = ds.part.pron.declension.which if pofs == PartOfSpeechType.PRON else 0
            
            logger.parse("load_pdl:  Append entry %s %d ", str(ds),len(self.pdl))
            if restriction == DictRestriction.REGULAR:
                if not (pofs == PartOfSpeechType.PACK or (pofs == PartOfSpeechType.PRON and decl_which == 1)):
                    self.pdl.append(PrunedDictionaryItem(Ds=ds, D_K=d_k))
            elif restriction == DictRestriction.PACK_ONLY:
                if pofs == PartOfSpeechType.PACK:
                    logger.parse("load_pdl:  Append entry %s %d %s %s", str(ds),len(self.pdl),type(self),type(self.pdl))
                    self.pdl.append(PrunedDictionaryItem(Ds=ds, D_K=d_k))
            elif restriction == DictRestriction.QU_PRON_ONLY:
                if pofs == PartOfSpeechType.PRON and decl_which == 1:
                    self.pdl.append(PrunedDictionaryItem(Ds=ds, D_K=d_k))
            else:
                logger.parse("load_pdl:  Append entry %s %d %s %s", str(ds),len(self.pdl),type(self),type(self.pdl))
                self.pdl.append(PrunedDictionaryItem(Ds=ds, D_K=d_k))

        index_on = ssa[-1]
        processed_index = first_two(index_on)

#  --  Now go through the dictionary list DL for the first letters
#  --  and make a reduced dictionary list PDL
        if d_k == DictionaryKind.Local:
            #  Special processing for unordered DICT.LOC
            search_prefix = processed_index[0] + 'a' if processed_index else "a"
            index_first = self.word_support.first_index(search_prefix, d_k)
            index_last = self.word_support.last_index(search_prefix, d_k)
        else:
            index_first = self.word_support.first_index(processed_index, d_k)
            index_last = self.word_support.last_index(processed_index, d_k)

        if index_first > 0 and index_first <= index_last:
            j1 = index_first
            j2 = index_last
            jj = 0

            for k in range(len(ssa)):
                stem_req = ssa[k].strip()
                
                # 3. Centralized padding ensuring strict equ_str comparisons don't fail length checks
                padded_stem_req = stem_req.ljust(MAX_STEM_SIZE, ' ')
                
#  --  On LENGTH > 1
                if len(stem_req) > 1:
#  --  On LOCAL check
                    if d_k == DictionaryKind.Local:
                        #  Special processing for unordered DICT.LOC
#  --  Sweep exaustively through the scope
                        for j in range(j1, j2 + 1):
                            #  Sweep exaustively through the scope
                            ds = self.read_dictionary_stem(d_k, j)
                            # Comparison utilizing padded requirements
                            if ds and self.equ_str(getattr(ds, 'stem', '').lower(), padded_stem_req):
                                load_pdl(ds)
                                
                    else:
#  --  Regular dictionaries
                        first_try = True
                        second_try = True
                        while True:
                            if j1 == j2 - 1 or j1 == j2:
                                if first_try:
                                    j = j1
                                    first_try = False
                                elif second_try:
                                    j = j2
                                    second_try = False
                                else:
                                    jj = j
                                    break
                            else:
                                j = (j1 + j2) // 2

                            ds = self.read_dictionary_stem(d_k, j)
                            if not ds: break
                            
                            ds_stem = getattr(ds, 'stem', '').lower()

                            if self.ltu_str(ds_stem, stem_req):
                                j1 = j
                            elif self.gtu_str(ds_stem, stem_req):
                                j2 = j
                            else:
                                for i in range(j, j1 - 1, -1):
                                    ds_scan = self.read_dictionary_stem(d_k, i)
                                    if ds_scan and self.equ_str(getattr(ds_scan, 'stem', '').lower(), padded_stem_req):
                                        jj = i
                                        load_pdl(ds_scan)
                                    else:
                                        break
                                
                                for i in range(j + 1, j2 + 1):
                                    ds_scan = self.read_dictionary_stem(d_k, i)
                                    if ds_scan and self.equ_str(getattr(ds_scan, 'stem', '').lower(), padded_stem_req):
                                        jj = i
                                        load_pdl(ds_scan)
                                    else:
                                        break
                                break 
                        
                        j1 = jj
                        j2 = index_last

    # Tries all possible inflections against the Input word in S
    # and constructs a STEM_LIST of those that survive SL
    def run_inflections(self, s: str, sl: List[ParseRecord], restriction: DictRestriction = DictRestriction.REGULAR):
#  --  Tries all possible inflections against the Input word in S
#  --  and constructs a STEM_LIST of those that survive SL
        word = s.strip().lower()
        logger.debug("Run_inflections:  word %s", word)
        if not word: return

        length_of_word = len(word)

        self.sa = [None] * (max(20, length_of_word + 2))

#  --  Add all of these to list of possible ending records
#  --  since the blank ending agrees with everything
#  --  PACK/PRON have no blank endings
        if restriction not in (DictRestriction.PACK_ONLY, DictRestriction.QU_PRON_ONLY) and length_of_word <= 18:
            #  Add all of these to list of possible ending records
            #  since the blank ending agrees with everything
            #  PACK/PRON have no blank endings
            for ir in self.inflections.bel:
                if ( ir != None ) :
                    pr = ParseRecord(stem=StemTypeIOService.get_from_string(word)[0], d_k=DictionaryKind.General,ir=ir)
                    logger.debug("Run_inflections:  adding blank stem %s",InflectionRecordIOService.put_to_string(ir))
                    sl.append(pr)
#  --  Is always a possibility (null ending)
                    self.sa[length_of_word] = word

#  --  Here we read in the INFLECTIONS_SECTION that is applicable
        last_char = word[-1] if word else ''
        section = 0
        if restriction == DictRestriction.REGULAR:
            if last_char in ('a', 'c', 'd', 'e', 'i'): section = 1
            elif last_char in ('m', 'n', 'o', 'r'): section = 2
            elif last_char == 's': section = 3
            elif last_char in ('t', 'u'): section = 4
        elif restriction in (DictRestriction.PACK_ONLY, DictRestriction.QU_PRON_ONLY):
            section = 4
        if section == 0: return

        if self.inflections_file:
            self.inflections._read_binary_section(self.inflections_file, section, self.inflections.lel)

#  --  Now do the non-blank endings      --  Only go to LENGTH_OF_WORD
        max_ending_size = min(9, length_of_word) 

#  --  Check if Z agrees with a PDL SIZE  !!!!!!!!!!!!!!!!!!!!!!!!!!!!
#  --  Maybe make PDL on size, if it has to be a list,
#  --  or order by size if array
        for z in range(max_ending_size, 0, -1):
#  --  Any likely inflections at all
            for item in self.inflections.lel:
                if ( item == None ) :
                    continue;
                suf = getattr(getattr(item, 'ending', None), 'suf', '')
                suf = suf.strip()

                if len(suf) == z and suf[-1:] == word[-1:]:
                    if self.equ_str(suf[:z].lower(), word[-z:].lower()):
#  --  Add to list of possible ending records
                        stem_length = length_of_word - z
#  --  Reject too long words
#  --  Check if LEL IR agrees with PDL IR  !!!!!!!!
                        if stem_length <= 18:
                            pr = ParseRecord(
                                stem=StemType(word[:stem_length]),
                                ir=item,
                                d_k=DictionaryKind.General
                            )
                            sl.append(pr)
                            logger.debug("run_inflections: match to [%s.%s] len %d ir [%s]",word[:stem_length],word[-z:],stem_length,str(item))
#  --  Gets set dozens of times
#  --  Could order the endings by length (suffix sort)
#  --  so length changes slowly
                            self.sa[stem_length] = pr.stem

    def search_dictionaries(self, ssa: List[str], restriction: DictRestriction = DictRestriction.REGULAR):
#  --  BDL is always used, so it is loaded initially and not called from disk
#  --  Check all stems of the dictionary entry against the reduced stems
        self.pdl = [] 
        if not ssa: return

        for i in ssa :
            logger.debug("search_dictionaries ssa %s",str(i))
        # 1. Pure blank stem check (Restored from Ada)
        #  Determine if there is a pure blank "  " stem
#  --  Determine if there is a pure blank "  " stem
        if len(ssa[0].strip()) == 0:
            # Assuming BDL index 1 is the blank stem entry as it is in Ada
#  --  a size would help?
            if len(self.word_support.bdl) > 1 and self.word_support.bdl[1]:
                logger.parse("search_dictionaries load blank stem pdl %s",str(self.word_support.bdl[1]) )
                self.pdl.append(PrunedDictionaryItem(Ds=self.word_support.bdl[1], D_K=DictionaryKind.General))

#  --  Now there is only one blank stem (2 of to_be),
#  --  but need not always be so
        fc = ' '
        #  Determine if there is a blank stem  (SC = ' ')
        #  Prepare for the possibility that one stem is short but there
        #  are others
        #  ssa[0] can be ""  but we still need to chedk ssa[1] for fc
        # we are looking for a single char stem in the first two ssa entries.
#  --  Determine if there is a blank stem  (SC = ' ')
#  --  Prepare for the possibility that one stem is short but there
#  --  are others
        l = len(ssa)
        l2 = len(ssa[0])
        l3 = 0;
        if l > 1 :
            l3 = len(ssa[1])
        # checks for ssa[0]
        # "", "b ", "b" 
        if l2 > 0 :
            if ssa[0][0] != ' ':
                if l2 > 1 :
                    if ssa[0][1] == ' ':
                        fc=ssa[0][0]
                else:
                        fc=ssa[0][0]
        if fc == ' ' and l> 1 and l3 > 0:    
            if ssa[1][0] != ' ' :
                if l3 > 1  :
                    if ssa[1][1] == ' ':
                        fc= ssa[1][0]
                else :
                        fc= ssa[1][0]

        if ( len(ssa) > 1 ) :
            ssa_one_str = str(ssa[1])
        else :
            ssa_one_str = "none"

#  --  If there is a single letter stem  (FC /= ' ') then
        if fc != ' ':

#  --  Check all stems of the dictionary entry against the
#  --  reduced stems
            for bdl_item in self.word_support.bdl:
                if bdl_item and len(bdl_item.stem) > 0 and self.equ_str(bdl_item.stem[0].lower(), fc):
                    self.pdl.append(PrunedDictionaryItem(Ds=bdl_item, D_K=DictionaryKind.General))
                    logger.parse("search_dictionaryies: bdl %s" ,(str(self.pdl[-1])))

        # 2. Strict enforcement of dictionary availability
        for d_k, is_avail in self.dictionary_available.items():
            if is_avail:
                self.dictionary_search(ssa, d_k, restriction)

    def reduce_stem_list(self, sx: List[ParseRecord], sxx: List[ParseRecord], prefix: Any = None, suffix: Any = None):
        import copy

        # --- Helper Comparison Functions (Replicating Ada's Overloaded <= Operators) ---
        # also eff_pos is implemented here
        def compare_pofs(left_pofs: Any, right_pofs: Any) -> bool:
            """Evaluates Part of Speech equivalence with wildcards."""
            left_str = getattr(left_pofs, 'name', str(left_pofs))
            right_str = getattr(right_pofs, 'name', str(right_pofs))
            if right_str == left_str: return True
            if left_str == 'PACK' and right_str == 'PRON': return True
            if right_str == 'X': return True
            return False

        def compare_gender(left_gen: Any, right_gen: Any) -> bool:
            """Evaluates Gender equivalence with wildcards (e.g., Common matches non-Neuter)."""
            left_str = getattr(left_gen, 'name', str(left_gen))
            right_str = getattr(right_gen, 'name', str(right_gen))
            if right_str == left_str: return True
            if right_str == 'C' and left_str != 'N': return True
            if right_str == 'X': return True
            return False

        def compare_keys(left_key: int, right_key: int) -> bool:
            """Evaluates Stem Key equivalence."""
            return right_key == left_key or right_key == 0
            
        # --- Main Reduction Logic ---
#  --  Essentially initializing
#  --  For the reduced dictionary list PDL
        sxx.clear()
        for pdl_item in self.pdl:
            pdl_part = copy.deepcopy(getattr(pdl_item.ds, 'part', None))
            pdl_key = getattr(pdl_item.ds, 'key', 0)
            mnpc_part = getattr(pdl_item.ds, 'mnpc', 0)
#  --  Is there any point in going through the process for this PDL
            pdl_p  = getattr(pdl_part, 'pofs', None)
            pdl_ps = WhitEnumIOService.to_string(PartOfSpeechType,pdl_p)
            logger.parse("reduce_stem_list Outer Loop on PDL %s %s",PrunedDictionaryItemIOService.to_string(pdl_item),pdl_ps)

            # 1. Check Suffix Constraints
#  --  If there is no SUFFIX then carry on
            if suffix:
#  --  No suffix for abbreviations
                is_noun_abbr = (pdl_ps == 'N' and getattr(pdl_part.n,  'declension', None) == DecnRecord(which=9, var=8))
                is_adj_abbr = (pdl_ps == 'ADJ' and getattr(pdl_part.adj, 'declension', None) == DecnRecord(which=9, var=8))
                if is_noun_abbr or is_adj_abbr:
#  --   Can be no suffix on abbreviation");
                    continue
                
#  --  There is SUFFIX, see if it agrees with PDL
#  --  Does SUFFIX agree in ROOT
                suffix_root = getattr(suffix.entr, 'root', None)
                suffix_root_key = getattr(suffix.entr, 'root_key', 0)
                
                if compare_pofs(pdl_p, suffix_root) and (
                    compare_keys(pdl_key, suffix_root_key) or 
                    (pdl_key == 0 and pdl_ps in ('N', 'ADJ', 'V') and suffix_root_key in (1, 2))
                ):
                    # Transform PDL_PART to TARGET
#  --  Transform PDL_PART to TARGET
                    target_pofs = getattr(suffix.entr.target, 'pofs', None)
                    target_pofss = WhitEnumIOService.to_string(PartOfSpeechType,target_pofs)
                    pdl_part_update = {'pofs': target_pofs}
                    if target_pofs == PartOfSpeechType.N: pdl_part_update['n'] = suffix.entr.target.n
                    elif target_pofs == PartOfSpeechType.PRON: pdl_part_update['pron'] = suffix.entr.target.pron
                    elif target_pofs == PartOfSpeechType.ADJ: pdl_part_update['adj'] = suffix.entr.target.adj
                    elif target_pofs == PartOfSpeechType.NUM: pdl_part_update['num'] = suffix.entr.target.num
                    elif target_pofs == PartOfSpeechType.ADV: pdl_part_update['adv'] = suffix.entr.target.adv
                    elif target_pofs == PartOfSpeechType.V: pdl_part_update['v'] = suffix.entr.target.v
#  --  No others so far, except X = all
                    
                    pdl_part = pdl_part.model_copy(update=pdl_part_update)
                    
                    pdl_key = getattr(suffix.entr, 'target_key', 0)
                    pdl_p = target_pofs
                    pdl_ps = target_pofss
                else:
                    continue

            # 2. Check Prefix Constraints
#  --  No PREFIX, drop through
            if prefix:
#  --  No prefix for abbreviations
                is_noun_abbr = (pdl_ps == 'N' and getattr(pdl_part.n, 'declension', None) == DecnRecord(which=9, var=8))
                is_adj_abbr = (pdl_ps == 'ADJ' and getattr(pdl_part.adj, 'declension', None) == DecnRecord(which=9, var=8))
#  --  or INTERJ or CONJ
                if is_noun_abbr or is_adj_abbr or pdl_ps in ('INTERJ', 'CONJ'):
                    continue
                    
#  --  = ROOT
#  --  or part mod by suf
                prefix_root = getattr(prefix.entr, 'root', None)
                if pdl_p != prefix_root and getattr(pdl_part, 'pofs', None) != prefix_root and prefix_root != PartOfSpeechType.X:
#  --   or ROOT = X
                    continue

            # 3. Compare Against Parsed STEM List and Transform
#  --  SUFFIX and PREFIX either agree or don't exist
#  --  (agrees with everything)
            for sl in sx:
                # In Python, we calculate the length of the string without the prefix to simulate Ada's Subtract_Prefix logic
                prefix_len = len(prefix.fix.strip()) if prefix else 0
                suffix_len = len(suffix.fix.strip()) if suffix else 0
                expected_len = len(getattr(pdl_item.ds, 'stem', '').strip())

#  --  Scan through the whole unreduced stem list
#  --  Single out those stems that match (pruned) dictionary
#  --   entries
#  --^^^^^should be able to do this better with new arrangement
                if expected_len == (len(sl.stem) - prefix_len - suffix_len):
                    sl_key = getattr(sl.ir, 'key', 0)
                    sl_pos = getattr(sl.ir.qual, 'pofs', None)
                    eff_poss = WhitEnumIOService.to_string(PartOfSpeechType,self.word_support.eff_part(sl_pos))
                    sl_pofs = WhitEnumIOService.to_string(PartOfSpeechType,sl_pos)
                    
                    # Ensure effective POFS matches
#  --  and KEY
                    if (compare_keys(pdl_key, sl_key) or 
                        (pdl_key == 0 and pdl_ps in ('N', 'ADJ', 'V') and sl_key in (1, 2))
                    ) and compare_pofs(getattr(pdl_part, 'pofs', None), eff_poss):
                        logger.parse("reduce_stem_list:  inner loop matched Stem is %s",ParseRecordIOService.put_to_string(sl))
                        
                        stem_val = self.addons.subtract_prefix(sl.stem, prefix) if prefix else sl.stem
                        
                        # --- IR Reconstruction Block ---
                        new_ir = None

                        if pdl_ps == 'N':
                            pdl_decl = getattr(pdl_part.n, 'declension', 0)
                            sl_decl = getattr(sl.ir.qual.noun, 'declension', 0)
                            pdl_gender = getattr(pdl_part.n, 'gender', None)
                            
#  --  Need to transfer the gender of the noun
#  --  dictionary item
                            if pdl_decl <= sl_decl and compare_gender(pdl_gender,getattr(sl.ir.qual.noun, 'gender', None)):
                                new_noun = sl.ir.qual.noun.model_copy(update={'declension': pdl_decl, 'gender': pdl_gender})
                                new_qual = sl.ir.qual.model_copy(update={'pofs': PartOfSpeechType.N, 'noun': new_noun})
                                new_ir = sl.ir.model_copy(update={'qual': new_qual})
                                
                        elif pdl_ps == 'PRON':
                            pdl_decl = getattr(pdl_part.pron, 'declension', 0)

#  --  Need to transfer the kind of the pronoun
#  --  dictionary item
                            if pdl_decl  <= getattr(sl.ir.qual.pron, 'declension', 0):
                                new_pron = sl.ir.qual.pron.model_copy(update={'declension': pdl_decl})
                                new_qual = sl.ir.qual.model_copy(update={'pofs': PartOfSpeechType.PRON, 'pron': new_pron})
                                new_ir = sl.ir.model_copy(update={'qual': new_qual})
                                
                        elif pdl_ps == 'ADJ':
                            pdl_decl = getattr(pdl_part.adj, 'declension', 0)
                            sl_decl = getattr(sl.ir.qual.adj, 'declension', 0)
                            pdl_co = getattr(pdl_part.adj, 'comparison', ComparisonType.X)
                            sl_co = getattr(sl.ir.qual.adj, 'comparison', ComparisonType.X )
                            
#  --  Note the reversal on comparisom
#  --  Need to transfer the gender of the dictionary item
#  --  Need to transfer the CO of the ADJ dictionary item
                            if pdl_decl <= getattr(sl.ir.qual.adj, 'declension', 0) and (sl_co <= pdl_co or sl_co == ComparisonType.X or pdl_co == ComparisonType.X):
#  --  If the dictionary entry has a unique CO, use it
#  --  Otherwise, the entry is X, generate a CO from KEY
                                final_co = pdl_co if pdl_co != ComparisonType.X else self.word_support.adj_comp_from_key(pdl_key)
                                new_adj = sl.ir.qual.adj.model_copy(update={'declension': pdl_decl, 'comparison': final_co})
                                new_qual = sl.ir.qual.model_copy(update={'pofs': PartOfSpeechType.ADJ, 'adj': new_adj})
                                new_ir = sl.ir.model_copy(update={'qual': new_qual})

                        elif pdl_ps == 'NUM':
                            if getattr(pdl_part.num, 'declension', 0) <= getattr(sl.ir.qual.num, 'declension', 0) and pdl_key == sl_key:
                                pdl_sort = getattr(pdl_part.num, 'sort', NumeralSortType.X)
#  --  If the entry is X, generate a CO from KEY
#  --  Otherwise, the dictionary entry has a
#  --  unique CO, use it
                                final_sort = pdl_sort if pdl_sort != NumeralSortType.X else self.word_support.num_sort_from_key(pdl_key)
                                new_num = sl.ir.qual.num.model_copy(update={'declension': getattr(pdl_part.num, 'declension', 0), 'sort': final_sort})
                                new_qual = sl.ir.qual.model_copy(update={'pofs': PartOfSpeechType.NUM, 'num': new_num})
                                new_ir = sl.ir.model_copy(update={'qual': new_qual})
                                
                        elif pdl_ps == 'ADV':
                            pdl_co = getattr(pdl_part.adv, 'comparison', ComparisonType.X)
                            sl_co = getattr(sl.ir.qual.adv, 'comparison', ComparisonType.X)
#  --  Need to transfer the CO of the ADV dictionary item
                            if pdl_co <= sl_co or sl_co == ComparisonType.X or pdl_co == ComparisonType.X:
#  --  If the dictionary entry has a unique CO, use it
#  --  The entry is X and we need to generate
#  --  a COMP from the KEY
                                final_co = pdl_co if pdl_co != ComparisonType.X else self.word_support.adv_comp_from_key(pdl_key)
                                new_adv = sl.ir.qual.adv.model_copy(update={'comparison': final_co})
                                new_qual = sl.ir.qual.model_copy(update={'pofs': PartOfSpeechType.ADV, 'adv': new_adv})
                                new_ir = sl.ir.model_copy(update={'qual': new_qual})
                        elif pdl_ps == 'V':
                            pdl_con = getattr(pdl_part.v, 'con', 0)
                            
                            if sl_pofs == 'V' and pdl_con <= getattr(sl.ir.qual.verb, 'con', 0):
                                new_verb = sl.ir.qual.verb.model_copy(update={'con': pdl_con})
                                new_qual = sl.ir.qual.model_copy(update={'pofs': PartOfSpeechType.V, 'verb': new_verb})
                                new_ir = sl.ir.model_copy(update={'qual': new_qual})
                                
                            elif sl_pofs == 'VPAR' and pdl_con <= getattr(sl.ir.qual.vpar, 'con', 0):
                                new_vpar = sl.ir.qual.vpar.model_copy(update={'con': pdl_con})
                                new_qual = sl.ir.qual.model_copy(update={'pofs': PartOfSpeechType.VPAR, 'vpar': new_vpar})
                                new_ir = sl.ir.model_copy(update={'qual': new_qual})
                                
                            elif sl_pofs == 'SUPINE' and pdl_con <= getattr(sl.ir.qual.supine, 'con', 0):
                                new_supine = sl.ir.qual.supine.model_copy(update={'con': pdl_con})
                                new_qual = sl.ir.qual.model_copy(update={'pofs': PartOfSpeechType.SUPINE, 'supine': new_supine})
                                new_ir = sl.ir.model_copy(update={'qual': new_qual})
                                
                        elif pdl_ps == 'PREP':
                            if getattr(pdl_part.prep, 'obj', None) == getattr(sl.ir.qual.prep, 'of_case', None):
                                new_ir = sl.ir # Unchanged, so we can just link the existing frozen reference
                                
                        elif pdl_ps in ('CONJ', 'INTERJ'):
                            new_ir = sl.ir # Unchanged
                            
                        # Final constructor call for ParseRecord
                        if new_ir is not None:
                            sxx.append(ParseRecord(
                                stem=stem_val, 
                                ir=new_ir, 
                                d_k=pdl_item.d_k, 
                                mnpc=mnpc_part
                            ))
                            logger.parse("reduce Stem list match added to sxx  %s ",str(sxx[-1]))
                                

    def apply_prefix(self, sa: List[str], suffix: Any, sx: List[ParseRecord], sxx: List[ParseRecord], pa: List[ParseRecord]):
#  --  Worry about the stem changing re-cipio from capio
#  --  Correspondence of parts, need EFF for VPAR
#  --  The prefixes should be ordered with the longest/most likely first
        sxx.clear()
        logger.parse("Call to apply_prefix")
        
        prefixes = getattr(self.addons, 'prefixes', [])
        l_counter = 0
        #  Worry about the stem changing re-cipio from capio
        #  Correspondence of parts, need EFF for VPAR
        #  The prefixes should be ordered with the longest/most likely first
#  --  Loop through PREFIXES
        for pref in prefixes:
            ssa_new = []
#  --  Loop through stem array
            for stem in sa:
                if stem.startswith(pref.fix.strip()):
                    #  Cuts down a little -- do better
#  --  Cuts down a little -- do better
                    subtracted = self.addons.subtract_prefix(stem, pref)
                    #  We have a hit, make new stem array item
                    #  And that has prefix subtracted to match dict
                    #  with prefix subtracted stems
#  --  We have a hit, make new stem array item
#  --  And that has prefix subtracted to match dict
#  --  with prefix subtracted stems
                    if subtracted.strip() != stem.strip():
                        ssa_new.append(subtracted.strip())
                        logger.parse("apply_prefix match %s %s [%s]",stem,pref.fix,ssa_new[-1])
                        l_counter += 1
            
            if l_counter > 0 and ssa_new:
#  --  There has been a prefix hit
#  --  So run new dictionary search
                self.search_dictionaries(ssa_new)
                if self.pdl:
#  --  Dict search was successful
                    self.reduce_stem_list(sx, sxx, pref, suffix)
                    if sxx:
#  --  There is reduced stem result
#  --  So add prefix line to parse array
                        qr=QualityRecord(Pofs=PartOfSpeechType.PREFIX)
                        ir=InflectionRecord(qual=qr)
                        pa.append(ParseRecord(stem=pref.fix, d_k=DictionaryKind.Addons, mnpc=pref.mnpc,ir=ir))
                        logger.parse("Adding prefix record %s",InflectionRecordIOService.put_to_string(ir))
#  --  Because we accept only one prefix
                        break
                    else :
                        logger.debug("apply_prefix:  no match found for prefix")
#  --  Loop on I for PREFIXES
#  --  On USE_PREFIXES
        logger.parse("apply prefix len of sxx is %d",len(sxx))

    def apply_suffix(self, sa: List[str], sx: List[ParseRecord], sxx: List[ParseRecord], pa: List[ParseRecord]):
        logger.parse("Call to apply_suffix")
        suffixes = getattr(self.addons, 'suffixes', [])

#  --  Loop through SUFFIXES
#  --  Take as many as fit
        for suff in suffixes:
            s_f = suff.fix.strip()
            l_counter = 0
            ssa_new = []
#  --  Loop through stem array
            for stem in sa:
                if stem.endswith(s_f):
#  --  We have a hit, make new stem array item
#  --  And that has prefix subtracted to match dict
                    ssa_new.append(stem[:-len(s_f)][:18])
                    l_counter += 1
            
#  --  Loop on J through SA
            if l_counter > 0 and ssa_new:
#  --  There has been a suffix hit
#  --  So run new dictionary search
#  --  For suffixes we allow as many as match
                self.search_dictionaries(ssa_new)
                if self.pdl:
#  --  Dict search was successful
                    self.reduce_stem_list(sx, sxx, None, suff)
                    if sxx:
#  --  There is reduced stem result
#  --  So add suffix line to parse array
                        # dummy records.
                        qr=QualityRecord(Pofs=PartOfSpeechType.SUFFIX)
                        ir=InflectionRecord(qual=qr)
                        logger.parse("Adding suffix record %s",InflectionRecordIOService.put_to_string(ir))
                        pa.append(ParseRecord(stem=suff.fix, d_k=DictionaryKind.Addons, mnpc=suff.mnpc,ir=ir))
#  --  Maybe it would better if suffix.fix was of stem size
                        pa.extend(sxx)
                        logger.parse("Added sxx matches to pa %d %d",len(pa),len(sxx))
                    else :
                        logger.debug("apply_suffix:  no match found for suffix")
                else:
#  --  there is suffix (L /= 0) but no dictionary hit
                    self.apply_prefix(ssa_new, suff, sx, sxx, pa)
                    if sxx:
#  --  There is reduced stem result
#  --  So add suffix line to parse array
                        qr=QualityRecord(Pofs=PartOfSpeechType.SUFFIX)
                        ir=InflectionRecord(qual=qr)
                        pa.append(ParseRecord(stem=suff.fix, d_k=DictionaryKind.Addons, mnpc=suff.mnpc,ir=ir))
                        logger.parse("Adding suffix record %s",str(pa[-1]))
#  --  Set this set of results
                        pa.extend(sxx)
#  --  with suffix subtracted stems
                logger.parse("apply_suffix final count pa  %d sxx %d",len(pa),len(sxx))
#  --  Loop on I for SUFFIXES

    def prune_stems(self, input_word: str, sx: List[ParseRecord], sxx: List[ParseRecord], pa: List[ParseRecord]):
        if not sx: return

        self.ssa = []
        for z in range(min(18, len(input_word)) + 1):
            if z < len(self.sa) and self.sa[z] is not None:
                self.ssa.append(self.sa[z])

        logger.parse("prune_stems call to search_ditionaries %s",dev_params.get_mdev_flag(MdevType.Do_Only_Fixes))
        if not dev_params.get_mdev_flag(MdevType.Do_Only_Fixes):
#  --  Just bypass main dictionary search
            logger.parse("prune_stems call to search_ditionaries %d",len(self.ssa))
            self.search_dictionaries(self.ssa)

        pa_last = len(pa)
        pdl_index = len(self.pdl)

#  --  No Uniques or Syncope
#  --  No dictionary match
        if ((pa_last == 0 and pdl_index == 0) or dev_params.get_mdev_flag(MdevType.Do_Fixes_Anyway)) and word_params.get_flag("Do_Fixes"):
#  --  So try prefixes and suffixes,
#  -- Generate a new SAA array, search again
            logger.debug("prune_stems applying fixes")
            if not sxx:
#  --  We could not find a match with suffix
                logger.debug("prune_stems call to apply_prefix")
                self.apply_prefix(self.ssa, None, sx, sxx, pa)
            if not sxx:
#  --  We could not find a match with suffix
                logger.debug("prune_stems call to apply_suffix")
                self.apply_suffix(self.ssa, sx, sxx, pa)
                if not sxx:
#  --  We could not find a match with suffix
#  --  So try prefixes, Generate a new SAA array, search again
#  --  Need to use the new SSA, modified to include suffixes
                    logger.debug("prune_stems call to apply_prefix after apply_suffix")
                    self.apply_prefix(self.ssa, None, sx, sxx, pa)
#  --  Suffix failed
#  --  Suffix failed
        else:
            self.reduce_stem_list(sx, sxx, None, None)
            if pa_last == 0 and not sxx:
                if word_params.get_flag("Do_Fixes") :
                    self.apply_suffix(self.ssa, sx, sxx, pa)
                    if not sxx:
#  --  We could not find a match with suffix
#  --  So try prefixes, Generate a new SAA array, search again
#  --  Need to use the new SSA, modified to include suffixes
                        logger.parse("prune_stems:  sxx is empty call apply_prefix")
                        self.apply_prefix(self.ssa, None, sx, sxx, pa)
#  --  Suffix failed
#  --  If DO_FIXES then do
#  --  First search passed but SXX null
#  --  First search failed

    def process_packons(self, input_word: str, pa: List[ParseRecord]):
        logger.debug("processing packons")
        packons = getattr(self.addons, 'packons', [])
        
#  -- Do whole set, more than one may apply
#  --  PACKON if the TACKON ENTRY is PRON
        for packon in packons:
            tack = getattr(packon, 'tack', "").strip()
            
            # Using endswith for precise suffix targeting instead of global replace
            if not input_word.endswith(tack):
                continue
                
#  --  Initialize SL to nulls
            word = input_word[:-len(tack)] 
            packon_length = len(tack)
            len_word = len(word)
            
            if word != input_word:
                packon_first_hit = True
                
                # Replicating Ada dam -> m/n kludge
                # Takes care of the m - > n shift with dam
#  --  Takes care of the m - > n shift with dam
                if tack[:3] == "dam" and word.endswith('n'):
                    word = word[:-1] + 'm'
                    
                sl: List[ParseRecord] = []
                ssa_single: List[str] = []
                
                # No blank endings in these pronouns
#  --  No blank endings in these pronouns
                if self.inflections_file:
                    self.inflections._read_binary_section(self.inflections_file, 4, self.inflections.lel)
                
                # ADA loop size is 6, optimized for packons
#  --  optimum for qu-pronouns
                max_z = min(6, len_word)
                
                for z in range(max_z, 0, -1):
#  --  Any possible inflections at all
                    for item in self.inflections.lel:
                        if item is None:
                            continue
                            
                        suf = getattr(getattr(item, 'ending', None), 'suf', '').strip()
                        
                        if len(suf) == z and suf[-1:] == word[-1:]:
                            if self.equ_str(suf[:z].lower(), word[-z:].lower()):
                                
                                # Crucial ADA logic: Inflect agrees with PACKON.BASE
#  --  Have found an ending that is a possible match
#  --  And INFLECT agrees with PACKON.BASE
#  --  Add to list of possible ending records
                                item_decl = getattr(item.qual.pron, 'declension', 0)
                                pack_base_decl = getattr(packon.entr.base.pack, 'declension', 0)
                                
                                if item_decl <= pack_base_decl:
                                    stem_length = len_word - z
                                    
                                    if stem_length <= 18:
                                        stem_val = word[:stem_length]
                                        sl.append(ParseRecord(
                                            stem=StemType(stem_val),
                                            ir=item,
                                            d_k=DictionaryKind.General
                                        ))
                                        logger.parse("process_packons, append to sl %s",str(sl[-1]))
                                        # Accurately isolate the stripped stem for dictionary search
#  --  may Get set several times
                                        ssa_single = [stem_val]

                # Only search dictionaries if we found a valid stem
#  --  Only one stem will emerge
                if not ssa_single:
                    continue
                    
                self.search_dictionaries(ssa_single, restriction=DictRestriction.PACK_ONLY)
                
                # Scan PDL for agreement
#  --  Now have a PDL, scan for agreement
                for pdl_item in self.pdl:
#  --  Go through all dictionary hits to see
#  --  M used here where I is used in REDUCE,
#  --  maybe make consistent
                    for stem_rec in sl:
#  --  Over all inflection hits
#  --  if this stem is possible
#  --  call up the meaning to check for "(w/-"
                        de = self.read_dictionary_entry(pdl_item.d_k, getattr(pdl_item.ds, 'mnpc', 0))
                        mean_str = getattr(de, 'mean', "").strip()
                        
                        # Does attached PACKON agree with dictionary meaning rules?
#  -- there is no way this condition can be True;
#  -- packon_length - 1 /= packon_length
#  --  Does attached PACKON agree
                        if mean_str[:4] == "(w/-" and mean_str[4:4+packon_length] == tack:
                            
                            pdl_decl = getattr(pdl_item.ds.part.pack, 'declension', 0)
                            sl_decl = getattr(stem_rec.ir.qual.pron, 'declension', 0)
                            
                            if pdl_decl == sl_decl:
                                if packon_first_hit:
                                    # Create the base packon parse record
                                    qr = QualityRecord(Pofs=PartOfSpeechType.TACKON)
                                    ir = InflectionRecord(qual=qr)
                                    pa.append(ParseRecord(
                                        stem=tack, 
                                        # Use proper internal structuring for Tackons/Packons per your object model
                                        ir=ir,
                                        d_k=DictionaryKind.Addons, 
                                        mnpc=getattr(packon, 'mnpc', 0)
                                    ))
                                    logger.parse("process_packons base PR %s %d",str(pa[-1]),len(pa))
                                    packon_first_hit = False
                                
                                pa.append(ParseRecord(
                                    stem=stem_rec.stem, 
                                    ir=stem_rec.ir, 
                                    d_k=pdl_item.d_k, 
                                    mnpc=getattr(pdl_item.ds, 'mnpc', 0)
                                ))
                                logger.parse("process_packons added PR %s %s %d ",str(pa[-1]),str(stem_rec),len(pa))

    def process_qu_pronouns(self, input_word: str, qkey: int, pa: List[ParseRecord]):
        word = input_word.strip().lower()
        if not word: 
            return
            
        len_word = len(word)
        sl: List[ParseRecord] = []
        ssa_single: List[str] = []
        
        # No blank endings in these pronouns; explicitly load section 4
#  --  No blank endings in these pronouns
        if self.inflections_file:
            self.inflections._read_binary_section(self.inflections_file, 4, self.inflections.lel)
            
        # Optimization for qu-pronouns: max length of 4
        # optimum for qu-pronouns
#  --  M used here while I is used in REDUCE, maybe make consistent
#  --  optimized for qu-pronouns
        max_z = min(4, len_word)
        
        for z in range(max_z, 0, -1):
#  --  Any possible inflections at all
            for item in self.inflections.lel:
                if item is None:
                    continue
                
                # Strictly enforce the Qkey parameter
                if not isinstance(item,InflectionRecord):
                    continue;
                item_key = item.key 
                if item_key != qkey:
                    continue
                    
                suf = item.ending.suf.strip()
                
                # Check size and last character quickly before doing full string comparison
                if len(suf) == z and suf[-1:] == word[-1:]:
                    if self.equ_str(suf[:z].lower(), word[-z:].lower()):
                        stem_length = len_word - z
                        if stem_length <= 18:  # MAX_STEM_SIZE
#  --  Have found an ending that is a possible match
#  --  Add to list of possible ending records
                            stem_val = word[:stem_length]
                            pr = ParseRecord(
                                stem=StemType(stem_val),
                                ir=item,
                                d_k=DictionaryKind.General
                            )
                            logger.parse("process_qu_pronoun:  Adding %s",str(pr))
                            sl.append(pr)
                            
                            # Overwrite SSA array with the latest stem candidate
#  --  may Get set several times
                            ssa_single = [stem_val] 
                            
        # Only search dictionaries if we identified a valid candidate stem
#  --  Only one stem will emerge
        if not ssa_single:
            return
            
        self.search_dictionaries(ssa_single, restriction=DictRestriction.QU_PRON_ONLY)
        
        # Scan PDL for agreement and build the output array
#  --  Now have a PDL, scan for agreement
        for pdl_item in self.pdl:
#  --  Go through all dictionary hits to see
            for stem_rec in sl:
#  --  Over all inflection hits
                # Check pronoun declension agreement
                pdl_decl = getattr(pdl_item.ds.part.pron, 'declension', 0)
                sl_decl = getattr(stem_rec.ir.qual.pron, 'declension', 0)
                
                if pdl_decl == sl_decl:
                    pa.append(ParseRecord(
                        stem=stem_rec.stem,
                        ir=stem_rec.ir, 
                        d_k=pdl_item.d_k,
                        mnpc=getattr(pdl_item.ds, 'mnpc', 0)
                    ))
                    logger.parse("process_qu_pronouns found match, adding to pa %s",str(pa[-1]))

    def try_tackons(self, input_word: str, pa: List[ParseRecord]):
        entering_pa_count = len(pa)
        logger.debug("Trying tackon ");
        TACKONS = getattr(self.addons, 'tackons', [])
        
        for i in range(4, len(TACKONS)): 
            #  4 enclitics     --  Hard number  !!!!!!!!!!!!!!!
            less = input_word.replace(getattr(TACKONS[i], 'tack', "").strip(), "")
            if less != input_word:
#  --  LESS is less
                logger.parse("Trying calling word for new word %s",less)
                self.word(less, pa)
                
                if len(pa) > entering_pa_count:
#  --  we have a possible word
                    tackon_hit = False
                    tackon_on = False
                    tackon_base_pofs = getattr(TACKONS[i].entr.base, 'pofs', PartOfSpeechType.X)
                    
                    if tackon_base_pofs == PartOfSpeechType.X :
                        tackon_hit = True
                    else:
                        for j in range(len(pa) - 1, entering_pa_count - 1, -1):
#  --  Sweep backwards over PA
#  --  Sweeping up inapplicable fixes,
#  --  although we only have TACKONs for X
#  --    or PRON or ADJ - so far
#  --  and there are no fixes for PRON - so far
                            curr_pofs = getattr(pa[j].ir.qual, 'pofs', None)
                            if curr_pofs in (PartOfSpeechType.PREFIX, PartOfSpeechType.SUFFIX) and tackon_on:
#  --  check PART
                                tackon_on = False
                            elif curr_pofs == tackon_base_pofs:
#  --  check PART
                                tackon_hit = True
                                tackon_on = True
                            else:
#  --  check PART
                                pa.pop(j)
                                
                    if tackon_hit:
#  --  Ignore GEN and KIND
#  --  Only one we have other than X
#  --  Forego all checks, even on DECL of ADJ
#  --  -cumque is the only one I have now
#  --  if  . .. .. ..
#  --  else
#  --    PA (J .. PA_LAST - 1) :=
#  --       PA (J + 1 .. PA_LAST);
#  --    PA_LAST := PA_LAST - 1;
#  --  end if;
#  --  check PART
#  --  check PART
#  --  loop sweep over PA
#  --  on PART (= X?)
#  --  Be happy with one ???????
#  --  TACKON_HIT
#  --  we have a possible word
#  --  LESS is less
                        tackon_quality_record = QualityRecord(Pofs=PartOfSpeechType.TACKON)
                        tackon_ir = InflectionRecord(qual=tackon_quality_record)
                        pa.insert(entering_pa_count, ParseRecord(
                            stem=getattr(TACKONS[i], 'tack', ""),
                            ir=tackon_ir,
                            d_k=DictionaryKind.Addons,
                            mnpc=getattr(TACKONS[i], 'mnpc', 0)
                        ))
                        return

    def order_stems(self, sx: List[ParseRecord]):
        if not sx: return
        
        #  Bubble sort since this list should usually be very small (1-5)
        #  Need to remove duplicates in ARRAY_STEMS
        #  This sort is very sloppy
        #  One problem is that it can mix up some of the order of
        #  PREFIX, XXX, LOC; I ought to do this for every set of
        #  results from different approaches not just in one fell
        #  swoop at the end !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
#  --  Bubble sort since this list should usually be very small (1-5)
#  --  Need to remove duplicates in ARRAY_STEMS
#  --  This sort is very sloppy
#  --  One problem is that it can mix up some of the order of
#  --  PREFIX, XXX, LOC; I ought to do this for every set of
#  --  results from different approaches not just in one fell
#  --  swoop at the end !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
        def compare(l: ParseRecord, r: ParseRecord) -> bool:
#  -- the following condition is absurd and should be
#  -- rewritten
            if r.mnpc < l.mnpc: return True
            if r.mnpc == l.mnpc and getattr(r.ir.ending, 'size', 0) < getattr(l.ir.ending, 'size', 0): return True
            if r.mnpc == l.mnpc and getattr(r.ir.ending, 'size', 0) == getattr(l.ir.ending, 'size', 0) and getattr(r.ir, 'qual', 0) < getattr(l.ir, 'qual', 0): return True
            if r.mnpc == l.mnpc and getattr(r.ir.ending, 'size', 0) == getattr(l.ir.ending, 'size', 0) and getattr(r.ir, 'qual', 0) == getattr(l.ir, 'qual', 0) and getattr(r.d_k, 'value', 0) < getattr(l.d_k, 'value', 0): return True
            return False

        n = len(sx)
        for i in range(n):
            for j in range(0, n - i - 1):
                if compare(sx[j], sx[j + 1]):
                    sx[j], sx[j + 1] = sx[j + 1], sx[j]

    def array_stems(self, sx: List[ParseRecord], pa: List[ParseRecord]):
        if not sx: return
        opr = None
        for i in range(len(sx)):
            if opr is not None and getattr(sx[i].ir, 'qual', None) == getattr(opr.ir, 'qual', None) and sx[i].mnpc == opr.mnpc:
#  --  Get rid of duplicates, if ORDER is OK
                continue
            pa.append(sx[i])
            opr = sx[i]


    # ==========================================
    # 4. MAIN ORCHESTRATOR
    # ==========================================

    def word(self, raw_word: str, pa: List[ParseRecord]) -> int:
#  --  WORD
        input_word = raw_word.strip().lower()
        if not input_word: return len(pa)
        logger.parse("Call to Word: input_word is %s",input_word)
        
        pa_save = len(pa)
        
        try:
            self.run_uniques(input_word, pa, pa_save)
            pa_qstart = len(pa)
            TICKONS = getattr(self.addons, 'tickons', [])
            
            # Loop through Tickons (Prefixes), with one extra iteration for the base word
#  --  QU
            for i in range(len(TICKONS) + 1):
                # Reset Parse Array to the state before this loop iteration
                del pa[pa_qstart:]
                
                is_last_iteration = (i == len(TICKONS))
                q_word = input_word
                
                if not is_last_iteration:
                    # Attempt to strip the Tickon
                    tack_str = TICKONS[i].fix.strip()
                    if input_word.startswith(tack_str):
                        q_word = input_word[len(tack_str):].strip()
                        
                        # Add the Tickon to the Parse Array
#  --  The prefix is a TICKON
#  --  and it matches the start of INPUT_WORD
#  --  Add to PA if
#  --  So add prefix line to parse array
                        qr = QualityRecord(Pofs=PartOfSpeechType.PREFIX)
                        ir = InflectionRecord(qual=qr)
                        pa.append(ParseRecord(
                            stem=TICKONS[i].fix, 
                            ir=ir, 
                            d_k=DictionaryKind.Addons, 
                            mnpc=TICKONS[i].mnpc
                        ))
                        logger.parse("word:  added tickon %s [%s] [%s]",TICKONS[i].fix,q_word,str(pa[-1]))
                
                # Only proceed if we are on the last iteration or we successfully stripped a Tickon
                if is_last_iteration or q_word != input_word:
                    expected_pa_len = pa_qstart + (1 if not is_last_iteration else 0)
                    
                    # 1. Standard qu/cu check on the stripped q_word
                    logger.debug("word:  tackons %s %d %d",q_word,len(pa),expected_pa_len)
                    if len(q_word) >= 3 and q_word[:2] in ("qu", "cu"):
#  --  qui is shortest QU_PRON
                        qkey = 1 if q_word[:2] == 'qu' else 2
                        self.process_qu_pronouns(q_word, qkey, pa)
                        for i in pa :
                            logger.parse("word: after process_qu_pronouns packons PA %s",str(i))
                        
                        if len(pa) <= expected_pa_len:
#  --  If did not find a PACKON
#  --  The main WORD processing has been to produce an array of PARSE_RECORD
#  --  as defined in Latin_Utils.Dictionary_Package.
                            self.process_packons(q_word, pa)
                            for i in pa :
                                logger.parse("word: after process_packons PA %s",str(i))
                            
                        if len(pa) > expected_pa_len:
                            break # Successfully resolved, exit the loop
                            
                    # 2. Hardcoded aliqu/alicu kludge checking the raw input_word
                    elif len(input_word) >= 6:
#  --  aliqui as aliQU_PRON
                        if input_word.startswith("aliqu"):
                            self.process_qu_pronouns(input_word, 1, pa)
                        elif input_word.startswith("alicu"):
                            self.process_qu_pronouns(input_word, 2, pa)
                            
                    # Check if anything was actually found (beyond just the Tickon)
                    if len(pa) > expected_pa_len:
                        break # Successfully resolved, exit the loop

            for i in pa :
                logger.parse("word: after tackons PA %s",str(i))
            ss: List[ParseRecord] = []
#  --  Nothing found
#  --  Reset PA_LAST
            self.run_inflections(input_word, ss)
            for i in ss :
                logger.debug("word: after run_inflections ss %s",ParseRecordIOService.put_to_string(i))
                
            sss: List[ParseRecord] = []
            logger.debug("word: prune_stems %d",len(ss))
            self.prune_stems(input_word, ss, sss, pa)
                
                
            if sss:
                for i in sss:
                    logger.parse("word: after prune_stems sss  %s %d %d",ParseRecordIOService.put_to_string(i),len(sss),len(pa))
                self.order_stems(sss)
                self.array_stems(sss, pa)
                
            if len(pa) == pa_save:
                self.try_tackons(input_word, pa)

        except StorageError as e:
            print(f"STORAGE_ERROR exception in WORD while processing =>{raw_word}")
            if word_params.get_flag("Write_Unknowns_To_File") and word_params.unknowns_file:
                word_params.unknowns_file.write(f"{raw_word:<20}========   STORAGE_ERROR  \n")
            del pa[pa_save:]
        except Exception as e:
            logger.error(f"exception in WORD while processing =>{raw_word} {e}")
            traceback.print_exc()
            if word_params.get_flag("Write_Unknowns_To_File") and word_params.unknowns_file:
                word_params.unknowns_file.write(f"{raw_word:<20}========   ERROR: {e}  \n")
            del pa[pa_save:]
        logger.debug("word:  done PA LEN = %d",len(pa))
        for i in pa :
            logger.parse("word: final PA entry %s",ParseRecordIOService.put_to_string(i))
        return len(pa)
