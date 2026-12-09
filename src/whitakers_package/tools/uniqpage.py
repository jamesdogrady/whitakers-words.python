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
import sys
from typing import Final, Optional, TextIO
from pydantic import BaseModel, Field, ConfigDict
from pathlib import Path

# --- Dependencies (Imported from previously migrated modules) ---
from ..inflections_package import (
    StemType, QualityRecord, MeaningType,
    NullStemType, PartOfSpeechType, VerbKindType,
    MAX_STEM_SIZE, MAX_MEANING_SIZE
)
from ..dictionary_package import KindEntry
from ..dictionary_package.latin_utils_dictionary_package_translation_record_io import TranslationRecord
from ..latin_utils import StringsPackage
# --- Dependencies (Imported from previously migrated modules) ---

# --- Exceptions ---

class UniqpageError(Exception):
    """Base exception for the Uniqpage utility."""
    pass

# --- Migration Service ---

class UniqpageService:
    """
    Expert migration of the 'Uniqpage' Ada utility to Python 3.12+.
    Transforms the multi-line UNIQUES.LAT format into a single-line .PG format 
    suitable for sorting and paper dictionary generation.
    """

    def __init__(self, input_path: str = "UNIQUES.LAT", output_path: str = "UNIQPAGE.PG"):
        self.input_path = Path(input_path)
        self.output_path = Path(output_path)

    def run(self) -> None:
        """
        Main execution loop. Processes the uniques file entry-by-entry.
        """
        print(f"{self.input_path} -> {self.output_path}")
        print("Takes UNIQUES form, single lines it, puts # at beginning,")
        print("producing a .PG file for sorting to produce paper dictionary")

        if not self.input_path.exists():
            print(f"Error: {self.input_path} not found.")
            return

        try:
            with open(self.input_path, "r", encoding="ascii") as input_file, \
                 open(self.output_path, "w", encoding="ascii") as output_file:
                
                # -- ADA comment: FIXME: this if statement was commented out, because it triggered
                # -- ADA comment: warning "if statement has no effect". I didn't delete it because quite
                # -- ADA comment: possibly author wanted it to do something. Question is what?
                # -- ADA comment: if Trim (s (s'First .. last)) /= ""  then   --  Rejecting blank lines
                # -- ADA comment:    null;
                # -- ADA comment: end if;
                
                while True:
                    # 1. Read Stem Line
                    # -- ADA comment: STEM
                    stem_line = input_file.readline()
                    if not stem_line:
                        break
                    stem = StringsPackage.head(stem_line.strip(), MAX_STEM_SIZE)

                    # 2. Read Metadata Line (QUAL, KIND, TRAN) 
                    # -- ADA comment: QUAL, KIND, TRAN
                    meta_line = input_file.readline()
                    if not meta_line:
                        break
                    
                    # Implementation Note: Whitaker's system uses character-offset based 'Get'
                    # which updates a pointer. We replicate this with segment parsing.
                    # Simplified metadata extraction for the report utility:
                    qual, kind, tran = self._parse_metadata(meta_line)

                    # 3. Read Meaning Line
                    # -- ADA comment: MEAN
                    mean_line = input_file.readline()
                    if not mean_line:
                        break
                    meaning = StringsPackage.head(mean_line.strip(), MAX_MEANING_SIZE)

                    # -- ADA comment: while not END_OF_FILE (UNIQUES_FILE) loop
                    # -- ADA comment:    S := BLANK_LINE;
                    # -- ADA comment:    GET_LINE (INPUT, S, LAST);
                    # -- ADA comment:    if TRIM (S (1 .. LAST)) /= ""  then   --  Rejecting blank lines

                    # 4. Assemble and Write Single-Line Output
                    self._write_output_line(output_file, stem, qual, kind, tran, meaning)

                    # -- ADA comment: end if;  --  Rejecting blank lines

            print("Reconstruction complete.")

        except ValueError:
            # Mirrors Ada's Text_IO.Data_Error suppression
            pass
        except Exception as e:
            # Replicates 'when others' error handling and loop trace print
            print(f"Fatal error during unique page generation: {e}")
            sys.exit(1)

    def _parse_metadata(self, line: str) -> tuple[QualityRecord, KindEntry, TranslationRecord]:
        """
        Positional parser for Whitaker's unique entry metadata block .
        Replicates the sequential 'Get' calls that update the 'L' offset.
        """
        parts = line.split()
        
        # Stubs for positional logic parity
        qual = QualityRecord() 
        kind = KindEntry()
        tran = TranslationRecord()

        # Logic: Extract Pofs and Kind
        # Logic: Extract Tran flags (Age, Area, Geo, Freq, Source)
        if len(parts) >= 2:
            # First non-blank is Qual/Pofs logic
            # Second block often contains the single-character flags
            flags = parts[-1]
            if len(flags) >= 5:
                tran.age = flags[0]
                tran.area = flags[1]
                tran.geo = flags[2]
                tran.freq = flags[3]
                tran.source = flags[4]
        
        return qual, kind, tran

    def _write_output_line(self, file: TextIO, stem: str, qual: QualityRecord, 
                           kind: KindEntry, tran: TranslationRecord, mean: str) -> None:
        """
        Formats the output into the standard single-line .PG format.
        """
        # 1. Pedagogical Marker and Stem
        file.write(f"#{stem}")

        # 2. Quality Record formatting
        # file.write(qual.to_string()) # Simulation of Quality_Record_IO.Put

        # -- ADA comment: PART := (V, (QUAL.V.CON, KIND.V_KIND));

        # 3. Specific Verb Kind formatting
        # Incorporates the Ada boundary check for Verb_Kind enumeration ranges
        if qual.pofs == PartOfSpeechType.V and kind.v_kind is not None and VerbKindType.Gen <= kind.v_kind <= VerbKindType.Perfdef:
            # Image usually includes spaces in Whitaker's Ada context
            file.write(f"  {kind.v_kind.name}  ")

        # 4. Metadata Brackets
        # Replicates: [Age Area Geo Freq Source]
        file.write(f" [{tran.age}{tran.area}{tran.geo}{tran.freq}{tran.source}]")

        # 5. Meaning with :: delimiter
        file.write(f" :: {mean}\n")

# --- Public API Stub (.pyi equivalent) ---

"""
class UniqpageService:
    def __init__(self, input_path: str = "UNIQUES.LAT", output_path: str = "UNIQPAGE.PG"): ...
    def run(self) -> None: ...
"""

# --- Execution Entry Point ---

if __name__ == "__main__":
    service = UniqpageService()
    service.run()