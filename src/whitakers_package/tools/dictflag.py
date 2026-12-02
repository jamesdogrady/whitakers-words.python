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
from typing import Final, Dict, Optional, TextIO, Any
from pydantic import BaseModel, Field, ConfigDict
from pathlib import Path
import sys

# --- Dependencies (Imported from previously migrated modules) ---
from ..inflections_package import (
    AgeType,
    FrequencyType,
    MAX_STEM_SIZE,
    MAX_MEANING_SIZE
)
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import DictionaryEntry,DictionaryEntryIOService
from ..dictionary_package.latin_utils_dictionary_package import DictionaryKind,AreaType,GeoType,SourceType
from ..dictionary_package.latin_utils_dictionary_package import DictionaryPackageService

# --- Exceptions ---

class DictFlagError(Exception):
    """Base exception for the DictFlag utility."""
    pass

# --- Migration Service ---

class DictFlagService:
    """
    Expert migration of the DictFlag Ada utility to Python 3.12+.
    Analyzes a dictionary file and aggregates statistics for metadata flags 
    (Age, Area, Geo, Frequency, Source).
    """

    def __init__(self):
        # Statistics Arrays (Dictionaries for O(1) lookup by Enum)
        self.age_counts: Dict[AgeType, int] = {t: 0 for t in AgeType}
        self.area_counts: Dict[AreaType, int] = {t: 0 for t in AreaType}
        self.geo_counts: Dict[GeoType, int] = {t: 0 for t in GeoType}
        self.freq_counts: Dict[FrequencyType, int] = {t: 0 for t in FrequencyType}
        self.source_counts: Dict[SourceType, int] = {t: 0 for t in SourceType}
        self.line_count = 0

    def run(self) -> None:
        """
        Main execution logic: prompts user, parses the dictionary, and generates the report.
        """
        print("Takes a DICTLINE.D_K and produces a numeration of FLAGS")
        user_input = input("What dictionary to list, GENERAL or SPECIAL  => ").strip().upper()
        
        if user_input.startswith('G'):
            d_k = DictionaryKind.General
        elif user_input.startswith('S'):
            d_k = DictionaryKind.Special
        else:
            print("No such dictionary")
            raise ValueError("Invalid dictionary selection")

        # -- ADA comment: dictfile : Dict_IO.File_Type;
        ext = DictionaryPackageService.EXTENSIONS[d_k].strip()
        self.input_path = Path(f"DICTLINE.{ext}")
        self.output_path = Path(f"FLAGS.{ext}")

        if not self.input_path.exists():
            print(f"Error: {self.input_path} not found.")
            return

        print(f"Analyzing {self.input_path}...")
        
        try:
            with open(self.input_path, "r") as f:
                for line in f:
                    if not line.strip() or line.startswith("--"):
                        continue
                    
                    try:
                        entry = self._parse_entry_metadata(line)
                        
                        tran = entry.tran
                        self.age_counts[tran.age] += 1
                        self.area_counts[tran.area] += 1
                        self.geo_counts[tran.geo] += 1
                        self.freq_counts[tran.freq] += 1
                        self.source_counts[tran.source] += 1
                        
                    except Exception as e:
                        # Restored Ada error logging behavior
                        print("\nException")
                        print(line.rstrip())
                        print(self.line_count)
                        print(e)
                    
                    self.line_count += 1

            self._generate_report(ext)
            print(f"Statistics written to {self.output_path}")

        except Exception as e:
            raise DictFlagError(f"Fatal error during dictionary analysis: {e}")

    def _parse_entry_metadata(self, line: str) -> DictionaryEntry:
        entry,c = DictionaryEntryIOService.get_from_string(line)
        return entry

    def _generate_report(self, ext: str) -> None:
        """
        Serializes the aggregated statistics into a formatted report.
        """
        with open(self.output_path, "w") as out:
            out.write(f"Number of lines in DICTLINE {ext}  {self.line_count}\n")

            self._write_section(out, "AGE", self.age_counts)
            self._write_section(out, "AREA", self.area_counts)
            self._write_section(out, "GEO", self.geo_counts)
            self._write_section(out, "FREQ", self.freq_counts)
            self._write_section(out, "SOURCE", self.source_counts)

    def _write_section(self, file: TextIO, title: str, counts: Dict[Any, int]) -> None:
        """Replicates Ada's Set_Col and New_Line logic for report formatting."""
        file.write("\n\n\n\n")
        file.write(f"{title}\n")
        for key, count in counts.items():
            file.write(f"{key.name:<10} {count:>8}\n")

# --- Execution ---

if __name__ == "__main__":
    service = DictFlagService()
    service.run()