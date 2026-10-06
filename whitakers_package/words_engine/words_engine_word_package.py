from __future__ import annotations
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
    PartOfSpeechType, NullStemType,ComparisonType,NumeralSortType,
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
        self.unknowns_file: Optional[TextIO] = None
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
        self.establish_inflections()
        self.try_to_load_dictionary(DictionaryKind.General)
        self.try_to_load_dictionary(DictionaryKind.Special)

        if (self.user_dictionary_path / "DICTFILE.LOC").exists():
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
        s_padded = s.ljust(MAX_STEM_SIZE, ' ')
        t_padded = t.ljust(MAX_STEM_SIZE, ' ')
        for i in range(MAX_STEM_SIZE):
            if self._equ_char(s_padded[i], t_padded[i]): continue
            if self._gtu_char(s_padded[i], t_padded[i]): return False
            if self._ltu_char(s_padded[i], t_padded[i]): return True
        return False

    def gtu_str(self, s: str, t: str) -> bool:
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
        first_char = sl[0]
        lookup_char = {'v': 'u', 'j': 'i'}.get(first_char, first_char)
        
        # Access the linked list of unique items for this character
        # (Assuming self.uniques is an instance of UniquesPackage)
        current_item = getattr(self.uniques, 'get_unique_list', lambda c: None)(lookup_char)
        
        # Fallback if get_unique_list isn't directly exposed but internal dict is
        if current_item is None and hasattr(self.uniques, 'uniques'):
            current_item = self.uniques.uniques.get(lookup_char)

        while current_item is not None:
            unql = current_item
            
            # DictionaryEntry contains a list of stems; unique entries use the first one
            stem_val = unql.stem if unql.stem else ""
            
            stem_lower = stem_val.strip().lower()
            logger.parse("run_uniques [%s]", stem_lower)
            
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
                
            current_item = current_item.succ


    def dictionary_search(self, ssa: List[str], d_k: DictionaryKind, restriction: DictRestriction = DictRestriction.REGULAR):
        if not ssa: 
            return

        # 1. Translate the nested First_Two function
        def first_two(w: str) -> str:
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
                # Apply UI shift to only the first two characters
                return ui(w_low[0]) + ui(w_low[1]) + w_low[2:]

        # 2. Replicate Load_Pdl nested procedure
        def load_pdl(ds: Any):
            if not isinstance(ds.part,PartEntry) :
                logger.parse("dictionary_search: ds.part is not a PartEntry")
                return
            pofs = ds.part.pofs
            if  pofs == PartOfSpeechType.PRON :
                decl_which = ds.part.pron.declension.which

            
            if restriction == DictRestriction.REGULAR:
                if not (pofs == PartOfSpeechType.PACK or (pofs == PartOfSpeechType.PRON and decl_which == 1)):
                    self.pdl.append(PrunedDictionaryItem(Ds=ds, D_K=d_k))
            elif restriction == DictRestriction.PACK_ONLY:
                if pofs == PartOfSpeechType.PACK:
                    self.pdl.append(PrunedDictionaryItem(Ds=ds, D_K=d_k))
            elif restriction == DictRestriction.QU_PRON_ONLY:
                if pofs == PartOfSpeechType.PRON and decl_which == 1:
                    self.pdl.append(PrunedDictionaryItem(Ds=ds, D_K=d_k))
            else:
                self.pdl.append(PrunedDictionaryItem(Ds=ds, D_K=d_k))
            #logger.parse("dictionary_search: pdl contents %s", PrunedDictionaryItemIOService.to_string(self.pdl[-1]))

        # 3. Determine Search Limits using the external WordSupportPackage
        index_on = ssa[-1]
        processed_index = first_two(index_on)

        if d_k == DictionaryKind.Local:
            # Local uses the first normalized letter plus 'a'
            search_prefix = processed_index[0] + 'a' if processed_index else "a"
            index_first = self.word_support.first_index(search_prefix, d_k)
            index_last = self.word_support.last_index(search_prefix, d_k)
        else:
            # Regular uses the exact output of First_Two
            index_first = self.word_support.first_index(processed_index, d_k)
            index_last = self.word_support.last_index(processed_index, d_k)

        # 4. Perform the Dictionary Search 
        if index_first > 0 and index_first <= index_last:
            j1 = index_first
            j2 = index_last
            jj = 0

            for k in range(len(ssa)):
                stem_req = ssa[k].strip()
                if len(stem_req) > 1:
                    if d_k == DictionaryKind.Local:
                        # Exhaustive sweep for the unordered LOCAL dictionary
                        for j in range(j1, j2 + 1):
                            ds = self.read_dictionary_stem(d_k, j)
                            if ds and self.equ_str(getattr(ds, 'stem', '').lower(), stem_req):
                                logger.parse("dictionary_search: found loading pdl, %d %s %s", j, ds_stem,stem_req)
                                load_pdl(ds)
                                
                    else:
                        # Binary search for the regular ordered dictionaries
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
                                # Exact match found, fan out backwards
                                padded_stem_req = stem_req.ljust(MAX_STEM_SIZE, ' ')
                                for i in range(j, j1 - 1, -1):
                                    ds_scan = self.read_dictionary_stem(d_k, i)
                                    if ds_scan and self.equ_str(getattr(ds_scan, 'stem', '').lower(), padded_stem_req):
                                        jj = i
                                        logger.parse("dictionary_search loading PDL, %d %s",i,str(ds_scan))
                                        load_pdl(ds_scan)
                                    else:
                                        break
                                
                                # Fan out forwards
                                for i in range(j + 1, j2 + 1):
                                    ds_scan = self.read_dictionary_stem(d_k, i)
                                    if ds_scan and self.equ_str(getattr(ds_scan, 'stem', '').lower(), padded_stem_req):
                                        jj = i
                                        logger.parse("dictionary_search loading PDL, %d %s",i,str(ds_scan))
                                        load_pdl(ds_scan)
                                    else:
                                        break
                                break # Exit Binary_Search Loop
                        
                        # Set limits for the next iteration of the Stem_Array_Loop
                        j1 = jj
                        j2 = index_last


    # Tries all possible inflections against the Input word in S
    # and constructs a STEM_LIST of those that survive SL
    def run_inflections(self, s: str, sl: List[ParseRecord], restriction: DictRestriction = DictRestriction.REGULAR):
        word = s.strip().lower()
        logger.debug("Run_inflections:  word %s", word)
        if not word: return

        length_of_word = len(word)
        self.sa = [""] * (max(20, length_of_word + 2))  

        if restriction not in (DictRestriction.PACK_ONLY, DictRestriction.QU_PRON_ONLY) and length_of_word <= 18:
            for ir in self.inflections.bel:
                if ( ir != None ) :
                    pr = ParseRecord(stem=StemTypeIOService.get_from_string(word)[0], d_k=DictionaryKind.General,ir=ir)
                    logger.parse("Run_inflections:  adding blank stem %s",InflectionRecordIOService.put_to_string(ir))
                    sl.append(pr)
                    self.sa[length_of_word] = word

        last_char = word[-1] if word else ''
        section = 0
        if restriction == DictRestriction.REGULAR:
            if last_char in ('a', 'c', 'd', 'e', 'i'): section = 1
            elif last_char in ('m', 'n', 'o', 'r'): section = 2
            elif last_char == 's': section = 3
            elif last_char in ('t', 'u'): section = 4
        elif restriction in (DictRestriction.PACK_ONLY, DictRestriction.QU_PRON_ONLY):
            section = 4
        logger.debug("Run_inflections:  word %s section %d",word,section)
        if section == 0: return

        if self.inflections_file:
            self.inflections._read_binary_section(self.inflections_file, section, self.inflections.lel)

        max_ending_size = min(9, length_of_word) 

        for z in range(max_ending_size, 0, -1):
            for item in self.inflections.lel:
                if ( item == None ) :
                    continue;
                suf = getattr(getattr(item, 'ending', None), 'suf', '')
                suf = suf.strip()

                if len(suf) == z and suf[-1:] == word[-1:]:
                    if self.equ_str(suf[:z].lower(), word[-z:].lower()):
                        stem_length = length_of_word - z
                        if stem_length <= 18:
                            pr = ParseRecord(
                                stem=StemType(word[:stem_length]),
                                ir=item,
                                d_k=DictionaryKind.General
                            )
                            sl.append(pr)
                            logger.parse("run_inflections: match to [%s.%s] len %d ir [%s]",word[:stem_length],word[-z:],stem_length,str(item))
                            self.sa[stem_length] = pr.stem

    def search_dictionaries(self, ssa: List[str], restriction: DictRestriction = DictRestriction.REGULAR):
        self.pdl = [] 
        if not ssa: return

        fc = ' '
        #logger.parse("search dictionaries ssa  is item [%s] [%s] %d %d",ssa[0],ssa[1],len(ssa[0]),len(ssa[1]))
        if len(ssa) > 0 and len(ssa[0]) > 0:
            if ssa[0][0] == ' ' and len(ssa) > 1 :
                l=len(ssa[1]);
                if  l == 1  or ( l> 1 and ssa[1][1] == ' ' ):
                    fc=ssa[1][0]
            else :
                l=len(ssa[0])
                if ( l==1 or (l>1 and ssa[0][1] == ' ')) :
                    fc = ssa[0][0]

        if fc != ' ':
            logger.parse("search dictionaries fc is item %s",fc)
            for bdl_item in self.word_support.bdl:
                logger.parse("search_dictionaries:  bdl Type %s",type(bdl_item))
                logger.parse("search dictionaries bdl item %s",DictionaryStemIOService.to_string(bdl_item))
                if bdl_item and len(bdl_item.stem) > 0 and self.equ_str(bdl_item.stem[0].lower(), fc):
                    logger.parse("search dictionaries Adding to pdl  bdl item %s",DictionaryStemIOService.to_string(bdl_item))
                    self.pdl.append(PrunedDictionaryItem(Ds=bdl_item, D_K=DictionaryKind.General))

        for d_k, is_avail in self.dictionary_available.items():
            self.dictionary_search(ssa, d_k, restriction) 

    '''
    def reduce_stem_list(self, sx: List[ParseRecord], sxx: List[ParseRecord], prefix: Any = None, suffix: Any = None):
        def compare_keys(left_key:int,right_key :int) -> bool :
            if ( left_key == right_key or right_key == 0 ) :
                return True;
            return False;
            
        logger.parse("reduce_stem_list:  prefix %s suffix %s size of sx %d",str(prefix),str(suffix),len(sx))
        for pdl_item in self.pdl:
            logger.parse("reduce_stem_list Outer Loop on PDL%s",PrunedDictionaryItemIOService.to_string(pdl_item))
            pdl_part = getattr(pdl_item.ds, 'part', None)
            pdl_key = getattr(pdl_item.ds, 'key', 0)
            mnpc_part = getattr(pdl_item.ds, 'mnpc', 0)
            pdl_p = getattr(pdl_part, 'pofs', None)

            # Check suffix constraints
            if suffix:
                if pdl_p in ('N', 'Adj') and getattr(pdl_part, pdl_p.lower()).decl == (9, 8):
                    continue
                if getattr(suffix.entr, 'root', None) >= pdl_p and compare_keys(pdl_key, getattr(suffix.entr, 'root_key', 0)):
                    pdl_key = getattr(suffix.entr, 'target_key', 0)
                    pdl_p = getattr(suffix.entr.target, 'pofs', None)
                else:
                    continue

            # Check prefix constraints
            if prefix:
                if pdl_p in ('N', 'Adj') and getattr(pdl_part, pdl_p.lower()).decl == (9, 8):
                    continue
                root_req = getattr(prefix.entr, 'root', None)
                if root_req not in (pdl_p, 'X'):
                    continue

            # Compare against parsed STEM list
            for stem_record in sx:
                ls = len(getattr(pdl_item.ds, 'stem', '').strip()) 
                if ls == len(stem_record.stem):
                    logger.parse("reduce_stem_list:  inner loop Stem is %s",ParseRecordIOService.put_to_string(stem_record))
                    sl_key = getattr(stem_record.ir, 'key', 0)
                    sl_pofs = getattr(stem_record.ir.qual, 'pofs', None)
                    pdl_ps = WhitEnumIOService.to_string(PartOfSpeechType,pdl_p)

                    logger.parse("reduce_stem_list: keys [%d] [%d] %s ",pdl_key,sl_key,pdl_ps)
                    if (compare_keys(pdl_key, sl_key) or (pdl_key == 0 and pdl_ps in ('N', 'Adj', 'V') and sl_key in (1, 2))) and pdl_p == sl_pofs:
                        
                        # Apply parts of speech inheritance mapping
                        if ( pdl_ps == 'N' ) :
                            logger.parse("reduce_stem_list:  got type of %s %s",type(getattr(pdl_part.n,'declension',0)),type(pdl_part.n))
                            d1 = getattr(pdl_part.n, 'declension', 0)
                            d2 = getattr(stem_record.ir.qual.noun, 'declension', 0)
                            logger.parse("reduce_stem_list:  d1 %s d2 %s %s",str(d1),str(d2),d1<=d2);
                        if ( pdl_ps == 'PRON' ) :
                            logger.parse("reduce_stem_list:  got type of %s %s",type(getattr(pdl_part.pron,'declension',0)),type(pdl_part.n))
                            d1 = getattr(pdl_part.pron, 'declension', 0)
                            d2 = getattr(stem_record.ir.qual.pron, 'declension', 0)
                            logger.parse("reduce_stem_list:  d1 %s d2 %s %s",str(d1),str(d2),d1<=d2);

                        if pdl_ps == 'N' and getattr(pdl_part.n, 'declension', 0) <= getattr(stem_record.ir.qual.noun, 'declension', 0):
                            logger.parse("reduce_stem_list:  append to sxx %s",stem_record.stem);
                            sxx.append(ParseRecord(stem=stem_record.stem, ir=stem_record.ir, d_k=pdl_item.d_k, mnpc=mnpc_part))
                        elif pdl_ps == 'PRON' and getattr(pdl_part.pron, 'declension', 0) <= getattr(stem_record.ir.qual.pron, 'declension', 0):
                            sxx.append(ParseRecord(stem=stem_record.stem, ir=stem_record.ir, d_k=pdl_item.d_k, mnpc=mnpc_part))
                        elif pdl_ps == 'ADJ' and getattr(pdl_part.adj, 'declension', 0) <= getattr(stem_record.ir.qual.adj, 'declension', 0):
                            sxx.append(ParseRecord(stem=stem_record.stem, ir=stem_record.ir, d_k=pdl_item.d_k, mnpc=mnpc_part))
                        elif pdl_ps == 'V' and getattr(pdl_part.v, 'con', 0) <= getattr(stem_record.ir.qual.verb, 'con', 0):
                            sxx.append(ParseRecord(stem=stem_record.stem, ir=stem_record.ir, d_k=pdl_item.d_k, mnpc=mnpc_part))
                        elif pdl_ps in ('PREP', 'CONJ', 'INTERJ', 'ADV', 'NUM'):
                            sxx.append(ParseRecord(stem=stem_record.stem, ir=stem_record.ir, d_k=pdl_item.d_k, mnpc=mnpc_part))
    '''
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
        sxx.clear()
        for pdl_item in self.pdl:
            pdl_part = copy.deepcopy(getattr(pdl_item.ds, 'part', None))
            pdl_key = getattr(pdl_item.ds, 'key', 0)
            mnpc_part = getattr(pdl_item.ds, 'mnpc', 0)
            pdl_p = getattr(pdl_part, 'pofs', None)
            pdl_ps = WhitEnumIOService.to_string(PartOfSpeechType,pdl_p)
            logger.parse("reduce_stem_list Outer Loop on PDL %s %s",PrunedDictionaryItemIOService.to_string(pdl_item),pdl_ps)

            # 1. Check Suffix Constraints
            if suffix:
                logger.parse("reduce_stem_list Suffix Constraint")
                is_noun_abbr = (pdl_ps == 'N' and getattr(pdl_part.n, 'declension', None) == (9, 8))
                is_adj_abbr = (pdl_ps == 'ADJ' and getattr(pdl_part.adj, 'declension', None) == (9, 8))
                if is_noun_abbr or is_adj_abbr:
                    continue
                
                suffix_root = getattr(suffix.entr, 'root', None)
                suffix_root_key = getattr(suffix.entr, 'root_key', 0)
                
                if compare_pofs(pdl_p, suffix_root) and (
                    compare_keys(pdl_key, suffix_root_key) or 
                    (pdl_key == 0 and pdl_ps in ('N', 'ADJ', 'V') and suffix_root_key in (1, 2))
                ):
                    # Transform PDL_PART to TARGET
                    target_pofs = getattr(suffix.entr.target, 'pofs', None)
                    target_pofss = WhitEnumIOService.to_string(PartOfSpeechType,target_pofs)
                    pdl_part_update = {'pofs': target_pofs}
                    if target_pofs == PartOfSpeechType.N: pdl_part_update['n'] = suffix.entr.target.n
                    elif target_pofs == PartOfSpeechType.PRON: pdl_part_update['pron'] = suffix.entr.target.pron
                    elif target_pofs == PartOfSpeechType.ADJ: pdl_part_update['adj'] = suffix.entr.target.adj
                    elif target_pofs == PartOfSpeechType.NUM: pdl_part_update['num'] = suffix.entr.target.num
                    elif target_pofs == PartOfSpeechType.ADV: pdl_part_update['adv'] = suffix.entr.target.adv
                    elif target_pofs == PartOfSpeechType.V: pdl_part_update['v'] = suffix.entr.target.v
                    
                    pdl_part = pdl_part.model_copy(update=pdl_part_update)
                    
                    pdl_key = getattr(suffix.entr, 'target_key', 0)
                    pdl_p = target_pofs
                    pdl_ps = target_pofss
                else:
                    continue

            # 2. Check Prefix Constraints
            if prefix:
                is_noun_abbr = (pdl_ps == 'N' and getattr(pdl_part.n, 'declension', None) == (9, 8))
                is_adj_abbr = (pdl_ps == 'ADJ' and getattr(pdl_part.adj, 'declension', None) == (9, 8))
                if is_noun_abbr or is_adj_abbr or pdl_ps in ('INTERJ', 'CONJ'):
                    continue
                    
                prefix_root = getattr(prefix.entr, 'root', None)
                if pdl_p != prefix_root and getattr(pdl_part, 'pofs', None) != prefix_root and prefix_root != PartOfSpeechType.X:
                    continue

            # 3. Compare Against Parsed STEM List and Transform
            for sl in sx:
                # In Python, we calculate the length of the string without the prefix to simulate Ada's Subtract_Prefix logic
                prefix_len = len(prefix.fix.strip()) if prefix else 0
                suffix_len = len(suffix.fix.strip()) if suffix else 0
                expected_len = len(getattr(pdl_item.ds, 'stem', '').strip())

                if expected_len == (len(sl.stem) - prefix_len - suffix_len):
                    sl_key = getattr(sl.ir, 'key', 0)
                    sl_pos = getattr(sl.ir.qual, 'pofs', None)
                    eff_poss = WhitEnumIOService.to_string(PartOfSpeechType,self.word_support.eff_part(sl_pos))
                    sl_pofs = WhitEnumIOService.to_string(PartOfSpeechType,sl_pos)
                    
                    # Ensure effective POFS matches
                    if (compare_keys(pdl_key, sl_key) or 
                        (pdl_key == 0 and pdl_ps in ('N', 'ADJ', 'V') and sl_key in (1, 2))
                    ) and compare_pofs(getattr(pdl_part, 'pofs', None), eff_poss):
                        logger.parse("reduce_stem_list:  inner loop Stem is %s",ParseRecordIOService.put_to_string(sl))
                        
                        stem_val = sl.stem[prefix_len:] if prefix else sl.stem
                        
                        # --- IR Reconstruction Block ---
                        new_ir = None

                        if pdl_ps == 'N':
                            pdl_decl = getattr(pdl_part.n, 'declension', 0)
                            sl_decl = getattr(sl.ir.qual.noun, 'declension', 0)
                            pdl_gender = getattr(pdl_part.n, 'gender', None)
                            
                            if pdl_decl <= sl_decl and compare_gender(pdl_gender,getattr(sl.ir.qual.noun, 'gender', None)):
                                new_noun = sl.ir.qual.noun.model_copy(update={'declension': pdl_decl, 'gender': pdl_gender})
                                new_qual = sl.ir.qual.model_copy(update={'pofs': PartOfSpeechType.N, 'noun': new_noun})
                                new_ir = sl.ir.model_copy(update={'qual': new_qual})
                                
                        elif pdl_ps == 'PRON':
                            pdl_decl = getattr(pdl_part.pron, 'declension', 0)

                            if pdl_decl  <= getattr(sl.ir.qual.pron, 'declension', 0):
                                new_pron = sl.ir.qual.pron.model_copy(update={'declension': pdl_decl})
                                new_qual = sl.ir.qual.model_copy(update={'pofs': PartOfSpeechType.PRON, 'pron': new_pron})
                                new_ir = sl.ir.model_copy(update={'qual': new_qual})
                                
                        elif pdl_ps == 'ADJ':
                            pdl_decl = getattr(pdl_part.adj, 'declension', 0)
                            sl_decl = getattr(sl.ir.qual.adj, 'declension', 0)
                            pdl_co = getattr(pdl_part.adj, 'comparison', ComparisonType.X)
                            sl_co = getattr(sl.ir.qual.adj, 'comparison', ComparisonType.X )
                            
                            if pdl_decl <= getattr(sl.ir.qual.adj, 'declension', 0) and (sl_co <= pdl_co or sl_co == ComparisonType.X or pdl_co == ComparisonType.X):
                                final_co = pdl_co if pdl_co != ComparisonType.X else self.word_support.adj_comp_from_key(pdl_key)
                                new_adj = sl.ir.qual.adj.model_copy(update={'declension': pdl_decl, 'comparison': final_co})
                                new_qual = sl.ir.qual.model_copy(update={'pofs': PartOfSpeechType.ADJ, 'adj': new_adj})
                                new_ir = sl.ir.model_copy(update={'qual': new_qual})

                        elif pdl_ps == 'NUM':
                            if getattr(pdl_part.num, 'declension', 0) <= getattr(sl.ir.qual.num, 'declension', 0) and pdl_key == sl_key:
                                pdl_sort = getattr(pdl_part.num, 'sort', NumeralSortType.X)
                                final_sort = pdl_sort if pdl_sort != NumeralSortType.X else self.word_support.num_sort_from_key(pdl_key)
                                new_num = sl.ir.qual.num.model_copy(update={'declension': getattr(pdl_part.num, 'declension', 0), 'sort': final_sort})
                                logger.parse("reduce_stem_list  pdl_key=%d final_sort=%s %s",pdl_key,final_sort,pdl_sort)
                                new_qual = sl.ir.qual.model_copy(update={'pofs': PartOfSpeechType.NUM, 'num': new_num})
                                new_ir = sl.ir.model_copy(update={'qual': new_qual})
                                
                        elif pdl_ps == 'ADV':
                            pdl_co = getattr(pdl_part.adv, 'comparison', ComparisonType.X)
                            sl_co = getattr(sl.ir.qual.adv, 'comparison', ComparisonType.X)
                            if pdl_co <= sl_co or sl_co == ComparisonType.X or pdl_co == ComparisonType.X:
                                final_co = pdl_co if pdl_co != ComparisonType.X else self.word_support.adv_comp_from_key(pdl_key)
                                #logger.parse("reduce_stem_list %s %s  %s %d", final_co,pdl_co,sl_co,pdl_key )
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
                            logger.parse("reduce Stem list match added to sxx  %s %s",stem_val,InflectionRecordIOService.put_to_string(new_ir))
                            sxx.append(ParseRecord(
                                stem=stem_val, 
                                ir=new_ir, 
                                d_k=pdl_item.d_k, 
                                mnpc=mnpc_part
                            ))
                                

    def apply_prefix(self, sa: List[str], suffix: Any, sx: List[ParseRecord], sxx: List[ParseRecord], pa: List[ParseRecord]):
        if not dev_params.get_mdev_flag(MdevType.Use_Prefixes): return
        sxx.clear()
        
        prefixes = getattr(self.addons, 'prefixes', [])
        l_counter = 0
        for pref in prefixes:
            ssa_new = []
            for stem in sa:
                if stem.startswith(pref.fix):
                    ssa_new.append(stem[len(pref.fix):][:18])
                    l_counter += 1
            
            if l_counter > 0 and ssa_new:
                self.search_dictionaries(ssa_new)
                if self.pdl:
                    self.reduce_stem_list(sx, sxx, pref, suffix)
                    if sxx:
                        qr=QualityRecord(Pofs=PartOfSpeechType.PREFIX)
                        ir=InflectionRecord(qual=qr)
                        pa.append(ParseRecord(stem=pref.fix, d_k=DictionaryKind.Addons, mnpc=pref.mnpc,ir=ir))
                        logger.parse("Adding prefix record %s",InflectionRecordIOService.put_to_string(ir))
                        break
        logger.parse("apply prefix len of sxx is %d",len(sxx))

    def apply_suffix(self, sa: List[str], sx: List[ParseRecord], sxx: List[ParseRecord], pa: List[ParseRecord]):
        suffixes = getattr(self.addons, 'suffixes', [])

        for suff in suffixes:
            s_f = suff.fix.strip()
            l_counter = 0
            ssa_new = []
            for stem in sa:
                if stem.endswith(s_f):
                    ssa_new.append(stem[:-len(s_f)][:18])
                    l_counter += 1
            
            if l_counter > 0 and ssa_new:
                self.search_dictionaries(ssa_new)
                if self.pdl:
                    logger.parse("Apply_suffix call reduce_stem_list %d  %s %s %d",len(sx),s_f, SuffixEntryIOService.to_string(suff.entr),suff.mnpc)
                    self.reduce_stem_list(sx, sxx, None, suff)
                    if sxx:
                        # dummy records.
                        qr=QualityRecord(Pofs=PartOfSpeechType.SUFFIX)
                        ir=InflectionRecord(qual=qr)
                        logger.parse("Adding suffix record %s",InflectionRecordIOService.put_to_string(ir))
                        pa.append(ParseRecord(stem=suff.fix, d_k=DictionaryKind.Addons, mnpc=suff.mnpc,ir=ir))
                        pa.extend(sxx)
                        logger.parse("Added sxx matches to pa %d %d",len(pa),len(sxx))
                else:
                    self.apply_prefix(ssa_new, suff, sx, sxx, pa)
                    logger.parse("apply suffix after apply_prefix len of sxx is %d",len(sxx))
                    if sxx:
                        pa.append(ParseRecord(stem=suff.fix, d_k=DictionaryKind.Addons, mnpc=suff.mnpc))
                        pa.extend(sxx)
                logger.parse("apply_suffix final count pa  %d sxx %d",len(pa),len(sxx))

    def prune_stems(self, input_word: str, sx: List[ParseRecord], sxx: List[ParseRecord], pa: List[ParseRecord]):
        if not sx: return

        self.ssa = []
        for z in range(min(18, len(input_word)) + 1):
            if z < len(self.sa) and self.sa[z]:
                logger.debug("prune_stems sa  %s %d",self.sa[z],z)
                self.ssa.append(self.sa[z])

        if not dev_params.get_mdev_flag(MdevType.Do_Only_Fixes):
            self.search_dictionaries(self.ssa)

        logger.debug("prune_stems %d %d %d",len(pa),len(sx),len(sxx))
        pa_last = len(pa)
        pdl_index = len(self.pdl)

        if ((pa_last == 0 and pdl_index == 0) or dev_params.get_mdev_flag(MdevType.Do_Fixes_Anyway)) and word_params.get_flag("Do_Fixes"):
            logger.debug("prune_stems applying fixes")
            if not sxx:
                self.apply_prefix(self.ssa, None, sx, sxx, pa)
            if not sxx:
                self.apply_suffix(self.ssa, sx, sxx, pa)
            if not sxx:
                self.apply_prefix(self.ssa, None, sx, sxx, pa)
        else:
            self.reduce_stem_list(sx, sxx, None, None)
            if pa_last == 0 and not sxx:
                if word_params.get_flag("Do_Fixes") :
                    self.apply_suffix(self.ssa, sx, sxx, pa)
                    if not sxx:
                        self.apply_prefix(self.ssa, None, sx, sxx, pa)

    def process_packons(self, input_word: str, pa: List[ParseRecord]):
        packons = getattr(self.addons, 'packons', [])
        
        for packon in packons:
            tack = getattr(packon, 'tack', "").strip()
            
            # Using endswith for precise suffix targeting instead of global replace
            if not input_word.endswith(tack):
                continue
                
            word = input_word[:-len(tack)] 
            packon_length = len(tack)
            len_word = len(word)
            
            if word != input_word:
                packon_first_hit = True
                
                # Replicating Ada dam -> m/n kludge
                if tack[:3] == "dam" and word.endswith('n'):
                    word = word[:-1] + 'm'
                    
                sl: List[ParseRecord] = []
                ssa_single: List[str] = []
                
                # No blank endings in these pronouns
                if self.inflections_file:
                    self.inflections._read_binary_section(self.inflections_file, 4, self.inflections.lel)
                
                # ADA loop size is 6, optimized for packons
                max_z = min(6, len_word)
                
                for z in range(max_z, 0, -1):
                    for item in self.inflections.lel:
                        if item is None:
                            continue
                            
                        suf = getattr(getattr(item, 'ending', None), 'suf', '').strip()
                        
                        if len(suf) == z and suf[-1:] == word[-1:]:
                            if self.equ_str(suf[:z].lower(), word[-z:].lower()):
                                
                                # Crucial ADA logic: Inflect agrees with PACKON.BASE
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
                                        # Accurately isolate the stripped stem for dictionary search
                                        ssa_single = [stem_val]

                # Only search dictionaries if we found a valid stem
                if not ssa_single:
                    continue
                    
                self.search_dictionaries(ssa_single, restriction=DictRestriction.PACK_ONLY)
                
                # Scan PDL for agreement
                for pdl_item in self.pdl:
                    for stem_rec in sl:
                        de = self.read_dictionary_entry(pdl_item.d_k, getattr(pdl_item.ds, 'mnpc', 0))
                        mean_str = getattr(de, 'mean', "").strip()
                        
                        # Does attached PACKON agree with dictionary meaning rules?
                        if mean_str[:4] == "(w/-" and mean_str[4:4+packon_length] == tack:
                            
                            pdl_decl = getattr(pdl_item.ds.part.pack, 'declension', 0)
                            sl_decl = getattr(stem_rec.ir.qual.pron, 'declension', 0)
                            
                            if pdl_decl == sl_decl:
                                if packon_first_hit:
                                    # Create the base packon parse record
                                    pa.append(ParseRecord(
                                        stem=tack, 
                                        # Use proper internal structuring for Tackons/Packons per your object model
                                        d_k=DictionaryKind.Addons, 
                                        mnpc=getattr(packon, 'mnpc', 0)
                                    ))
                                    packon_first_hit = False
                                
                                pa.append(ParseRecord(
                                    stem=stem_rec.stem, 
                                    ir=stem_rec.ir, 
                                    d_k=pdl_item.d_k, 
                                    mnpc=getattr(pdl_item.ds, 'mnpc', 0)
                                ))
    '''
    def process_packons(self, input_word: str, pa: List[ParseRecord]):
        packons = getattr(self.addons, 'packons', [])
        packon_first_hit = False
        sl = []
        
        for packon in packons:
            tack = getattr(packon, 'tack', "")
            word = input_word.replace(tack, "")
            packon_length = len(tack.strip())
            
            if word != input_word:
                packon_first_hit = True
                
                # Replicating Ada dam -> m/n kludge
                if tack[:3] == "dam" and word.endswith('n'):
                    word = word[:-1] + 'm'
                    
                logger.parse("Calling from_inflections from process packons")
                self.run_inflections(word, sl, restriction=DictRestriction.PACK_ONLY)
                ssa_single = [word[:18]]
                self.search_dictionaries(ssa_single, restriction=DictRestriction.PACK_ONLY)
                
                for pdl_item in self.pdl:
                    for stem_rec in sl:
                        de = self.read_dictionary_entry(pdl_item.d_k, getattr(pdl_item.ds, 'mnpc', 0))
                        mean_str = getattr(de, 'mean', "").strip()
                        if mean_str[:4] == "(w/-" and mean_str[4:4+packon_length] == tack.strip():
                            if getattr(pdl_item.ds.part.pack, 'declension', 0) == getattr(stem_rec.ir.qual.pron, 'declension', 0):
                                if packon_first_hit:
                                    pa.append(ParseRecord(stem=tack, d_k=DictionaryKind.Addons, mnpc=getattr(packon, 'mnpc', 0)))
                                    packon_first_hit = False
                                pa.append(ParseRecord(stem=stem_rec.stem, ir=stem_rec.ir, d_k=pdl_item.d_k, mnpc=getattr(pdl_item.ds, 'mnpc', 0)))

    def process_qu_pronouns(self, input_word: str, qkey: int, pa: List[ParseRecord]):
        word = input_word.strip().lower()
        sl = []
        
        logger.parse("Calling from_inflections from process qu pronouns")
        self.run_inflections(word, sl, restriction=DictRestriction.QU_PRON_ONLY)
        ssa_single = [word[:18]]
        self.search_dictionaries(ssa_single, restriction=DictRestriction.QU_PRON_ONLY)
        
        for pdl_item in self.pdl:
            for stem_rec in sl:
                if getattr(pdl_item.ds.part.pron, 'declension', 0) == getattr(stem_rec.ir.qual.pron, 'declension', 0):
                    pa.append(ParseRecord(stem=stem_rec.stem, ir=stem_rec.ir, d_k=pdl_item.d_k, mnpc=getattr(pdl_item.ds, 'mnpc', 0)))
    '''
    def process_qu_pronouns(self, input_word: str, qkey: int, pa: List[ParseRecord]):
        word = input_word.strip().lower()
        if not word: 
            return
            
        len_word = len(word)
        sl: List[ParseRecord] = []
        ssa_single: List[str] = []
        
        # No blank endings in these pronouns; explicitly load section 4
        if self.inflections_file:
            self.inflections._read_binary_section(self.inflections_file, 4, self.inflections.lel)
            
        # Optimization for qu-pronouns: max length of 4
        max_z = min(4, len_word)
        
        for z in range(max_z, 0, -1):
            for item in self.inflections.lel:
                if item is None:
                    continue
                
                # Strictly enforce the Qkey parameter
                if not isinstance(item,InflectionRecord):
                    logger.error("process_qu_pronouns item is not an InflectionRecord")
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
                            stem_val = word[:stem_length]
                            pr = ParseRecord(
                                stem=StemType(stem_val),
                                ir=item,
                                d_k=DictionaryKind.General
                            )
                            sl.append(pr)
                            
                            # Overwrite SSA array with the latest stem candidate
                            ssa_single = [stem_val] 
                            
        # Only search dictionaries if we identified a valid candidate stem
        if not ssa_single:
            return
            
        self.search_dictionaries(ssa_single, restriction=DictRestriction.QU_PRON_ONLY)
        
        # Scan PDL for agreement and build the output array
        for pdl_item in self.pdl:
            for stem_rec in sl:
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

    def try_tackons(self, input_word: str, pa: List[ParseRecord]):
        entering_pa_count = len(pa)
        logger.parse("Trying tackon ");
        TACKONS = getattr(self.addons, 'tackons', [])
        
        for i in range(4, len(TACKONS)): 
            logger.parse("Trying tackon [%s] [%s]",TACKONS[i].tack,getattr(TACKONS[i], 'tack',""))
            less = input_word.replace(getattr(TACKONS[i], 'tack', "").strip(), "")
            logger.parse("Trying tackon call to new word %s",less)
            if less != input_word:
                logger.parse("Trying calling word for new word %s",less)
                self.word(less, pa)
                
                if len(pa) > entering_pa_count:
                    tackon_hit = False
                    tackon_on = False
                    tackon_base_pofs = getattr(TACKONS[i].entr.base, 'pofs', PartOfSpeechType.X)
                    
                    if tackon_base_pofs == PartOfSpeechType.X :
                        tackon_hit = True
                    else:
                        for j in range(len(pa) - 1, entering_pa_count - 1, -1):
                            curr_pofs = getattr(pa[j].ir.qual, 'pofs', None)
                            if curr_pofs in (PartOfSpeechType.PREFIX, PartOfSpeechType.SUFFIX) and tackon_on:
                                tackon_on = False
                            elif curr_pofs == tackon_base_pofs:
                                tackon_hit = True
                                tackon_on = True
                            else:
                                pa.pop(j)
                                
                    if tackon_hit:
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
        
        def compare(l: ParseRecord, r: ParseRecord) -> bool:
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
        logger.parse("order_stems %d %d",len(sx),n)

    def array_stems(self, sx: List[ParseRecord], pa: List[ParseRecord]):
        if not sx: return
        opr = None
        for i in range(len(sx)):
            if opr is not None and getattr(sx[i].ir, 'qual', None) == getattr(opr.ir, 'qual', None) and sx[i].mnpc == opr.mnpc:
                continue
            pa.append(sx[i])
            opr = sx[i]


    # ==========================================
    # 4. MAIN ORCHESTRATOR
    # ==========================================

    def word(self, raw_word: str, pa: List[ParseRecord]) -> int:
        input_word = raw_word.strip().lower()
        if not input_word: return len(pa)
        
        pa_save = len(pa)
        
        try:
            logger.debug("word: run_uniques")
            self.run_uniques(input_word, pa, pa_save)
            logger.debug("word: finished run_uniques %d", len(pa))
            
            pa_qstart = len(pa)
            TICKONS = getattr(self.addons, 'tickons', [])
            
            for i in range(len(TICKONS) + 1):
                q_word = input_word 
                if len(q_word) >= 3 and q_word[:2] in ("qu", "cu"):
                    if len(pa) <= pa_qstart:
                        self.process_qu_pronouns(q_word, 1 if q_word[:2] == 'qu' else 2, pa) 
                        if len(pa) <= pa_qstart:
                            self.process_packons(q_word, pa)
                    else:
                        break

            logger.debug("word: run_inflections from word %s %d %d",input_word,len(pa),pa_save)
            ss: List[ParseRecord] = []
            self.run_inflections(input_word, ss)
            for i in ss :
                logger.parse("word: after run_inflections ss %s",ParseRecordIOService.put_to_string(i))
                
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
            if word_params.get_flag("Write_Unknowns_To_File") and self.unknowns_file:
                self.unknowns_file.write(f"{raw_word:<20}========   STORAGE_ERROR  \n")
            del pa[pa_save:]
        except Exception as e:
            print(f"exception in WORD while processing =>{raw_word} {e}")
            traceback.print_exc()
            if word_params.get_flag("Write_Unknowns_To_File") and self.unknowns_file:
                self.unknowns_file.write(f"{raw_word:<20}========   ERROR: {e}  \n")
            del pa[pa_save:]
        logger.debug("word:  done PA LEN = %d",len(pa))
        for i in pa :
            logger.parse("word: final PA entry %s",ParseRecordIOService.put_to_string(i))
        return len(pa)
