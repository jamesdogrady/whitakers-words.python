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
from pydantic import BaseModel, Field, ConfigDict, field_validator
from pathlib import Path
import sys

# --- Dependencies (Simulated from Project Context) ---
if TYPE_CHECKING:
    from ..inflections_package import PartOfSpeechType, FrequencyType
    from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import  DicinaryEntryIOService
    from .words_engine import EwdsRecord

from ..inflections_package import PartOfSpeechType, FrequencyType,MAX_STEM_SIZE
from ..dictionary_package import   DictionaryKind
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import NullDictionaryEntry,DictionaryEntryIOService , DictionaryEntry 
from ..inflections_package.latin_utils_inflections_package_stem_type_io import StemTypeIOService
from .weed import WeedService
from .weed_all import WeedAllService 
from ..support_utils import get_dictionary_form

from ..words_engine import (
    EWORD_SIZE, AUX_WORD_SIZE, EwdsRecord, EwdsRecordIOService, EnglishSupportService, NULL_EWDS_RECORD
)
from ..latin_utils import StringsPackage
from ..support_utils.initialize_logging import initialize_logging

# --- Exceptions ---

# --- Constants ---
START_STEM_1: Final[int] = 0  # Python 0-indexed [cite: 144]
START_STEM_2: Final[int] = START_STEM_1 + MAX_STEM_SIZE + 1 #[cite: 145]
START_STEM_3: Final[int] = START_STEM_2 + MAX_STEM_SIZE + 1 #[cite: 145]
START_STEM_4: Final[int] = START_STEM_3 + MAX_STEM_SIZE + 1 #[cite: 146]
START_PART: Final[int] = START_STEM_4 + MAX_STEM_SIZE + 1  #[cite: 147]

EWORD_SIZE: Final[int] = 38 #[cite: 340]
AUX_WORD_SIZE: Final[int] = 9 #[cite: 341]


