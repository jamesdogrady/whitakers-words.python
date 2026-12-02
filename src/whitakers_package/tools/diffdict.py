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
from dataclasses import dataclass

# --- Dependencies (Imported from previously migrated modules) ---
from ..inflections_package import (
    MAX_STEM_SIZE,
    MAX_MEANING_SIZE,
)
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import (
    DictionaryEntry,
    DictionaryEntryIOService,
    NullDictionaryEntry,
)
from ..support_utils.support_utils_line_stuff import LineStuffService

# --- Core Data Models ---

@dataclass
class EntryDifference:
    """
    Represents the specific differences detected between two dictionary entries.
    """
    line_number: int
    field_name: str
    original_value: str
    new_value: str


# --- Migration Service ---

class DiffDictService:
    """
    Expert migration of the Diffdict Ada utility to Python 3.12+.
    Implements the logic described in the legacy source: comparing two 
    alphabetically sorted DICTLINE files to identify changes in stems, 
    parts, flags, and meanings.
    """
    # -- ADA comment: Two DICTLINEs can then be compared and corrections made
    # -- ADA comment: A second run with the corrections gives a benchmark
    # -- ADA comment: Another exercise some time later produces another difference file
    # -- ADA comment: The two difference files are then DIFFed giving the changes
    # -- ADA comment: made over time

    def __init__(self, output_path: str = "DIFFDICT.OUT"):
        self.output_path = Path(output_path)
        self.line_stuff = LineStuffService()

    def compare_entries(self, e1: DictionaryEntry, e2: DictionaryEntry, line: int) -> List[EntryDifference]:
        """
        Performs field-by-field comparison of two entries.
        Checks STEMS, PART, FLAGS, and MEAN.
        """
        # -- ADA comment: Compared for STEMS, PART, FLAGs, (||), MEAN
        diffs = []

        # 1. Compare Stems
        for i in range(4):
            if e1.stems[i] != e2.stems[i]:
                diffs.append(EntryDifference(line, f"STEM_{i+1}", e1.stems[i], e2.stems[i]))

        # 2. Compare Part of Speech
        if e1.part != e2.part:
            diffs.append(EntryDifference(line, "PART", str(e1.part.pofs), str(e2.part.pofs)))

        # 3. Compare Metadata Flags (Age, Area, Geo, Freq, Source)
        if e1.tran != e2.tran:
            diffs.append(EntryDifference(line, "FLAGS", str(e1.tran), str(e2.tran)))

        # 4. Compare Meanings
        if e1.mean != e2.mean:
            diffs.append(EntryDifference(line, "MEAN", e1.mean, e2.mean))

        return diffs

    def _parse_line_to_entry(self, s: str) -> DictionaryEntry:
        """
        Internal helper mimicking the 'Form_De' local procedure.
        Extracts stems and metadata using Whitaker's fixed-width column logic.
        """
        de, _ = DictionaryEntryIOService.get_from_string(s)
        return de

    def _load_entries(self, file_path: str) -> List[DictionaryEntry]:
        """
        Reads a DICTLINE file and parses each non-blank line into a DictionaryEntry.
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Error: {path} not found.")

        entries: List[DictionaryEntry] = []
        with open(path, "r") as input_file:
            for line_idx, line in enumerate(input_file, 1):
                if not line.strip():
                    continue
                raw_line = line.rstrip('\n').ljust(400)
                try:
                    de = self._parse_line_to_entry(raw_line)
                    entries.append(de)
                except Exception as e:
                    print("Exception")
                    print(raw_line.strip())
                    print(line_idx)
                    print(f"{e}")
        return entries

    def generate_diff(self, file1_path: str, file2_path: str) -> None:
        """
        Implementation of the main Diffdict logic.
        Reads two sorted DICTLINEs into memory and generates a change report.
        """
        # -- ADA comment: Two DICTLINEs, sorted the same way
        # -- ADA comment: Read into memory arrays (because we have so much memory)
        try:
            entries1: List[DictionaryEntry] = self._load_entries(file1_path)
            entries2: List[DictionaryEntry] = self._load_entries(file2_path)

            with open(self.output_path, "w") as out:
                out.write(f"DIFFDICT REPORT: {file1_path} vs {file2_path}\n")
                out.write("=" * 60 + "\n\n")

                # Parallel iteration over the memory arrays
                max_len = max(len(entries1), len(entries2))
                for i in range(max_len):
                    line_num = i + 1
                    
                    e1 = entries1[i] if i < len(entries1) else NullDictionaryEntry
                    e2 = entries2[i] if i < len(entries2) else NullDictionaryEntry

                    if e1 != e2:
                        # -- ADA comment: The difference generated and written to output file
                        # -- ADA comment: Color coded, if possible
                        differences = self.compare_entries(e1, e2, line_num)
                        
                        # Writing differences to output file
                        for d in differences:
                            out.write(f"LINE {d.line_number} [{d.field_name}]\n")
                            out.write(f"  - OLD: {d.original_value}\n")
                            out.write(f"  + NEW: {d.new_value}\n\n")

                out.write("\nBenchmark summary completed.")
                
        except Exception as e:
            print(f"Fatal error during dictionary comparison: {e}")

# --- Execution ---

if __name__ == "__main__":
    import sys
    
    # Simple CLI argument handling for the executable
    if len(sys.argv) < 3:
        print("Usage: python diffdict.py <file1_path> <file2_path>")
    else:
        service = DiffDictService()
        service.generate_diff(sys.argv[1], sys.argv[2])