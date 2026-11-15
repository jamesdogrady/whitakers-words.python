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
import struct
from enum import IntEnum
from pathlib import Path
from typing import Dict, Final, List, Tuple
import logging
import traceback
logger = logging.getLogger(__name__)

from pydantic import BaseModel, ConfigDict, Field

# --- Dependencies (Simulated from Latin_Utils and Support_Utils) ---
from ..dictionary_package import PartEntry, PartEntryIOService
from ..inflections_package import (
    ComparisonType,
    NumeralSortType,
    PartOfSpeechType,
    StemKeyType,
    StemType,
    StemTypeIOService,
)
from ..latin_utils import config
from ..latin_utils import PrefaceService as Preface
from whitakers_package.dictionary_package import DictionaryKind


class DictionaryStem(BaseModel):
    """Represents a stem entry in the binary stem file."""

    model_config = ConfigDict(validate_assignment=True)

    stem: StemType = Field(default="")
    part: PartEntry = Field(default_factory=PartEntry)
    key: StemKeyType = 0
    mnpc: int = 0
    def __str__(self)->str :
        return DictionaryStemIOService.to_string(self)


class DictionaryStemIOService:
    _DICT_STEM_FORMAT: Final[str] = "<18sIii"
    _DICT_STEM_SIZE: Final[int] = struct.calcsize(_DICT_STEM_FORMAT)
    DICT_STEM_BINARY_WIDTH: Final[int] = 44

    @staticmethod
    def to_string(item: DictionaryStem) -> str:
        stem_str = StemTypeIOService.put_to_string(item.stem)
        part_str = PartEntryIOService.put_to_string(item.part)
        key_str = str(item.key)
        mnpc_str = str(item.mnpc)
        return f"{stem_str} {part_str} {key_str} {mnpc_str}"

    @staticmethod
    def from_string(source: str) -> DictionaryStem:
        stem,last = StemTypeIOService.get_from_string(source)
        index  = last
        part,last  = PartEntryIOService.get_from_string(source[index:])
        parts = source[(last+index):].strip().split()
        key = int(parts[0])
        mnpc = int(parts[1])
        return DictionaryStem(stem=stem, part=part, key=key, mnpc=mnpc)

    @staticmethod
    def to_bytes(item: DictionaryStem) -> bytes:
        stem_bytes = StemTypeIOService.to_bytes(item.stem)
        part_bytes = PartEntryIOService.to_bytes(item.part)
        val_bytes = struct.pack("<ii", item.key, item.mnpc)
        return stem_bytes + part_bytes + val_bytes

    @staticmethod
    def from_bytes(data: bytes) -> Tuple[DictionaryStem,int]:
        stem,c  = StemTypeIOService.from_bytes(data)
        part,last  = PartEntryIOService.from_bytes(data[c:])
        key_val, mnpc_val = struct.unpack("<ii", data[(last+c):])
        return DictionaryStem(stem=stem, part=part, key=key_val, mnpc=mnpc_val), DictionaryStemIOService.DICT_STEM_BINARY_WIDTH


#class DictionaryFileKind(IntEnum):
    #GENERAL = 0
    #SPECIAL = 1
    #LOCAL = 2


dictionary_file_types = [ DictionaryKind.General,DictionaryKind.Special,DictionaryKind.Local]