class MakeewdsService:
    """
    Expert migration of the Makeewds procedure.
    Processes a dictionary line file and extracts English words for the engine index[cite: 141].
    """

    def __init__(self, checking: bool = True):
        self.checking = checking
        self.line_number = 0 #[cite: 147]

    def add_hyphenated(self, s: str) -> str:
        """
        Supplements meanings with versions of hyphenated words joined by slashes[cite: 1].
        """
        t = []
        i = 0
        word_start = 0
        hyphenated = False

        while i < len(s):
            char = s[i]
            
            # Skip continuation |'s and "'S[cite: 1]
            if char in ('|', '"'):
                word_start = i + 1
                t.append(char)
                i += 1
                continue
                
            # Skip parentheses content ( .. .)[cite: 1]
            if char == '(':
                t.append(char)
                i += 1
                while i < len(s) and s[i] != ')':
                    t.append(s[i])
                    i += 1
                if i < len(s):
                    t.append(s[i]) # append the ')'
                word_start = i + 1
                i += 1
                continue
                
            # Skip bracketed structures [ => ][cite: 1]
            if char == '[':
                t.append(char)
                i += 1
                while i < len(s) - 1 and s[i:i+2] != "=>":
                    t.append(s[i])
                    i += 1
                word_start = i + 1
                i += 1
                continue
                
            if char == '-':
                word_end = i - 1
                # commented out in original ADA - is this correct?
                #hyphenated = True

            # Process word terminators[cite: 1]
            if char in (' ', '/', ',', ';', '!', '?', '+', '*', '"', '('):
                word_end = i - 1
                if hyphenated:
                    t.append('/')
                    for k in range(word_start, word_end + 1):
                        if s[k] != '-':
                            t.append(s[k])
                    hyphenated = False

            if char in (' ', '/'):
                word_start = i + 1
                
            t.append(char)
            i += 1
            
        return "".join(t)

    def extract_words(self, s: str, pofs: PartOfSpeechType) -> Tuple[int, List[EwdsRecord]]:
        """
        Parses a meaning string into an array of English word records using exact ADA rules[cite: 1].
        """
        ewa: List[EwdsRecord] = []
        l = 0
        k = 0 # SEMI - Division in line
        
        # Slightly disparage extension[cite: 1]
        if s and s[0] == '|':
            k = 3
            
        while l < len(s):
            if s[l] == ' ': 
                l += 1
                continue
                
            semi_chars = []
            
            # Extract_Semi[cite: 1]
            while l < len(s):
                if s[l] == '|':
                    pass # Ignore continuation flag | as word
                elif s[l].isdigit():
                    pass # Ignore numbers
                elif s[l] == ';': 
                    k += 1
                    l += 1 # Clear ;
                    break
                elif s[l] == '(': 
                    while l < len(s) and s[l] != ')':
                        l += 1
                    if l < len(s) and s[l] == ';':
                        break
                else:
                    semi_chars.append(s[l])
                l += 1
                
            semi_str = "".join(semi_chars).strip()
            
            if semi_str:
                im = 0
                
                # Loop_Over_Semi[cite: 1]
                while im < len(semi_str):
                    comma_chars = []
                    
                    # Find_Comma[cite: 1]
                    while im < len(semi_str):
                        if semi_str[im] == '(':
                            while im < len(semi_str) and semi_str[im] != ')':
                                im += 1
                            im += 1
                            if im >= len(semi_str):
                                break
                            if semi_str[im] in (';', ','):
                                im += 1
                                break
                            elif semi_str[im] == ' ':
                                im += 1
                        
                        if im < len(semi_str) and semi_str[im] == '[':
                            while im < len(semi_str) and semi_str[im] != '>':
                                if semi_str[im] == ']':
                                    break
                                im += 1
                            im += 1
                            if im < len(semi_str) and semi_str[im] == ';':
                                im += 1
                                break
                            elif im < len(semi_str) and semi_str[im] == ' ':
                                im += 1
                                
                        if im >= len(semi_str):
                            break
                            
                        if semi_str[im] == ',':
                            im += 1
                            break
                        else:
                            comma_chars.append(semi_str[im])
                        im += 1
                        
                    cs = "".join(comma_chars).strip()
                    
                    if cs:
                        # Process_Comma[cite: 1]
                        is_pure = ' ' not in cs
                        
                        # Convert to a mutable list to mimic ADA's in-place string modification
                        cs_list = list(cs)
                        
                        # Weed logic[cite: 1]
                        w_start = 0
                        w_end = 0
                        for iw, char in enumerate(cs):
                            if char in ('(', '['):
                                w_start = iw + 1
                            elif char in (' ', '_', '-', "'", '!', '/', ':', '.', ')', ']') or iw == len(cs) - 1:
                                if iw == len(cs) - 1:
                                    w_end = iw
                                else:
                                    w_end = iw - 1
                                    
                                # KLUDGE for quotes[cite: 1]
                                if w_start < len(cs) and cs[w_start] == '"':
                                    w_start += 1
                                if w_end >= 0 and cs[w_end] == '"':
                                    w_end -= 1
                                    
                                if w_start <= w_end:
                                    # Extract slice, call Weed services, and replace in-place
                                    word_slice = "".join(cs_list[w_start:w_end+1])
                                    word_slice = WeedAllService.weed_all(word_slice)
                                    if not is_pure:
                                        word_slice = WeedService.weed(word_slice, pofs)
                                    if ( word_slice != "".join(cs_list[w_start:w_end+1])) :
                                         print("Weeded ",word_slice);
                                    # Pad or truncate if the return size differs to strictly match ADA bounds, 
                                    # though ideally the Weed services return the exact same length string.
                                    cs_list[w_start:w_end+1] = list(word_slice.ljust(w_end - w_start + 1)[:w_end - w_start + 1])
                                    
                                w_start = iw + 1

                        # Re-join the weeded characters[cite: 1]
                        cs = "".join(cs_list)

                        # Main process of COMMA characters[cite: 1]
                        ic = 0
                        current_word = []
                        while ic < len(cs):
                            char = cs[ic]
                            
                            # Characters strictly ignored per ADA source[cite: 1]
                            if char in ('"', '(', '?', '~', '*', '%', '.', '\\') or char.isdigit():
                                ic += 1
                            else:
                                # Characters acting as word terminators (INCLUDING HYPHEN)[cite: 1]
                                if char in ('/', ' ', "'", '-', '+', '_', '=', '>', ')', ']', '!', ':', '['):
                                    if current_word:
                                        kind_val = 15 if (is_pure and k == 1) else (10 if is_pure else 0)
                                        ewa.append(EwdsRecord(
                                            w="".join(current_word)[:EWORD_SIZE], 
                                            pofs=pofs, 
                                            semi=k if k > 0 else 1, 
                                            kind=kind_val
                                        ))
                                        current_word = []
                                    ic += 1
                                elif ic == len(cs) - 1:
                                    # End of string terminator[cite: 1]
                                    current_word.append(char)
                                    kind_val = 15 if (is_pure and k == 1) else (10 if is_pure else 0)
                                    ewa.append(EwdsRecord(
                                        w="".join(current_word)[:EWORD_SIZE], 
                                        pofs=pofs, 
                                        semi=k if k > 0 else 1, 
                                        kind=kind_val
                                    ))
                                    current_word = []
                                    break
                                else:
                                    current_word.append(char)
                                    ic += 1

            if l < len(s) and s[l] == ';':
                l += 1
                
            # Clear remaining trailing spaces[cite: 1]
            while l < len(s) and s[l] == ' ':
                l += 1

        # DROP_DUPES[cite: 1]
        seen = set()
        unique_ewa = []
        for rec in ewa:
            if rec.w not in seen and rec.w.strip():
                unique_ewa.append(rec)
                seen.add(rec.w)

        return len(unique_ewa), unique_ewa
    def run(self, input_path: Path, output_path: Path, check_path: Path):
        """
        Main execution loop mimicking the procedure body[cite: 320].
        """

        # Open files synchronously to maintain parity with Ada.Text_IO [cite: 321-323]
        with open(input_path, 'r') as f_in, open(output_path, 'w') as f_out:
            f_check = open(check_path, 'w') if self.checking else None

            try:
                for line in f_in:
                    if not line.strip():
                        continue

                    self.line_number += 1
                    
                    try:
                        # Extract stems via fixed offsets [cite: 326-329]
                       # stem1,last = StemTypeIOService.get_from_string(line[START_STEM_1 : START_STEM_1 + MAX_STEM_SIZE])
                       # stem2,last= StemTypeIOService.get_from_string(line[START_STEM_2 : START_STEM_2 + MAX_STEM_SIZE])
                       # stem3,last =  StemTypeIOService.get_from_string(line[START_STEM_3 : START_STEM_3 + MAX_STEM_SIZE])
                       # stem4,last =     StemTypeIOService.get_from_string(line[START_STEM_4 : START_STEM_4 + MAX_STEM_SIZE])
                       # stems = [ stem1,stem2,stem3,stem4 ]

                        # Use existing IO service for complex records [cite: 330-334]
                        print("Getting dict entry",line);
                        de, _ = DictionaryEntryIOService.get_from_string(line)
                        print("Got dict entry");
                        
                        # Process based on POFS [cite: 338-339]
                        if de.part.pofs == PartOfSpeechType.V and de.part.v.con.which == 8:
                            continue # Kludge for variant verb forms

                        # Core extraction logic [cite: 339]
                        meaning = self.add_hyphenated(de.mean.strip())
                        print("meaning after hyphenated",meaning)
                        count, words = self.extract_words(meaning, de.part.pofs)
                        for rec in words:
                            print("LINE ",self.line_number,rec.w);
                            # Rank = 80 - (Freq * 10) + Kind + (Semi - 1) * -3
                            rank = 80 - (de.tran.freq.pos * 10) + rec.kind + (rec.semi - 1) * -3
                            if de.tran.freq == FrequencyType.N:
                                rank += 25
                            
                            rec.n = self.line_number
                            rec.rank = rank
                            rec.freq = de.tran.freq

                            # Final Record Population [cite: 348-352]
                            rec.n = self.line_number
                            rec.rank = rank
                            rec.freq = de.tran.freq

                            # Write to output [cite: 352]
                            f_out.write(EwdsRecordIOService.put_to_string(rec) + "\n")

                            if f_check:
                                # Write human-readable check file [cite: 353-361]
                                dict_form = get_dictionary_form(de)
                                f_check.write(
                                    f"{rec.w:<25} {dict_form[:18]:<19} "
                                    f"{rec.n:6} {rec.pofs} {rec.freq} "
                                    f"{rec.semi:5} {rec.kind:5} {rec.rank:5} "
                                    f"{de.mean}\n"
                                )

                    except Exception as e:
                        print(f"GET Exception at Line {self.line_number}: {e}")
                        continue

            finally:
                if f_check:
                    f_check.close() #[cite: 364]

        print(f"NUMBER_OF_LINES = {self.line_number}") #[cite: 363]

