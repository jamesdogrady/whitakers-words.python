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
from pydantic import BaseModel, Field, ConfigDict
from pathlib import Path
import sys
from ..inflections_package import (
    AgeType,
    MAX_STEM_SIZE, MAX_MEANING_SIZE
)
from ..dictionary_package import PartEntry,AreaType
from ..latin_utils import StringsPackage
from ..support_utils import dictionary_form
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import DictionaryEntry,DictionaryEntryIOService

# --- Constants ---

# Column offsets for fixed-width DICTLINE format
START_STEM_1: Final[int] = 0   # Ada 1
START_STEM_2: Final[int] = 19  # Ada 20
START_STEM_3: Final[int] = 38  # Ada 39
START_STEM_4: Final[int] = 57  # Ada 58
START_PART:   Final[int] = 76  # Ada 77

# --- Migration Service ---

class DictPageService:
    """
    Expert migration of the 'Dictpage' Ada utility to Python 3.12+.
    Processes DICTLINE files to create a formatted 'paper-like' dictionary report.
    """

    def __init__(self, input_path: str = "DICTPAGE.IN", output_path: str = "DICTPAGE.OUT"):
        # -- ADA comment: DICTPAGE.IN -> DICTPAGE.OUT
        # -- ADA comment: Takes DICTLINE form, puts # and dictionary form at beginning,
        # -- ADA comment: a file that can be sorted to produce word order of paper dictionary
        self.input_path = Path(input_path)
        self.output_path = Path(output_path)

    def run(self) -> None:
        """
        Main execution loop: reads the dictionary and generates the paper report.
        """
        if not self.input_path.exists():
            print(f"Error: {self.input_path} not found.")
            return

        # Restoring exact Ada console outputs
        print("DICTPAGE.IN -> DICTPAGE.OUT")
        print("Takes DICTLINE form, puts # and dictionary form at beginning, a file")
        print("for sorting with ::, a DICTPAGE.RAW to process for paper-like dictionary")
        print("Process result with PAGE2HTM to create a pretty display")

        try:
            with open(self.input_path, "r") as input_file, open(self.output_path, "w") as output_file:
                # Using enumerate with 1 to match Ada's line counter 'J' (though Ada kept it constant)
                for line_idx, line in enumerate(input_file, 1):
                    # 1. Skip blank lines 
                    if not line.strip():
                        continue
                    
                    # -- ADA comment: Rejecting blank lines

                    # Pad line to ensure slicing doesn't fail on legacy short lines
                    raw_line = line.rstrip('\n').ljust(400)

                    try:
                        # 2. Parse the DictionaryEntry (Logic from Form_De) 
                        de = self._parse_line_to_entry(raw_line)

                        # 3. Write pedagogical Dictionary Form 
                        # Replicates: Put (Output, "#" & Support_Utils.Dictionary_Form (De));
                        output_file.write(f"#{dictionary_form(de)}")

                        # 4. Write Metadata block 
                        # Replicates: [Age Area Geo Freq Source]
                        tran = de.tran
                        metadata = (
                            f" [{tran.age.value}{tran.area.value}"
                            f"{tran.geo.value}{tran.freq.value}"
                            f"{tran.source.value}]"
                        )
                        output_file.write(metadata)

                        # 5. Write Meaning with :: delimiter 
                        output_file.write(f" :: {de.mean.strip()}\n")

                    except Exception as e:
                        # Error recovery mirroring the Ada 'when others' block 
                        print("Exception")
                        print(raw_line.strip())
                        print(line_idx)
                        print(f"{e}")
                        # Write the exception to output as a fallback
                        output_file.write(f"ERROR: {raw_line[:100].strip()}\n")

        except Exception as e:
            print(f"Fatal error during file processing: {e}") #[cite: 3]

    def _parse_line_to_entry(self, s: str) -> DictionaryEntry:
        """
        Internal helper mimicking the 'Form_De' local procedure.
        Extracts stems and metadata using Whitaker's fixed-width column logic.
        """
        de = DictionaryEntry()
        de,c =DictionaryEntryIOService.get_from_string(s);
        return de;

# --- Execution ---

if __name__ == "__main__":
    service = DictPageService()
    service.run()