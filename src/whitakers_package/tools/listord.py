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

# --- Dependencies (Simulated from previously migrated packages) ---
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import DictionaryEntry,  DictionaryEntryIOService

from ..latin_utils.inflections_package import (
    PartOfSpeechType, 
    MAX_STEM_SIZE, 
    MAX_MEANING_SIZE
)
from ..latin_utils import StringsPackage

# --- Exceptions ---

class ListordError(Exception):
    """Base exception for the Listord utility."""
    pass

class TextIODataError(ListordError):
    """Raised when the input file contains malformed data."""
    pass

# --- Constants and Offsets ---

# Whitaker's DICTORD output format uses specific column offsets
START_STEM_1: Final[int] = 81  # Ada index 81
START_STEM_2: Final[int] = START_STEM_1 + MAX_STEM_SIZE + 1  # 100
START_STEM_3: Final[int] = START_STEM_2 + MAX_STEM_SIZE + 1  # 119
START_STEM_4: Final[int] = START_STEM_3 + MAX_STEM_SIZE + 1  # 138
START_PART:   Final[int] = START_STEM_4 + MAX_STEM_SIZE + 1  # 157

# Default width for PartOfSpeech metadata serialization in Whitaker's system
PART_ENTRY_DEFAULT_WIDTH: Final[int] = 20 

# Offset for translation flags based on POS metadata width
START_TRAN: Final[int] = START_PART + PART_ENTRY_DEFAULT_WIDTH + 1

# --- Migration Service ---

class ListordService:
    """
    Expert migration of the 'Listord' Ada procedure.
    Converts DICTORD long format entries into a human-readable 3-line "ED file" format .
    """

    def __init__(self, input_path: str = "LISTORD.IN", output_path: str = "LISTORD.OUT"):
        self.input_path = Path(input_path)
        self.output_path = Path(output_path)
        self.entry_index: int = 0

    def run(self) -> None:
        """
        Main execution loop. Processes the input file and generates the reformatted output.
        """
        print("LISTORD    Takes # (DICTORD) long format to ED file")
        print("(3 lines per entry so it is all on one screen)")
        print(f"{self.input_path} -> {self.output_path}")

        if not self.input_path.exists():
            raise FileNotFoundError(f"Input file {self.input_path} not found.")

        try:
            with open(self.input_path, "r", encoding="ascii") as input_file, \
                 open(self.output_path, "w", encoding="ascii") as output_file:
                
                # Replicates: while not End_Of_File (Input) loop
                for line in input_file:
                    self.entry_index += 1
                    
                    trimmed_line = line.strip()
                    if not trimmed_line:
                        continue # -- ADA comment: Rejecting blank lines

                    # Pad line to 400 characters to mirror Ada fixed-length string buffer
                    s = line.rstrip('\n').ljust(400)

                    try:
                        # 1. Morphological Parsing (Form_De block)
                        de = self._parse_long_format_line(s)

                        # 2. Output Generation (3 lines per entry)
                        
                        # Line 1: Dictionary Form (Original prefix)
                        # Ada: S (1 .. 78) -> Python line[0:78]
                        output_file.write(f"{s[0:78].strip()}\n")

                        # Line 2: Raw Stems
                        # Ada: S (Start_Stem_1 .. Start_Part - 1)
                        output_file.write(f"{s[START_STEM_1-1 : START_PART-1].strip()}\n")

                        # Line 3: Metadata Flags and Meaning
                        self._write_metadata_line(output_file, s, de)

                    except Exception as e:
                        # Replicates 'exception when others' in Form_De 
                        print("Exception")
                        print(s.rstrip())
                        print(self.entry_index)
                        print(de)
                        # In the original system, 'raise' would stop the program 
                        raise ListordError(f"Fatal error at entry {self.entry_index}") from e

            print("Migration successful.")

        except TextIODataError:
            pass
        except FileNotFoundError:
            pass
        except Exception as e:
            # Catch-all mirroring 'when others'
            print(s.rstrip())
            print(self.entry_index)
            raise ListordError(f"Unexpected system failure: {e}")

    def _parse_long_format_line(self, s: str) -> DictionaryEntry:
        """
        Extracts morphological data from a long-format dictionary line.
        """
        de,c = DictionaryEntryIOService.get_from_string(str)
        return de

    def _write_metadata_line(self, output: TextIO, s: str, de: DictionaryEntry) -> None:
        """
        Serializes the POS metadata and translation flags into the third line of the entry.
        """
        pos_part = s[START_PART-1 : START_TRAN-1]
        output.write(f"{pos_part}      ")
        
        tran = de.tran
        output.write(f"{tran.age} {tran.area} {tran.geo} {tran.freq} {tran.source}\n")
        
        output.write(f"{de.mean.strip()}\n")


if __name__ == "__main__":
    service = ListordService()
    try:
        service.run()
    except ListordError as error:
        print(f"Migration Failed: {error}")
        sys.exit(1)