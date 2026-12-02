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
from typing import Final, List, Optional, Tuple, TextIO, TypeAlias, Annotated
from pydantic import BaseModel, Field, ConfigDict
from pathlib import Path
import traceback
import logging
logger = logging.getLogger(__name__)

# --- Dependencies from Latin_Utils (Import context) ---
from ..inflections_package import (
    StemType, PartOfSpeechType, MeaningType, 
    NullStemType, StemKeyType, NullMeaningType, MAX_STEM_SIZE, MAX_MEANING_SIZE
)

from ..inflections_package.latin_utils_inflections_package import WhitEnumIOService

from ..dictionary_package import (
        AdjectiveEntry,
        AdjectiveEntryIOService,
        NounEntry,
        NounEntryIOService,
        PronounEntry,
        PronounEntryIOService,
        PropackEntry,
        PropackEntryIOService,
        AdverbEntry,
        AdverbEntryIOService,
        VerbEntry,
        VerbEntryIOService,
        NumeralEntry, 
        NumeralEntryIOService,

)
from ..latin_utils import StringsPackage

# Assuming availability of these packages based on Ada context
from ..latin_utils.support_utils_developer_parameters import (
    MdevType
)
from ..latin_utils.latin_utils_all_config import dev_params

# --- Type Aliases and Subtypes ---

FixType: TypeAlias = StemType
NullFixType: Final[StemType] = NullStemType
MaxFixSize: Final[int] = MAX_STEM_SIZE

TargetPofsType: TypeAlias = Annotated[
    PartOfSpeechType, 
    Field(description="Range X .. V")
]

# --- Core Addons Data Models ---

class TargetEntry(BaseModel):
    """Variant record wrapper for Target."""
    model_config = ConfigDict(frozen=True)
    pofs: TargetPofsType = PartOfSpeechType.X
    n: Optional[NounEntry] = None
    pron: Optional[PronounEntry] = None
    pack: Optional[PropackEntry] = None
    adj: Optional[AdjectiveEntry] = None
    num: Optional[NumeralEntry] = None
    adv: Optional[AdverbEntry] = None
    v: Optional[VerbEntry] = None

class TackonEntry(BaseModel):
    model_config = ConfigDict(frozen=True)
    base: TargetEntry = Field(default_factory=TargetEntry)

class PrefixEntry(BaseModel):
    model_config = ConfigDict(frozen=True)
    root: PartOfSpeechType = PartOfSpeechType.X
    target: PartOfSpeechType = PartOfSpeechType.X

class SuffixEntry(BaseModel):
    model_config = ConfigDict(frozen=True)
    root: PartOfSpeechType = PartOfSpeechType.X
    root_key: StemKeyType = 0
    target: TargetEntry = Field(default_factory=TargetEntry)
    target_key: StemKeyType = 0

# --- Addon Items ---

class TackonItem(BaseModel):
    model_config = ConfigDict(validate_assignment=True)
    pofs: PartOfSpeechType = PartOfSpeechType.TACKON
    tack: StemType = NullStemType
    entr: TackonEntry = Field(default_factory=TackonEntry)
    mnpc: int = 0

class PrefixItem(BaseModel):
    model_config = ConfigDict(validate_assignment=True)
    pofs: PartOfSpeechType = PartOfSpeechType.PREFIX
    fix: FixType = NullFixType
    connect: str = Field(default=" ", min_length=1, max_length=1)
    entr: PrefixEntry = Field(default_factory=PrefixEntry)
    mnpc: int = 0

class SuffixItem(BaseModel):
    model_config = ConfigDict(validate_assignment=True)
    pofs: PartOfSpeechType = PartOfSpeechType.SUFFIX
    fix: FixType = NullFixType
    connect: str = Field(default=" ", min_length=1, max_length=1)
    entr: SuffixEntry = Field(default_factory=SuffixEntry)
    mnpc: int = 0

# --- I/O Service Classes ---
import struct
from typing import Tuple

# Assuming imports from your larger package structure:
from ..inflections_package import PartOfSpeechType


