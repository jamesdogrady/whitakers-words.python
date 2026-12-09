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

# --- Dependencies (Simulated from Latin_Utils) ---
from ..latin_utils import StringsPackage

# --- Constants ---

# Whitaker's standard stem size
MAX_STEM_SIZE: Final[int] = 18
BLANK_STEM: Final[str] = " " * MAX_STEM_SIZE

# --- Migration Service ---

class InvStemsService:
    """
    Expert migration of the 'Invstems' Ada utility to Python 3.12+.
    Inverts the four stems of a DICTLINE form file to support reverse-dictionary lookups.
    """

    def __init__(self, input_path: str = "INVERT_S.IN", output_path: str = "INVERT_S.OUT"):
        self.input_path = Path(input_path)
        self.output_path = Path(output_path)

    @staticmethod
    def invert_stem(s: str) -> str:
        """
        Implementation of the internal function Invert (S : String).
        If the stem is not blank, it reverses the characters and re-pads to 18 characters.
        """
        # Logic: If the first character is a space, Whitaker's code treats it as a blank stem
        # -- ADA comment: if S (S'First) = ' ' then return Blank_Stem;
        if not s or s[0] == ' ':
            return BLANK_STEM
        
        # Logic: Reverse the entire 18-character block
        # -- ADA comment: for I in S'Range loop T (I) := S (S'Last - I + 1);
        reversed_content = s[::-1]
        
        # Logic: Trim the reversed string and pad back to 18 (using Head)
        # -- ADA comment: return Head (Trim (T), 18);
        trimmed = reversed_content.strip()
        return StringsPackage.head(trimmed, MAX_STEM_SIZE)

    def run(self) -> None:
        """
        Main execution loop: reads INVERT_S.IN and writes inverted stems to INVERT_S.OUT.
        """
        # -- ADA comment: Put_Line ("Inverts the 4 stems of a DICTLINE form file " & "INVERT_S.IN -> INVERT_S.OUT");
        print("Inverts the 4 stems of a DICTLINE form file INVERT_S.IN -> INVERT_S.OUT")

        if not self.input_path.exists():
            print(f"Error: {self.input_path} not found.")
            return

        try:
            # -- ADA comment: Create (Output, Out_File, "INVERT_S.OUT");
            # -- ADA comment: Open (Input, In_File, "INVERT_S.IN");
            with open(self.input_path, "r", encoding="ascii") as input_file, \
                 open(self.output_path, "w", encoding="ascii") as output_file:
                
                # -- ADA comment: while not End_Of_File (Input) loop
                for line in input_file:
                    # Capture exact line length minus newline to replicate Ada 'Ll' tracking
                    raw_line = line.rstrip('\n')
                    if not raw_line:
                        output_file.write("\n")
                        continue

                    # Pad line to ensure indexing parity for short lines
                    line_buf = raw_line.ljust(250)
                    
                    # 1. Extract 4 stems from fixed DICTLINE offsets
                    # Ada 1..18   -> Python 0:18
                    # Ada 20..37  -> Python 19:37
                    # Ada 39..56  -> Python 38:56
                    # Ada 58..75  -> Python 57:75
                    stems: List[str] = [
                        line_buf[0:18],
                        line_buf[19:37],
                        line_buf[38:56],
                        line_buf[57:75]
                    ]
                    
                    # 2. Invert each stem
                    # -- ADA comment: for I in 1 .. 4 loop Sts (I) := Invert (Sts (I));
                    inverted_stems = [self.invert_stem(st) for st in stems]
                    
                    # 3. Reconstruct the line
                    # Logic: Replaces original stems but preserves the rest of the line exactly as read.
                    # Note the single space delimiters at indices 18, 37, and 56 to match Ada slice replacement.
                    new_line = (
                        f"{inverted_stems[0]} {inverted_stems[1]} "
                        f"{inverted_stems[2]} {inverted_stems[3]} "
                        f"{line_buf[75:len(raw_line)]}"  # Preserve exact tail characters matching Ada 'Ll' limit
                    )
                    
                    # -- ADA comment: Put_Line (Output, Line (1 .. Ll));
                    output_file.write(new_line + "\n")

            print("\nStem inversion complete.")

        except Exception as e:
            print(f"Fatal error during stem inversion: {e}") #[cite: 9]

# --- Public API Stub (.pyi equivalent) ---

"""
class InvStemsService:
    def __init__(self, input_path: str = "INVERT_S.IN", output_path: str = "INVERT_S.OUT"): ...
    def run(self) -> None: ...
"""

# --- Execution Entry Point ---

if __name__ == "__main__":
    service = InvStemsService()
    service.run()