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
from .weed_all import WeedService as WeedAllService
from ..support_utils import get_dictionary_form

from ..words_engine import (
    EWORD_SIZE, AUX_WORD_SIZE, EwdsRecord, EnglishSupportService, NULL_EWDS_RECORD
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
        Supplements meanings with versions of hyphenated words joined by slashes #[cite: 151-152].
        Example: 'counting-board' -> 'counting-board/countingboard'#[cite: 153].
        """
        result = []
        i = 0
        word_start = 0
        hyphenated = False

        while i < len(s):
            char = s[i]
            
            # Handle non-word boundaries and nested structures [cite: 158-167]
            if char in ('|', '"'):
                result.append(char)
                word_start = i + 1
            elif char == '(':
                # Skip parentheses content [cite: 163-164]
                start = i
                while i < len(s) and s[i] != ')':
                    i += 1
                result.append(s[start:i+1])
                word_start = i + 1
            elif char == '[':
                # Skip bracketed structures [cite: 167-170]
                start = i
                while i < len(s) - 1 and s[i:i+2] != "=>":
                    i += 1
                i += 1 # move past '>'
                result.append(s[start:i+1])
                word_start = i + 1
            elif char == '-':
                hyphenated = True
                result.append(char)
            elif char in (' ', '/', ',', ';', '!', '?', '+', '*'):
                # Process word end [cite: 176-180]
                word_end = i
                result.append(char)
                if hyphenated:
                    # Append combined version without hyphens [cite: 180-182]
                    combined = "/ " + s[word_start:word_end].replace("-", "")
                    result.append(combined)
                    hyphenated = False
                word_start = i + 1
            else:
                result.append(char)
            i += 1
        
        return "".join(result)

    def extract_words(self, s: str, pofs: PartOfSpeechType) -> Tuple[int, List[EwdsRecord]]:
        """
        Parses a meaning string into an array of English word records[cite: 188].
        Splits by semicolons (Semi) and commas[cite: 208, 246].
        """
        ewa: List[EwdsRecord] = []
        
        # Split by semicolon segments (Semi) [cite: 208]
        semis = s.split(';')
        for k, semi_str in enumerate(semis, start=1):
            semi_str = semi_str.strip()
            if not semi_str:
                continue

            # Split segments by commas [cite: 246]
            commas = semi_str.split(',')
            for comma_str in commas:
                comma_str = comma_str.strip()
                if not comma_str:
                    continue
                
                # Weed out non-word elements [cite: 275]
                WeedAllService.weed_all(comma_str,pofs)
                # Note: Pure logic simplified for Pythonic string handling [cite: 254-259]
                is_pure = ' ' not in comma_str
                if not is_pure:
                    WeedService.weed(comma_str, pofs)

                # Generate word entries [cite: 279-306]
                # In Whitaker's logic, some symbols or spaces act as word terminators
                words_in_comma = [w for w in comma_str.replace('/', ' ').split(' ') if w]
                
                for word in words_in_comma:
                    record = EwdsRecord(
                        w=word[:EWORD_SIZE],
                        pofs=pofs,
                        semi=k,
                        kind=15 if (is_pure and k == 1) else (10 if is_pure else 0) #[cite: 292-294, 300-302]
                    )
                    ewa.append(record)

        # Drop duplicates [cite: 312-313]
        seen = set()
        unique_ewa = []
        for rec in ewa:
            if rec.w not in seen and rec != NULL_EWDS_RECORD :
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
                        count, words = self.extract_words(meaning, de.part.pofs)

                        for rec in words:
                            # Calculate Rank per Whitaker's formula [cite: 350-351]
                            # Rank = 80 - (Freq * 10) + Kind + (Semi - 1) * -3
                            print("freq = ",de.tran.freq)
                            if de.tran.freq == FrequencyType.N:
                                rank += 25
                            else:
                                rank = 80 - (de.tran.freq.pos * 10) + rec.kind + (rec.semi - 1) * -3
                            
                            # Final Record Population [cite: 348-352]
                            rec.n = self.line_number
                            rec.rank = rank
                            rec.freq = de.tran.freq

                            # Write to output [cite: 352]
                            f_out.write(EnglishSupportService.put_to_string(rec) + "\n")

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