class WordSupportPackage:
    """Handles word metadata parsing and indexed dictionary lookup management."""

    def __init__(self):
        self.followed_by_period: bool = False
        self.capitalized: bool = False
        self.all_caps: bool = False

        self.bdl: List[DictionaryStem] = [DictionaryStem() for _ in range(101)]
        self.bdl_last: int = 0

        self.bblf: Dict[Tuple[str, str, DictionaryKind], int] = {}
        self.bbll: Dict[Tuple[str, str, DictionaryKind], int] = {}
        self.bdlf: Dict[Tuple[str, str, DictionaryKind], int] = {}
        self.bdll: Dict[Tuple[str, str, DictionaryKind], int] = {}
        self.ddlf: Dict[Tuple[str, str, DictionaryKind], int] = {}
        self.ddll: Dict[Tuple[str, str, DictionaryKind], int] = {}

    @staticmethod
    def len(s: str) -> int:
        return len(s.strip())

    @staticmethod
    def eff_part(part: PartOfSpeechType) -> PartOfSpeechType:
        if part in (PartOfSpeechType.VPAR, PartOfSpeechType.SUPINE):
            return PartOfSpeechType.V
        return part

    @staticmethod
    def adj_comp_from_key(key: StemKeyType) -> ComparisonType:
        if key in (0, 1, 2):
            return ComparisonType.Pos
        elif key == 3:
            return ComparisonType.Comp
        elif key == 4:
            return ComparisonType.Super
        else:
            return ComparisonType.X

    @staticmethod
    def adv_comp_from_key(key: StemKeyType) -> ComparisonType:
        if key == 1:
            return ComparisonType.Pos
        elif key == 2:
            return ComparisonType.Comp
        elif key == 3:
            return ComparisonType.Super
        else:
            return ComparisonType.X

    @staticmethod
    def num_sort_from_key(key: StemKeyType) -> NumeralSortType:
        if key == 1:
            logger.parse("num_sort_from_key returns %s", NumeralSortType.Card)
            return NumeralSortType.Card
        elif key == 2:
            logger.parse("num_sort_from_key returns %s", NumeralSortType.Ord)
            return NumeralSortType.Ord
        elif key == 3:
            logger.parse("num_sort_from_key %s", NumeralSortType.Dist)
            return NumeralSortType.Dist
        elif key == 4:
            return NumeralSortType.Adverb
        else:
            return NumeralSortType.X

    def first_index(
        self,
        input_word: str,
        d_k: DictionaryKind = DictionaryKind.General,
    ) -> int:
        wd = input_word.strip()
        if not wd:
            return 0
        if d_k == DictionaryKind.Local:
            return self.ddlf.get((wd[0], "a", d_k), 0)
        elif len(wd) < 2:
            return 0
        else:
            return self.ddlf.get((wd[0], wd[1], d_k), 0)

    def last_index(
        self,
        input_word: str,
        d_k: DictionaryKind = DictionaryKind.General,
    ) -> int:
        wd = input_word.strip()
        if not wd:
            return 0
        if d_k == DictionaryKind.Local:
            return self.ddll.get((wd[0], "a", d_k), 0)
        elif len(wd) < 2:
            return 0
        else:
            return self.ddll.get((wd[0], wd[1], d_k), 0)

    def load_indices_from_indx_file(self, d_k: DictionaryKind) -> None:
        ext_map = {
            DictionaryKind.General: "GEN",
            DictionaryKind.Special: "SPE",
            DictionaryKind.Local: "LOC",
        }
        ext = ext_map.get(d_k, "GEN")
        file_path = config.path(f"INDXFILE.{ext}")

        Preface.put_line(f"{d_k.name} Dictionary loading")

        number_of_blank_stems = 0
        number_of_non_blank_stems = 0

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                lines = [line.rstrip("\r\n") for line in f if line.strip()]

            if not lines:
                return

            line_idx = 0
            if d_k == DictionaryKind.General:
                s = lines[line_idx]
                line_idx += 1
                ch1, ch2 = s[0], s[1]

                rest = s[3:]
                tokens = rest.split()
                m = int(tokens[0])
                n = int(tokens[1])

                self.bblf[(ch1, ch2, d_k)] = m
                self.bbll[(ch1, ch2, d_k)] = n
                number_of_blank_stems = max(number_of_blank_stems, n)

            while line_idx < len(lines):
                s = lines[line_idx]
                line_idx += 1
                if not s:
                    break

                ch1 = s[0]
                ch2 = s[1] if len(s) > 1 else " "
                rest = s[3:] if len(s) > 3 else ""
                tokens = rest.split()
                if len(tokens) < 2:
                    continue

                m = int(tokens[0])
                n = int(tokens[1])

                if ch2 == " ":
                    self.bdlf[(ch1, ch2, d_k)] = m
                    self.bdll[(ch1, ch2, d_k)] = n

                    number_of_blank_stems = max(number_of_blank_stems, n)
                else:
                    self.ddlf[(ch1, ch2, d_k)] = m
                    self.ddll[(ch1, ch2, d_k)] = n
                    number_of_non_blank_stems = max(
                        number_of_non_blank_stems, n
                    )

            Preface.set_col(33)
            Preface.put_line("--  ")
            if not getattr(config, "suppress_preface", False):
                Preface.put_line(f"{number_of_non_blank_stems:6d}")
            Preface.put_line(" stems")
            Preface.set_col(55)
            Preface.put_line("--  Loaded correctly")

        except FileNotFoundError:
            Preface.put_line(f"INDXFILE for {d_k.name} not found.")

    def load_bdl_from_disk(self) -> None:
        k = 0
        record_size = DictionaryStemIOService.DICT_STEM_BINARY_WIDTH

        # 1. Load blank stems from General dictionary
        d_k_gen = DictionaryKind.General
        gen_path = config.path("STEMFILE.GEN")
        logger.info("load_bld_from_disk:  Reading %s",gen_path)

        if Path(gen_path).exists():
            index_first = self.bblf.get((" ", " ", d_k_gen), 0)
            index_last = self.bbll.get((" ", " ", d_k_gen), 0)

            if index_first > 0 and index_last >= index_first:
                try:
                    with open(gen_path, "rb") as f:
                        for j in range(index_first, index_last + 1):
                            f.seek((j - 1) * record_size)
                            raw_bytes = f.read(record_size)
                            if len(raw_bytes) == record_size:
                                ds,_ = DictionaryStemIOService.from_bytes(
                                    raw_bytes
                                )
                                k += 1
                                if k < len(self.bdl):
                                    self.bdl[k] = ds
                                    logger.info("Load_bdl:  %d %s",k,DictionaryStemIOService.to_string(ds))
                except Exception:
                    Preface.put_line(
                        f"LOADING BDL FROM DISK had ERROR on {gen_path}"
                    )
                    Preface.put_line("There will be no blank stems loaded")

        # 2. Load single letter stems ('a' .. 'z') across available dictionary files
        ext_map = {
            DictionaryKind.General: "GEN",
            DictionaryKind.Special: "SPE",
            DictionaryKind.Local: "LOC",
        }

        for d_k in dictionary_file_types:
            if d_k == DictionaryKind.Local:
                break

            stem_path = config.path(f"STEMFILE.{ext_map[d_k]}")
            if not Path(stem_path).exists():
                continue

            try:
                with open(stem_path, "rb") as f:
                    for i in range(ord("a"), ord("z") + 1):
                        char_i = chr(i)
                        index_first = self.bdlf.get((char_i, " ", d_k), 0)
                        index_last = self.bdll.get((char_i, " ", d_k), 0)

                        if index_first > 0 and index_last >= index_first:
                            for j in range(index_first, index_last + 1):
                                f.seek((j - 1) * record_size)
                                raw_bytes = f.read(record_size)
                                if len(raw_bytes) == record_size:
                                    ds,_ = DictionaryStemIOService.from_bytes(
                                        raw_bytes
                                    )
                                    k += 1
                                    if k < len(self.bdl):
                                        self.bdl[k] = ds
                                        logger.info("Load_bdl:  %d %s",k,DictionaryStemIOService.to_string(ds))
            except Exception:
                logger.parse("Exception in load_bld_from_disk")
                traceback.print_exc()
                pass

        self.bdl_last = k
