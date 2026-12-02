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
    DictionaryEntry,  AgeType, 
    FrequencyType,  MAX_STEM_SIZE, MAX_MEANING_SIZE,
    NullDictionaryEntry
)
from ..dictionary_package import (
            AreaType,GeoType,SourceType,PartEntry
)
from ..latin_utils import StringsPackage
# PYTHON PORT:
# WORDS, a Latin dictionary, by Colonel William Whitaker (USAF, Retired)
# Copyright William A. Whitaker (1936-2010)
#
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

from __future__ import annotations
from typing import Final, Tuple
from pathlib import Path
import sys

# --- Dependencies (Imported from previously migrated modules) ---
from ..inflections_package.latin_utils_inflections_package import (
    AgeType, FrequencyType, MAX_STEM_SIZE, MAX_MEANING_SIZE
)
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import (
    DictionaryEntry
)
from ..dictionary_package.latin_utils_dictionary_package import (
    AreaType, GeoType, SourceType
)
from ..latin_utils.latin_utils_strings_package import StringsPackage

# --- Constants ---

# Column offsets for fixed-width DICTLINE format
START_STEM_1: Final[int] = 0   # Ada 1
START_STEM_2: Final[int] = 19  # Ada 20
START_STEM_3: Final[int] = 38  # Ada 39
START_STEM_4: Final[int] = 57  # Ada 58
START_PART:   Final[int] = 76  # Ada 77
START_TRAN:   Final[int] = 102 # Ada 103

# --- Migration Service ---

class ListDictService:
    """
    Expert migration of the 'Listdict' Ada utility to Python 3.12+.
    Converts a standard single-line DICTLINE entry into a multi-line, 
    human-readable list format.
    """

    def __init__(self, input_path: str = "LISTDICT.IN", output_path: str = "LISTDICT.OUT"):
        self.input_path = Path(input_path)
        self.output_path = Path(output_path)
        self.line_count: int = 0

    def run(self) -> None:
        """
        Main execution loop: reads LISTDICT.IN and writes the 3-line formatted entries 
        to LISTDICT.OUT.
        """
        if not self.input_path.exists():
            print(f"Error: {self.input_path} not found.")
            return

        # Restoring exact Ada console feedback
        print("LISTDICT takes a WORDS LISTDICT.IN in LIN (WORDS DICTLINE) form and ")
        print("    produces LISTDICT.OUT in ED (3 line) form")

        try:
            with open(self.input_path, "r", encoding="ascii") as input_file, \
                 open(self.output_path, "w", encoding="ascii") as output_file:
                
                for line in input_file:
                    self.line_count += 1
                    
                    if not line.strip():
                        continue
                    # -- ADA comment: Rejecting blank lines

                    # Pad line for stable indexing
                    s = line.rstrip('\n').ljust(400)

                    try:
                        # 1. Parse the line into a DictionaryEntry
                        de, l_offset = self._parse_line_to_entry(s)

                        # 2. Write Output - Line 1: Stems
                        # Replicates: Put_Line (Output, S (Start_Stem_1 .. Start_Part - 1));
                        # (Does not strip, preserving spacing to match Ada exactly)
                        output_file.write(f"{s[START_STEM_1:START_PART]}\n")

                        # 3. Write Output - Line 2: Part and Metadata Flags
                        # Replicates: Put (Output, S (Start_Part .. Start_Tran - 1)); Put (Output, "      ");
                        output_file.write(f"{s[START_PART:START_TRAN]}      ")
                        
                        # Replicates: Put (Output, De.Tran.Age); Put (Output, " "); ...
                        # Employs .name to retrieve the string value matching Ada's Enumeration image
                        tran = de.tran
                        output_file.write(
                            f"{tran.age.name} {tran.area.name} {tran.geo.name} "
                            f"{tran.freq.name} {tran.source.name}\n"
                        )

                        # 4. Write Output - Line 3: Meaning
                        # Replicates: Put_Line (Output, Trim (De.Mean));
                        output_file.write(f"{de.mean.strip()}\n")

                    except Exception as e:
                        # -- ADA comment: when others => Put_Line ("Exception"); Put_Line (S (1 .. Last));
                        # -- ADA comment: Ada.Integer_Text_IO.Put (Integer (J)); New_Line; Put (De); New_Line; raise;
                        print("Exception")
                        print(s.strip())
                        print(self.line_count)
                        raise

                    # -- ADA comment: Rejecting blank lines

        except Exception as e:
            # -- ADA comment: when Text_IO.Data_Error  => null;
            # -- ADA comment: when others => Put_Line (S (1 .. Last)); Ada.Integer_Text_IO.Put (Integer (J)); New_Line; Close (Output);
            if 's' in locals():
                print(s.strip())
            print(self.line_count)

    def _parse_line_to_entry(self, s: str) -> Tuple[DictionaryEntry, int]:
        """
        Internal helper mimicking the 'Form_De' procedure.
        Extracts entry components using Whitaker's fixed-width logic.
        """
        de = DictionaryEntry()
        de,c = DictionaryEntryIOService.get_from_string(str)

        return de,c

# --- Public API Stub (.pyi equivalent) ---

"""
class ListDictService:
    def __init__(self, input_path: str = "LISTDICT.IN", output_path: str = "LISTDICT.OUT"): ...
    def run(self) -> None: ...
"""

# --- Execution ---

if __name__ == "__main__":
    service = ListDictService()
    service.run()
#[cite: 12]