class TargetEntryIOService:
    # From Ada: Target_Entry_Io.Default_Width := Part_Of_Speech_Type_IO.Default_Width + 1 + Numeral_Entry_IO.Default_Width
    DEFAULT_WIDTH: int = PartOfSpeechType.get_str_width() + 1 + NumeralEntryIOService.DEFAULT_WIDTH

    @staticmethod
    def from_string(s: str) -> Tuple[TargetEntry, int]:
        """
        Parses the POFS discriminant, then delegates to the appropriate 
        sub-component IOService, tracking the cumulative parsed length.
        """
        s_stripped = s.lstrip()
        spaces_skipped = len(s) - len(s_stripped)
        
        tokens = s_stripped.split(None, 1)
        if not tokens:
            return TargetEntry(pofs=PartOfSpeechType.X), len(s)
            
        pofs_str = tokens[0].upper()
        try:
            pofs = PartOfSpeechType[pofs_str]
        except KeyError:
            pofs = PartOfSpeechType.X
            
        pofs_cursor = spaces_skipped + len(tokens[0])
        remainder = s[pofs_cursor:].upper()
        
        kwargs = {"pofs": pofs}
        parsed_len = pofs_cursor

        # Delegate to sub-services based on the variant discriminant
        match pofs:
            case PartOfSpeechType.N:
                sub_entry, sub_len = NounEntryIOService.get_from_string(remainder)
                kwargs["n"] = sub_entry
                parsed_len += sub_len
            case PartOfSpeechType.PRON:
                sub_entry, sub_len = PronounEntryIOService.get_from_string(remainder)
                kwargs["pron"] = sub_entry
                parsed_len += sub_len
            case PartOfSpeechType.PACK:
                sub_entry, sub_len = PropackEntryIOService.get_from_string(remainder)
                kwargs["pack"] = sub_entry
                parsed_len += sub_len
            case PartOfSpeechType.ADJ:
                sub_entry, sub_len = AdjectiveEntryIOService.get_from_string(remainder)
                kwargs["adj"] = sub_entry
                parsed_len += sub_len
            case PartOfSpeechType.NUM:
                sub_entry, sub_len = NumeralEntryIOService.get_from_string(remainder)
                kwargs["num"] = sub_entry
                parsed_len += sub_len
            case PartOfSpeechType.ADV:
                sub_entry, sub_len = AdverbEntryIOService.get_from_string(remainder)
                kwargs["adv"] = sub_entry
                parsed_len += sub_len
            case PartOfSpeechType.V:
                sub_entry, sub_len = VerbEntryIOService.get_from_string(remainder)
                kwargs["v"] = sub_entry
                parsed_len += sub_len

        return TargetEntry(**kwargs), parsed_len

    @staticmethod
    def to_string(entry: TargetEntry) -> str:
        """
        Serializes the POFS, appends the sub-component serialization,
        and pads the string to the fixed DEFAULT_WIDTH.
        """
        pofs_str = f"{WhitEnumIOService.to_string(PartOfSpeechType,entry.pofs):<{PartOfSpeechType.get_str_width()}}"
        sub_str = ""

        match entry.pofs:
            case PartOfSpeechType.N if entry.n:
                sub_str = NounEntryIOService.put_to_string(entry.n)
            case PartOfSpeechType.PRON if entry.pron:
                sub_str = PronounEntryIOService.put_to_string(entry.pron)
            case PartOfSpeechType.PACK if entry.pack:
                sub_str = PropackEntryIOService.put_to_string(entry.pack)
            case PartOfSpeechType.ADJ if entry.adj:
                sub_str = AdjectiveEntryIOService.put_to_string(entry.adj)
            case PartOfSpeechType.NUM if entry.num:
                sub_str = NumeralEntryIOService.put_to_string(entry.num)
            case PartOfSpeechType.ADV if entry.adv:
                sub_str = AdverbEntryIOService.put_to_string(entry.adv)
            case PartOfSpeechType.V if entry.v:
                sub_str = VerbEntryIOService.put_to_string(entry.v)

        result = f"{pofs_str} {sub_str}" if sub_str else pofs_str
        
        # Pad to the exact Ada column width
        return f"{result:<{TargetEntryIOService.DEFAULT_WIDTH}}"

    @staticmethod
    def from_bytes(b: bytes) -> TargetEntry:
        """
        Extracts a 4-byte discriminant, then passes the remainder
        to the appropriate sub-component binary deserializer.
        """
        pofs_val = struct.unpack('i', b[:4])[0]
        pofs = WhitEnumIOService.from_bytes(PartOfSpeechType, pofs_val)
        
        kwargs = {"pofs": pofs}
        remainder = b[4:]

        match pofs:
            case PartOfSpeechType.N:
                kwargs["n"] = NounEntryIOService.from_bytes(remainder)
            case PartOfSpeechType.PRON:
                kwargs["pron"] = PronounEntryIOService.from_bytes(remainder)
            case PartOfSpeechType.PACK:
                kwargs["pack"] = PropackEntryIOService.from_bytes(remainder)
            case PartOfSpeechType.ADJ:
                kwargs["adj"] = AdjectiveEntryIOService.from_bytes(remainder)
            case PartOfSpeechType.NUM:
                kwargs["num"] = NumeralEntryIOService.from_bytes(remainder)
            case PartOfSpeechType.ADV:
                kwargs["adv"] = AdverbEntryIOService.from_bytes(remainder)
            case PartOfSpeechType.V:
                kwargs["v"] = VerbEntryIOService.from_bytes(remainder)

        return TargetEntry(**kwargs)

    @staticmethod
    def to_bytes(entry: TargetEntry) -> bytes:
        """
        Packs the 4-byte discriminant, then appends the binary 
        payload of the sub-component.
        """
        b = WhitEnumIOService.to_bytes(PartOfSpeechType, entry.pofs)

        match entry.pofs:
            case PartOfSpeechType.N if entry.n:
                b += NounEntryIOService.to_bytes(entry.n)
            case PartOfSpeechType.PRON if entry.pron:
                b += PronounEntryIOService.to_bytes(entry.pron)
            case PartOfSpeechType.PACK if entry.pack:
                b += PropackEntryIOService.to_bytes(entry.pack)
            case PartOfSpeechType.ADJ if entry.adj:
                b += AdjectiveEntryIOService.to_bytes(entry.adj)
            case PartOfSpeechType.NUM if entry.num:
                b += NumeralEntryIOService.to_bytes(entry.num)
            case PartOfSpeechType.ADV if entry.adv:
                b += AdverbEntryIOService.to_bytes(entry.adv)
            case PartOfSpeechType.V if entry.v:
                b += VerbEntryIOService.to_bytes(entry.v)
            
        return b

