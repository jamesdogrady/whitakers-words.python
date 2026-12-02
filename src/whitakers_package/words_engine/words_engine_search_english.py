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
from typing import Final, List, Optional, TextIO, Tuple, TYPE_CHECKING
from pydantic import BaseModel, Field, ConfigDict
from pathlib import Path
import logging
import os
logger = logging.getLogger(__name__)

# --- Dependencies (Simulated from Project Context) ---
if TYPE_CHECKING:
    from ..inflections_package import PartOfSpeechType,  GenderType, VerbKindType
    from ..dictionary_package import DictionaryEntry, DictionaryKind
    from ..english_support_package import EwdsRecord

from ..inflections_package import PartOfSpeechType, FrequencyType, AgeType,VerbKindType
from ..inflections_package.latin_utils_inflections_package import WhitEnumIOService
from ..latin_utils import StringsPackage
from .words_engine_english_support_package import EWORD_SIZE, EwdsRecord, NULL_EWDS_RECORD, EnglishSupportService
from .words_context import word_package
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import DictionaryEntryIOService, DictionaryKind
from ..support_utils import dictionary_form
from ..latin_utils.latin_utils_all_config import word_params, dev_params

# --- Exceptions ---

class SearchEnglishError(Exception):
    """Base exception for English search operations."""
    pass

# --- Migration Service ---

class SearchEnglishService:
    """
    Expert migration of Words_Engine.Search_English procedure.
    Performs binary search on English-to-Latin mappings and formats output.
    """

    ONE_SCREEN: Final[int] = 6

    def __init__(self, ewds_file=None):
        self.output_array: List[EwdsRecord] = [NULL_EWDS_RECORD for _ in range(500)]
        self.english_support = EnglishSupportService(ewds_file)
        self.number_of_hits: int = 0
        self.trimmed: bool = False
        self.scroll_line_number: int = 0

    def load_output_array(self, ewds: EwdsRecord, input_pofs: PartOfSpeechType) -> None:
        """Collects hits matching the part-of-speech filter."""
        if ewds.pofs <= input_pofs:
            self.number_of_hits += 1
            if self.number_of_hits <= 500:
                self.output_array[self.number_of_hits - 1] = ewds

    def sort_output_array(self) -> None:
        """
        Implementation of Bubble Sort for hit results.
        Orders by Rank (desc), then Frequency (asc), then Semantic index (asc).
        """
        #  Bubble sort [Ada equivalence]
        relevant_hits = self.output_array[:self.number_of_hits]
        
# --  Order by RANK, FREQ, SEMI
# --                  --PUT_LINE ("HITS    " & INTEGER'IMAGE (HITS));
        # Inner_Loop :    --  Order by RANK, FREQ, SEMI
        # Note: Using Python's sorted() with a key for performance while maintaining logic parity
        relevant_hits.sort(key=lambda x: (-x.rank, x.freq.value, x.semi))
        
        self.output_array[:self.number_of_hits] = relevant_hits

    def dump_output_array(self, output: TextIO) -> None:
        """Formats and displays the search results."""
        # TEXT_IO.PUT_LINE ("DUMP_OUTPUT");
        if self.number_of_hits == 0:
            output.write("No Match\n")
        else:
            self.sort_output_array()

            # TEXT_IO.PUT_LINE ("DUMP_OUTPUT SORTED");

            self.trimmed = False
            if word_params.get_flag("Trim_Output"):
                if self.number_of_hits > self.ONE_SCREEN:
                    number_to_show = self.ONE_SCREEN
                    self.trimmed = True
                else:
                    number_to_show = self.number_of_hits
            else:
                number_to_show = self.number_of_hits

            show_rank=False;
            # output which is within the ranks we can show but not in the first N.
            # this output can be valid as well for comparision.
            if "WORDS_TEST" in os.environ and os.environ['WORDS_TEST'] == "YES" :
                show_rank=True
            more_to_show=True;
            i=0;
            last_ranks = None;
            while ( more_to_show ) :
                output.write("\n")
                
                # Do_Pause :
                # Paging logic parity (Note: In a true Python CLI, this would interact with a pager)

                ewds = self.output_array[i]
                try:
                    # Read Latin entry corresponding to English word mapping
                    de = word_package.read_dictionary_entry(DictionaryKind.General, ewds.n)
                except Exception:
# --         --  If N not in DICT_FILE
                    continue  #  If N not in DICT_FILE

                # Display Dictionary Form
                output.write(f"{dictionary_form(de)}")
                output.write("   ")

                # POS Specific Metadata Formatting
                if de.part.pofs == PartOfSpeechType.N:
                    output.write("  ")
                    output.write(f"{de.part.n.declension.to_string()}")
                    output.write(f"  {de.part.n.gender.name}  ")
                if de.part.pofs == PartOfSpeechType.V:
                    output.write("  ")
                    output.write(f"{de.part.v.con.to_string()}")
                if de.part.pofs == PartOfSpeechType.V and de.part.v.kind.value >= 3: # Equivalent to Gen..Perfdef
                    kind_str = WhitEnumIOService.to_string(VerbKindType, de.part.v.kind)
                    output.write(f"  {kind_str}  ")

                # technical metadata brackets
                if dev_params.state.words_mdev.get("Show_Dictionary_Codes", False):
# --               -- FIXME: Why noy Translation_Record_IO.Put ?
                    # FIXME: Why noy Translation_Record_IO.Put ?
                    age_code = WhitEnumIOService.to_string(AgeType, de.tran.age)
                    freq_code = WhitEnumIOService.to_string(FrequencyType, de.tran.freq)
                    output.write(f" [{age_code}{de.tran.area.value}{de.tran.geo.value}{freq_code}{de.tran.source.value}]  ")

                if dev_params.state.words_mdev.get("Show_Dictionary", False):
                    output.write(f"{DictionaryKind.General.name[:3].upper()}>")
                    
                # TEXT_IO.PUT_LINE ("DUMP_OUTPUT SHOW");

                if dev_params.state.words_mdev.get("Show_Dictionary_Line", False):
                    output.write(f"({str(ewds.n).strip()})")

                if show_rank:
                    output.write("RANKS " + str(ewds.rank) + " " + str(ewds.freq) + " " + str(ewds.semi))
                output.write("\n")

                # TEXT_IO.PUT_LINE ("DUMP_OUTPUT MEAN");

                output.write(f"{de.mean.strip()}\n")
                i=i+1
                if  i <number_to_show :
                    continue;
                if not show_rank :
                    more_to_show = False;
                    continue;
                if last_ranks == None :
                    last_ranks = ( ewds.rank, ewds.freq, ewds.semi)
                ewds = self.output_array[i]
                if  last_ranks==  (ewds.rank, ewds.freq, ewds.semi) :
                    continue
                more_to_show = False;

                    

            # TEXT_IO.PUT_LINE ("DUMP_OUTPUT TRIMMED");
            if self.trimmed:
                output.write("*\n")
# --      --  On HITS = 0

    def search_english(self, input_english_word: str, pofs: PartOfSpeechType = PartOfSpeechType.X, output: Optional[TextIO] = None) -> None:
        """
        Main binary search execution loop.
        """
        input_word = StringsPackage.head(input_english_word.lower(), EWORD_SIZE).lower()
        self.number_of_hits = 0
        
# --   --  For the moment
        # D_K : constant Dictionary_Kind := General;    --  For the moment
        file_size = self.english_support.get_file_size()
        
        j1 = 1
        j2 = file_size
        first_try = True
        second_try = True
        j = (j1 + j2) // 2
        
        while True: # Binary_Search : loop
            #   TEXT_IO.PUT_LINE ("J = " & INTEGER'IMAGE (INTEGER (J)));
            
            if (j1 == j2 - 1) or (j1 == j2):
                if first_try:
                    j = j1
                    first_try = False
                elif second_try:
                    j = j2
                    second_try = False
                else:
                    break # exit Binary_Search;

# --      --  Should D_K
            #  Should D_K
            ewds = self.english_support.read_record(j)
            
# --         --  Not LTU, not u=v
            # String comparison (Direct binary search, not Latin-aware)
            if ewds.w.lower() < input_word:  #  Not LTU, not u=v
                j1 = j
                j = (j1 + j2) // 2
            elif ewds.w.lower() > input_word:
                j2 = j
                j = (j1 + j2) // 2
            else:
                # Range scan for multiple hits
                # Backward scan
                for i in range(j, j1 - 1, -1):
# --            --  Reads and advances index!!
                    rec = self.english_support.read_record(i) #  Reads and advances index!!
                    if rec.w.lower() == input_word:
                        self.load_output_array(rec, pofs)
                    else:
                        break
                
                # Forward scan
                for i in range(j + 1, j2 + 1):
                    rec = self.english_support.read_record(i)
                    if rec.w.lower() == input_word:
                        self.load_output_array(rec, pofs)
                    else:
                        break # exit Binary_Search;
                
                break # exit Binary_Search;

        # Render Results 
        import sys
        target_output = output or sys.stdout
        
        try:
            self.dump_output_array(target_output)
        except Exception as e:
            # exception SEARCH NUMBER_OF_HITS
            target_output.write(f"exception SEARCH NUMBER_OF_HITS = {self.number_of_hits}\n")
            raise e
