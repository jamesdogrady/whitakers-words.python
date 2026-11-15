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
from typing import Final, List, Optional, TextIO
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict

# --- Dependencies (Imported from previously migrated modules) ---
from ..inflections_package import  (
    NullStemType,
    MAX_STEM_SIZE,
    DecnRecord,
    PartOfSpeechType,
    ComparisonType,
    FrequencyType,
    NumeralSortType,
    VerbKindType,
    MAX_MEANING_SIZE
)
from ..dictionary_package import (
    DictionaryKind, 
    VerbEntry,
    PartEntry, 
    PartEntryIOService,
)
from ..support_utils import LineStuffService
from ..latin_utils import StringsPackage
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import DictionaryEntry,DictionaryEntryIOService
from ..dictionary_package.latin_utils_dictionary_package_translation_record_io import TranslationRecord,TranslationRecordIOService
from ..inflections_package.latin_utils_inflections_package_stem_type_io import StemTypeIOService
from ..dictionary_package.latin_utils_dictionary_package_part_entry_io import PartEntry,PartEntryIOService

# --- Constants & Offsets ---
START_STEM_1: Final[int] = 0
START_STEM_2: Final[int] = START_STEM_1 + MAX_STEM_SIZE + 1
START_STEM_3: Final[int] = START_STEM_2 + MAX_STEM_SIZE + 1
START_STEM_4: Final[int] = START_STEM_3 + MAX_STEM_SIZE + 1
START_PART: Final[int] = START_STEM_4 + MAX_STEM_SIZE + 1

# Define ZZZ_Stem to match Ada filtering logic
ZZZ_STEM: Final[str] = "zzz".ljust(MAX_STEM_SIZE)

class MakeDictError(Exception):
    """Base exception for MAKEDICT processing errors."""
    pass

