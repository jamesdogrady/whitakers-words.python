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
from typing import Final, List, Optional, Tuple, TextIO
from pydantic import BaseModel, Field, ConfigDict
from pathlib import Path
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
from typing import Final, List, Optional, Tuple, TextIO
from pydantic import BaseModel, Field, ConfigDict
from pathlib import Path
import sys

# --- Dependencies (Imported from previously migrated modules) ---
from ..inflections_package.latin_utils_inflections_package import (
    StemType, NullStemType, MAX_STEM_SIZE, MAX_MEANING_SIZE
)
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import (
    DictionaryEntry, DictionaryEntryIOService
)
from ..dictionary_package.latin_utils_dictionary_package_part_entry_io import (
    PartEntryIOService
)
from ..dictionary_package.latin_utils_dictionary_package_translation_record_io import (
    TranslationRecordIOService
)
from ..dictionary_package.latin_utils_dictionary_package import number_of_stems
from ..latin_utils.latin_utils_strings_package import StringsPackage
from ..latin_utils.latin_utils_preface import PrefaceService as Preface

# --- Exceptions ---

class LinedictError(Exception):
    """Base exception for the Linedict utility."""
    pass

# --- Migration Service ---

class LinedictService:
    """
    Expert migration of the 'Linedict' Ada utility to Python 3.12+.
    Converts a multi-line dictionary source format into a standard single-line DICTLINE format.
    """

    def __init__(self, input_path: str = "LINEDICT.IN", output_path: str = "LINEDICT.OUT"):
        self.input_path = Path(input_path)
        self.output_path = Path(output_path)
        self.entry_count: int = 0

    @staticmethod
    def _get_stem(source: str) -> Tuple[StemType, int]:
        """
        Implementation of internal procedure Get_Stem.
        Extracts the first non-blank sequence and returns the next parsing offset.
        """
        # -- ADA comment: Squeeze left
        trimmed = source.lstrip()
        if not trimmed:
            return NullStemType, len(source)
        
        # -- ADA comment: Count until the first blank
        # -- ADA comment: Return that String
        parts = trimmed.split(None, 1)
        stem_text = parts[0]
        stem = StringsPackage.head(stem_text, MAX_STEM_SIZE)
        
        # -- ADA comment: Return  last
        last_pos = source.find(stem_text) + len(stem_text)
        return stem, last_pos

    def run(self) -> None:
        """
        Main execution loop. Reads a 3-line entry format (Stems, Part/Metadata, Meaning)
        and reconstructs it into a single-line Dictionary Entry.
        """
        print("LINEDICT.IN (EDIT format - 3 lines) -> LINEDICT.OUT (DICTLINE format)")

        if not self.input_path.exists():
            print(f"Error: {self.input_path} not found.")
            return

        Preface.put_string("Dictionary loading\n")

        try:
            with open(self.input_path, "r", encoding="ascii") as dictionary_file, \
                 open(self.output_path, "w", encoding="ascii") as output:
                
                st_line, pt_line, mn_line = "", "", ""
                
                # Logic: Process file entry-by-entry (3 lines per entry) 
                while True:
                    try:
                        # 1. Read Stem Line 
                        # -- ADA comment: STEMS
                        st_line, last = StringsPackage.get_non_comment_line(dictionary_file)
                        if not st_line:
                            break  # End of file reached 

                        # 2. Read Part/Metadata Line 
                        # -- ADA comment: PART
                        pt_line, l_pt = StringsPackage.get_non_comment_line(dictionary_file)
                        if not pt_line:
                            break

                        # 3. Parse Part and Translation Metadata 
                        de = DictionaryEntry()
                        
                        de.part, ll = PartEntryIOService.get_from_string(pt_line)
                        de.tran, _ = TranslationRecordIOService.get_from_string(pt_line[ll:])

                        # 4. Extract Stems from st_line based on Part Of Speech 
                        # -- ADA comment: EXTRACT STEMS
                        stem_offset = 0
                        for i in range(number_of_stems(de.part.pofs)):
                            stem, next_l = self._get_stem(st_line[stem_offset:])
                            de.stems[i] = stem
                            stem_offset += next_l

                        # 5. Read Meaning Line 
                        # -- ADA comment: MEANING
                        mn_line, l_mn = StringsPackage.get_non_comment_line(dictionary_file)
                        if not mn_line:
                            break
                        
                        # Logic: Head (Trim (Mn_Line), Max_Meaning_Size) 
                        de.mean = StringsPackage.head(mn_line.strip(), MAX_MEANING_SIZE)

                        # 6. Write standard single-line entry to output 
                        DictionaryEntryIOService.put_to_file(output, de)
                        output.write("\n")

                        self.entry_count += 1

                    except Exception as e:
                        # Replicates 'exception when others' Error_Check block 
                        print("-" * 61)
                        print(StringsPackage.head(st_line, 78))
                        print(StringsPackage.head(pt_line, 78))
                        print(StringsPackage.head(mn_line, 78))
                        # Loop continues gracefully after reporting the error, as in Ada

            Preface.set_col(33)
            Preface.put_string(f"--  {self.entry_count} entries")
            Preface.set_col(55)
            Preface.put_string("--  Loaded correctly\n")

        except Exception as e:
            raise LinedictError(f"Fatal error during dictionary reconstruction: {e}")[cite: 10]

# --- Public API Stub (.pyi equivalent) ---

"""
class LinedictService:
    def __init__(self, input_path: str = "LINEDICT.IN", output_path: str = "LINEDICT.OUT"): ...
    def run(self) -> None: ...
"""

# --- Execution ---

if __name__ == "__main__":
    service = LinedictService()
    service.run()