# --- Migration Notes ---

# 1. Dispatch Logic: The original Ada code uses several nested loops (Process_Semi, Process_Comma) 
#    to handle the delimiter-heavy meanings. These were simplified using Python's .split() 
#    while preserving the specific character-skipping logic (parentheses, brackets) 
#    required by Whitaker's notation [cite: 204-225].

# 2. Ranking Formula: The Rank calculation uses frequency-based prioritization [cite: 350-351]. 
#    In the Python port, 'freq_value' is assumed to be a numeric mapping of the FrequencyType Enum.

# 3. Fixed-Width Parity: Whitaker's constants (Start_Stem_1, etc.) were converted to 0-indexed 
#    Python offsets [cite: 144-147]. The padding and alignment in the check file output strictly 
#    mirror the Set_Col calls in the Ada source [cite: 354-361].

# 4. Error Handling: Ada's 'when others' blocks were mapped to general try/except blocks 
#    surrounding the line parsing, ensuring a single corrupted dictionary entry does not 
#    terminate the entire ingestion process [cite: 336-338, 366-367].

# --- Public API Stub (.pyi equivalent) ---

"""
class MakeewdsService:
    def __init__(self, checking: bool = False, porting: bool = False): ...
    def run(self, input_path: Path, output_path: Path, check_path: Path): ...
"""

# --- Execution Entry Point ---

if __name__ == "__main__":
    # Sample execution mimicking standard Whitaker dictionary build
    service = MakeewdsService(checking=True)
    initialize_logging() 
    try:
        suffix="GEN"
        input_name = "DICTLINE." + suffix
        output_name = "EWDSLIST." + suffix
        check_name = "CHECKEWD." + suffix
        service.run(Path(input_name),Path(output_name),Path(check_name))
    except MakeewdsError as e:
        print(f"FAILED: {e}")