class TackonEntryIOService:
    DEFAULT_WIDTH: int = TargetEntryIOService.DEFAULT_WIDTH

    @staticmethod
    def from_string(s: str) -> Tuple[TackonEntry, int]:
        target_entry, cursor = TargetEntryIOService.from_string(s)
        return TackonEntry(base=target_entry), cursor

    @staticmethod
    def to_string(entry: TackonEntry) -> str:
        return TargetEntryIOService.to_string(entry.base)

    @staticmethod
    def from_bytes(b: bytes) -> TackonEntry:
        return TackonEntry(base=TargetEntryIOService.from_bytes(b))

    @staticmethod
    def to_bytes(entry: TackonEntry) -> bytes:
        return TargetEntryIOService.to_bytes(entry.base)

class PrefixEntryIOService:
    DEFAULT_WIDTH: int = (PartOfSpeechType.get_str_width()+ 1 + 
                          PartOfSpeechType.get_str_width())

    @staticmethod
    def from_string(s: str) -> Tuple[PrefixEntry, int]:
        tokens = s.split()
        root_pofs = PartOfSpeechType[tokens[0].upper()]
        target_pofs = PartOfSpeechType[tokens[1].upper()]
        
        parsed_len = s.find(tokens[1]) + len(tokens[1])
        return PrefixEntry(root=root_pofs, target=target_pofs), parsed_len

    @staticmethod
    def to_string(entry: PrefixEntry) -> str:
        return f"{entry.root.name} {entry.target.name}"

    @staticmethod
    def from_bytes(b: bytes) -> PrefixEntry:
        root_val, target_val = struct.unpack('ii', b[:8])
        return PrefixEntry(root=PartOfSpeechType(root_val), target=PartOfSpeechType(target_val))

    @staticmethod
    def to_bytes(entry: PrefixEntry) -> bytes:
        return struct.pack('ii', entry.root.value, entry.target.value)

class SuffixEntryIOService:
    DEFAULT_WIDTH: int = (PartOfSpeechType.get_str_width()+ 1 + 2 + 1 +
                          TargetEntryIOService.DEFAULT_WIDTH + 1 + 2)

    @staticmethod
    def from_string(s: str) -> Tuple[SuffixEntry, int]:
        tokens = s.split()
        root_pofs = PartOfSpeechType[tokens.pop(0).upper()]
        root_key = int(tokens.pop(0))
        target_key = int(tokens.pop(-1))
        
        target_str = " ".join(tokens)
        target_entry, _ = TargetEntryIOService.from_string(target_str)
        
        return SuffixEntry(
            root=root_pofs, root_key=root_key,
            target=target_entry, target_key=target_key
        ), len(s)

    @staticmethod
    def to_string(entry: SuffixEntry) -> str:
        return f"{entry.root.name} {entry.root_key} {TargetEntryIOService.to_string(entry.target)} {entry.target_key}"

    @staticmethod
    def from_bytes(b: bytes) -> SuffixEntry:
        root_val, root_key = struct.unpack('ii', b[:8])
        target_entry = TargetEntryIOService.from_bytes(b[8:-4])
        target_key = struct.unpack('i', b[-4:])[0]
        return SuffixEntry(root=PartOfSpeechType(root_val), root_key=root_key, target=target_entry, target_key=target_key)

    @staticmethod
    def to_bytes(entry: SuffixEntry) -> bytes:
        b = struct.pack('ii', entry.root.value, entry.root_key)
        b += TargetEntryIOService.to_bytes(entry.target)
        b += struct.pack('i', entry.target_key)
        return b