class MakeDictService:
    """
    Expert migration of the Ada MAKEDICT procedure to Python 3.12+.
    Converts DICTLINE text files into binary DICTFILE records and STEMLIST text indexes.
    """

    def __init__(self, porting: bool = True):
        self.porting: bool = porting 
        self.dict_file = None
        self.strings_service = StringsPackage()
        self.line_service = LineStuffService()

    def run(self) -> None:
        print("Takes a DICTLINE.D_K and produces a STEMLIST.D_K and DICTFILE.D_K")
        print("This version inserts ESSE when D_K = GEN")
        
        # Simulating Latin_Utils.General.Load_Dictionary
        choice = input("What dictionary to list, GENERAL or SPECIAL (Reply G or S) => ").strip().upper()
        suffix = ""
        if choice.startswith('G'):
            d_k = DictionaryKind.General
            suffix = "GEN"
        elif choice.startswith('S'):
            d_k = DictionaryKind.Special
            suffix = "SPECIAL"
        else:
            print("No such dictionary")
            return

        input_name = "DICTLINE." + suffix
        dict_file_name = "DICTFILE." + suffix
        stem_list_name = "STEMLIST." + suffix

        j: int = 0 

        try:
            if not Path(input_name).exists():
                print(f"File {input_name} not found.")
                return

            with open(input_name, "r", encoding="utf-8") as input_file:
                with open(dict_file_name, "wb") as dict_file:
                    
                    stem_list: Optional[TextIO] = None
                    if not self.porting:
                        stem_list = open(stem_list_name, "w", encoding="utf-8")

                    for line in input_file:
                        if not self.strings_service.trim(line):
                            continue

                        j += 1
                        try:
                            entry = self._parse_line(line)
                            
                            dict_file.write(DictionaryEntryIOService.to_bytes(entry))

                            if stem_list:
                                self._write_to_stem_list(stem_list, entry, j)

                        except Exception as e:
                            print(f"Exception at record {j}: {e}")
                            print(f"Line content: {line.strip()}")

                    if d_k == DictionaryKind.General:
                        j += 1
                        esse_entry = self._create_esse_entry()
                        dict_file.write(DictionaryEntryIOService.to_bytes(esse_entry))
                        if stem_list and not self.porting:
                            # Load ESSE into stemlist explicitly as per Ada source
                            part_str = PartEntryIOService.put_to_string(esse_entry.part)
                            for i in range(1, 5):
                                self._write_stem_line(
                                    stem_list, 
                                    StemTypeIOService.put_to_string(esse_entry.stems[i-1]), 
                                    part_str, 
                                    i, 
                                    j
                                )

                    if stem_list:
                        stem_list.close()

            print(f"Finished processing {j} records.")

        except Exception as e:
            raise MakeDictError(f"MAKEDICT failed: {e}")

    def _parse_line(self, line: str) -> DictionaryEntry:
        """Parses a fixed-width DICTLINE into a DictionaryEntry."""
        stem1, _ = StemTypeIOService.get_from_string(line[START_STEM_1 : START_STEM_1 + MAX_STEM_SIZE])
        stem2, _ = StemTypeIOService.get_from_string(line[START_STEM_2 : START_STEM_2 + MAX_STEM_SIZE])
        stem3, _ = StemTypeIOService.get_from_string(line[START_STEM_3 : START_STEM_3 + MAX_STEM_SIZE])
        stem4, _ = StemTypeIOService.get_from_string(line[START_STEM_4 : START_STEM_4 + MAX_STEM_SIZE])
        stems = [stem1, stem2, stem3, stem4]

        part, part_len = PartEntryIOService.get_from_string(line[START_PART:])
        cursor = START_PART + part_len

        tran, tran_len = TranslationRecordIOService.get_from_string(line[cursor:])
        cursor += tran_len

        # Replicates Ada's S(L + 2 .. Last) skipping spacer character
        #--  L+2 skips over the SPACER, required because this is
        #--  STRING, not ENUM

        cursor += 1 
        meaning = line[cursor:].strip()[:MAX_MEANING_SIZE]

        return DictionaryEntry(stems=stems, part=part, tran=tran, mean=meaning)

    def _create_esse_entry(self) -> DictionaryEntry:
        """Manually constructs the ESSE entry for the GENERAL dictionary."""
        stem1, _ = StemTypeIOService.get_from_string("s".ljust(MAX_STEM_SIZE))
        stem2, _ = StemTypeIOService.get_from_string(" ".ljust(MAX_STEM_SIZE))
        stem3, _ = StemTypeIOService.get_from_string("fu".ljust(MAX_STEM_SIZE))
        stem4, _ = StemTypeIOService.get_from_string("fut".ljust(MAX_STEM_SIZE))
        return DictionaryEntry(
            stems=[stem1, stem2, stem3, stem4],
            part=PartEntry(Pofs=PartOfSpeechType.V, v=VerbEntry(con=DecnRecord(which=5, var=1), kind=VerbKindType.To_Be)),
            tran=TranslationRecord(freq=FrequencyType.A),
            mean="be; exist; (also used to form verb perfect passive tenses) with NOM PERF PPL"
        )

    def _write_stem_line(self, f: TextIO, stem_str: str, part_str: str, stem_idx: int, rec_idx: int) -> None:
        """
        Helper to enforce strict column alignments.
        Replicates Ada's: Set_Col(45); Put(stem_idx, 2); Put(' '); Set_Col(50); Put(rec_idx, 6)
        """
        # Ada 1-based index col 45 means pad left side to 44 chars
        left_segment = f"{stem_str} {part_str} ".ljust(44)
        
        # Ada 1-based index col 50 means pad to 49 chars before writing record index
        middle_segment = f"{left_segment}{stem_idx:>2} ".ljust(49)
        
        line = f"{middle_segment}{rec_idx:>6}\n"
        f.write(line)

    def _is_valid_stem(self, stem_val: str) -> bool:
        """Mirrors Ada checks for Null_Stem_Type and ZZZ_Stem."""
        stem_str = StemTypeIOService.put_to_string(stem_val)
        return bool(stem_str.strip()) and stem_str != NullStemType and stem_str != ZZZ_STEM

    def _write_to_stem_list(self, f: TextIO, de: DictionaryEntry, index: int) -> None:
        """Writes valid stems to the STEMLIST index file."""
        pofs = de.part.pofs
        part_str = PartEntryIOService.put_to_string(de.part)
        stems = de.stems
        stems_str = [StemTypeIOService.put_to_string(s) for s in stems]

        if pofs == PartOfSpeechType.N and stems[0] == stems[1] and self._is_valid_stem(stems[0]):
            self._write_stem_line(f, stems_str[0], part_str, 0, index)
            
        elif pofs == PartOfSpeechType.ADJ and stems[0] == stems[1] and self._is_valid_stem(stems[0]):
            self._write_stem_line(f, stems_str[0], part_str, 0, index)
            if self._is_valid_stem(stems[2]):
                self._write_stem_line(f, stems_str[2], part_str, 3, index)
            if self._is_valid_stem(stems[3]):
                self._write_stem_line(f, stems_str[3], part_str, 4, index)
                
        elif pofs == PartOfSpeechType.ADJ and hasattr(de.part, 'adj') and de.part.adj.comparison == ComparisonType.Comp:
            self._write_stem_line(f, stems_str[0], part_str, 3, index)
            
        elif pofs == PartOfSpeechType.ADJ and hasattr(de.part, 'adj') and de.part.adj.comparison == ComparisonType.Super:
            self._write_stem_line(f, stems_str[0], part_str, 4, index)
            
        elif pofs == PartOfSpeechType.ADV and hasattr(de.part, 'adv') and de.part.adv.comparison == ComparisonType.Comp:
            self._write_stem_line(f, stems_str[0], part_str, 2, index)
            
        elif pofs == PartOfSpeechType.ADV and hasattr(de.part, 'adv') and de.part.adv.comparison == ComparisonType.Super:
            self._write_stem_line(f, stems_str[0], part_str, 3, index)
            
        elif pofs == PartOfSpeechType.V and stems[0] == stems[1] and self._is_valid_stem(stems[0]):
            self._write_stem_line(f, stems_str[0], part_str, 0, index)
            if self._is_valid_stem(stems[2]):
                self._write_stem_line(f, stems_str[2], part_str, 3, index)
            if self._is_valid_stem(stems[3]):
                self._write_stem_line(f, stems_str[3], part_str, 4, index)
                
        elif pofs == PartOfSpeechType.NUM and hasattr(de.part, 'num') and de.part.num.sort == NumeralSortType.Card:
            self._write_stem_line(f, stems_str[0], part_str, 1, index)
            
        elif pofs == PartOfSpeechType.NUM and hasattr(de.part, 'num') and de.part.num.sort == NumeralSortType.Ord:
            self._write_stem_line(f, stems_str[0], part_str, 2, index)
            
        elif pofs == PartOfSpeechType.NUM and hasattr(de.part, 'num') and de.part.num.sort == NumeralSortType.Dist:
            self._write_stem_line(f, stems_str[0], part_str, 3, index)
            
        elif pofs == PartOfSpeechType.NUM and hasattr(de.part, 'num') and de.part.num.sort == NumeralSortType.Adverb:
            self._write_stem_line(f, stems_str[0], part_str, 4, index)
            
        else:
            for i, stem_val in enumerate(stems, start=1):
                if self._is_valid_stem(stem_val):
                    self._write_stem_line(f, stems_str[i-1], part_str, i, index)
