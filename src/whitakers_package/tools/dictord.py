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
from typing import Final, List, Optional, TextIO, Tuple
from pydantic import BaseModel, Field, ConfigDict
from pathlib import Path

# --- Dependencies (Imported from previously migrated modules) ---
from ..inflections_package import (
    AgeType,
    MAX_STEM_SIZE, MAX_MEANING_SIZE
)
from ..dictionary_package import PartEntry,AreaType
from ..latin_utils import StringsPackage
from ..support_utils import dictionary_form
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import DictionaryEntry,DictionaryEntryIOService,NullDictionaryEntry

# --- Constants ---

# Column offsets for fixed-width DICTLINE format
START_STEM_1: Final[int] = 0   # Ada 1
START_STEM_2: Final[int] = 19  # Ada 20
START_STEM_3: Final[int] = 38  # Ada 39
START_STEM_4: Final[int] = 57  # Ada 58
START_PART:   Final[int] = 76  # Ada 77

# --- Migration Service ---

class DictOrdService:
    """
    Expert migration of the 'DictOrd' Ada utility to Python 3.12+.
    Processes a Latin dictionary file, generates pedagogical forms, 
    and produces an ordered report for verification.
    """

    def __init__(self, input_path: str = "DICTORD.IN", output_path: str = "DICTORD.OUT"):
        # -- ADA comment: DICTORD.IN -> DICTORD.OUT
        # -- ADA comment: Takes DICTLINE form, puts # and dictionary form at beginning,
        # -- ADA comment: a file that can be sorted to produce word order of paper dictionary
        self.input_path = Path(input_path)
        self.output_path = Path(output_path)

    def run(self) -> None:
        """
        Main execution loop: reads the dictionary and writes the formatted report.
        """
        print("DICTORD.IN -> DICTORD.OUT     For dictionary updates.")
        print("Takes DICTLINE form, puts # and dictionary form at beginning,")
        print("a file for sorting to produce word order of paper dictionary")

        if not self.input_path.exists():
            print(f"Error: {self.input_path} not found.")
            return

        try:
            with open(self.input_path, "r") as input_file, open(self.output_path, "w") as output_file:
                for line_idx, line in enumerate(input_file, 1):
                    # 1. Skip comments and blank lines
                    if not line.strip() or line.startswith("--"):
                        continue
                    
                    # -- ADA comment: Rejecting blank lines

                    # Pad line to ensure slicing doesn't fail on short lines
                    raw_line = line.rstrip('\n').ljust(200)

                    try:
                        # 2. Parse the DictionaryEntry (Logic from Form_De)
                        de = self._parse_line_to_entry(raw_line, line_idx)

                        # 3. Generate the pedagogical 'Dictionary Form'
                        pedagogical_form = dictionary_form(de)

                        # 4. Write formatted output
                        # Replicates: Put (Output, "#" & Support_Utils.Dictionary_Form (De));
                        output_file.write(f"#{pedagogical_form}")
                        
                        # Replicates: Set_Col (Output, 81); Put_Line (Output, S (1 .. Last));
                        # Using 80 spaces to align the original line at column 81
                        padding = max(0, 80 - len(f"#{pedagogical_form}"))
                        output_file.write(" " * padding)
                        output_file.write(f"{raw_line.strip()}\n")

                    except Exception as e:
                        # Error recovery block
                        print("Exception")
                        print(f"{raw_line.strip()}")
                        print(f"Line: {line_idx}")
                        # In full parity, this would also output the partial 'De' record
                        output_file.write(f"ERROR on line {line_idx}: {raw_line.strip()}\n")

        except Exception as e:
            print(f"Fatal error during processing: {e}") #[cite: 2]

    def _parse_line_to_entry(self, s: str, line_idx: int) -> DictionaryEntry:
        """
        Internal helper mimicking the 'Form_De' procedure.
        Extracts stems and metadata from fixed-width slices.
        """
        de = DictionaryEntry()
        de,c =DictionaryEntryIOService.get_from_string(s);
        return de;


# --- Public API Stub (.pyi equivalent) ---

"""
class DictOrdService:
    def __init__(self, input_path: str = "DICTORD.IN", output_path: str = "DICTORD.OUT"): ...
    def run(self) -> None: ...
"""
if __name__ == "__main__":
    service = DictOrdService()
    service.run()