# --- Addons Package Implementation ---

class AddonsPackage:
    def __init__(self):
        #  --  To simulate a DICT_IO file, as used previously
        self.tackons: List[TackonItem] = [TackonItem() for _ in range(20)]
        self.packons: List[TackonItem] = [TackonItem() for _ in range(25)]
        self.tickons: List[PrefixItem] = [PrefixItem() for _ in range(10)]
        self.prefixes: List[PrefixItem] = [PrefixItem() for _ in range(130)]
        self.suffixes: List[SuffixItem] = [SuffixItem() for _ in range(185)]
        self.means: List[MeaningType] = [NullMeaningType for _ in range(370)]
        
        self.num_tickons: int = 0
        self.num_tackons: int = 0
        self.num_packons: int = 0
        self.num_prefixes: int = 0
        self.num_suffixes: int = 0

    @staticmethod
    def equ(s1: str, s2: str) -> bool:
        if len(s1) != len(s2):
            return False
        for c1, c2 in zip(s1.lower(), s2.lower()):
            if c2 in ('u', 'v'):
                if c1 not in ('u', 'v'): return False
            elif c1 != c2:
                return False
        return True

    @staticmethod
    def extract_fix(source: str) -> Tuple[FixType, str]:
        """Strict logic parity: Manual string cursor loops mimicking Ada."""
        st = source.strip()
        l = len(st)
        
        if l == 0:
            return NullFixType, " "

        j = 0
        for i in range(l):
            j = i
            if i < l - 1 and st[i + 1] == ' ':
                break
                
        fix_part = StringsPackage.head(st[:j+1], MaxFixSize)
        
        connect = " "
        #  --  there is no CONNECT CHARACTER
        if j + 1 < l:
            for i in range(j + 1, l):
                if st[i] != ' ':
                    connect = st[i]
                    break
                    
        return fix_part, connect

    def subtract_tackon(self, word: str, item: TackonItem) -> str:
        from ..latin_utils.latin_utils_all_config import dev_params
        wd = StringsPackage.trim(word)
        tk = StringsPackage.trim(item.tack)
        z = len(tk)
        
        if dev_params.get_mdev_flag(MdevType.Use_Tackons) and len(wd) > z and self.equ(wd[-z:], tk):
            return wd[:-z]
        return word

    def subtract_prefix(self, word: str, item: PrefixItem) -> StemType:
        wd = StringsPackage.trim(word)
        fx = StringsPackage.trim(item.fix)
        z = len(fx)
        
        if (dev_params.get_mdev_flag(MdevType.Use_Prefixes) and 
            item != PrefixItem() and 
            len(wd) > z and 
            self.equ(wd[:z], fx) and 
            (item.connect == ' ' or (len(wd) > z and wd[z] == item.connect))):
            
            return StringsPackage.head(wd[z:], MAX_STEM_SIZE)
        return StringsPackage.head(wd, MAX_STEM_SIZE)

    def subtract_suffix(self, word: str, item: SuffixItem) -> StemType:
        from ..latin_utils.latin_utils_all_config import dev_params
        wd = StringsPackage.trim(word)
        fx = StringsPackage.trim(item.fix)
        z = len(fx)
        
        if (dev_params.get_mdev_flag(MdevType.Use_Prefixes) and 
            item != SuffixItem() and 
            len(wd) > z and 
            self.equ(wd[-z:], fx) and 
            (item.connect == ' ' or (len(wd) > z and wd[-(z+1)] == item.connect))):
            
            return StringsPackage.head(wd[:-z], MAX_STEM_SIZE)
        return StringsPackage.head(wd, MAX_STEM_SIZE)

    def add_prefix(self, stem: StemType, item: PrefixItem) -> StemType:
        from ..latin_utils.latin_utils_all_config import dev_params
        if dev_params.get_mdev_flag(MdevType.Use_Prefixes):
            combined = StringsPackage.trim(item.fix) + stem
            return StringsPackage.head(combined, MAX_STEM_SIZE)
        return stem

    def add_suffix(self, stem: StemType, item: SuffixItem) -> StemType:
        from ..latin_utils.latin_utils_all_config import dev_params
        if dev_params.get_mdev_flag(MdevType.Use_Prefixes):
            combined = StringsPackage.trim(stem) + item.fix
            return StringsPackage.head(combined, MAX_STEM_SIZE)
        return stem

    def load_addons(self, file_path: Path) -> None:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                lines = f.readlines()
        except FileNotFoundError:
            print(f"No ADDONS file: {file_path}")
            return
        except IOError as e:
            logger.error(f"Exception in LOAD_ADDONS: {e}")
            traceback.print_exc()
            return

        def get_non_comment_lines():
            for line in lines:
                s = line.strip()
                if s and not s.startswith("--"):
                    yield s

        line_iter = get_non_comment_lines()
        m_index = 1

        #  --  FIXME this code looks like it's duplicated somewhere else
        while True:
            try:
                line1 = next(line_iter)
            except StopIteration:
                break

            try:
                # Mimics Get (S(1..Last), Pofs, L) structure by isolating parsing cursor
                parts = line1.split(None, 1)
                pofs_str = parts[0].upper()
                remainder = parts[1] if len(parts) > 1 else ""
                
                try:
                    pofs = PartOfSpeechType[pofs_str]
                except KeyError:
                    print(f"Bad ADDON    !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!\n{line1}")
                    break

                if pofs == PartOfSpeechType.TACKON:
                    ts = StringsPackage.head(remainder.strip(), MAX_STEM_SIZE)
                    
                    line2 = next(line_iter)
                    tn, _ = TackonEntryIOService.from_string(line2)
                    
                    line3 = next(line_iter)
                    mean = StringsPackage.head(line3, MAX_MEANING_SIZE)

                    is_packon = False
                    if tn.base.pofs == PartOfSpeechType.PACK and tn.base.pack is not None:
                        if tn.base.pack.declension.which in (1, 2) and mean.startswith("PACKON w/"):
                            is_packon = True

                    if is_packon:
                        self.num_packons += 1
                        idx = self.num_packons - 1
                        self.packons[idx] = TackonItem(pofs=pofs, tack=ts, entr=tn, mnpc=m_index)
                    else:
                        self.num_tackons += 1
                        idx = self.num_tackons - 1
                        self.tackons[idx] = TackonItem(pofs=pofs, tack=ts, entr=tn, mnpc=m_index)
                    
                    self.means[m_index] = mean
                    m_index += 1

                elif pofs == PartOfSpeechType.PREFIX:
                    fix, connect = self.extract_fix(remainder)
                    
                    line2 = next(line_iter)
                    pm_entr, _ = PrefixEntryIOService.from_string(line2)
                    
                    line3 = next(line_iter)
                    mean = StringsPackage.head(line3, MAX_MEANING_SIZE)

                    if pm_entr.root == PartOfSpeechType.PACK:
                        self.num_tickons += 1
                        idx = self.num_tickons - 1
                        self.tickons[idx] = PrefixItem(pofs=pofs, fix=fix, connect=connect, entr=pm_entr, mnpc=m_index)
                    else:
                        self.num_prefixes += 1
                        idx = self.num_prefixes - 1
                        self.prefixes[idx] = PrefixItem(pofs=pofs, fix=fix, connect=connect, entr=pm_entr, mnpc=m_index)
                    
                    self.means[m_index] = mean
                    m_index += 1

                elif pofs == PartOfSpeechType.SUFFIX:
                    self.num_suffixes += 1
                    idx = self.num_suffixes - 1
                    
                    fix, connect = self.extract_fix(remainder)
                    
                    line2 = next(line_iter)
                    suf_entr, _ = SuffixEntryIOService.from_string(line2)
                    
                    line3 = next(line_iter)
                    mean = StringsPackage.head(line3, MAX_MEANING_SIZE)

                    self.suffixes[idx] = SuffixItem(pofs=pofs, fix=fix, connect=connect, entr=suf_entr, mnpc=m_index)
                    self.means[m_index] = mean
                    m_index += 1

                else:
                    print(f"Bad ADDON    !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!\n{line1}")
                    break

            except Exception as e:
                print(f"Data_Error: No further ADDONS read. Exception: {e}\nLast line: {line1}")
                traceback.print_exc()
                break

        #  --  Loaded correctly
        print(f"ADDONS loading: {self.num_tackons}+{self.num_packons} TACKONS "
              f"{self.num_tickons}+{self.num_prefixes} PREFIXES "
              f"{self.num_suffixes} SUFFIXES")
