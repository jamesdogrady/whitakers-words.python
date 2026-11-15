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
from enum import IntEnum

# --- Core Data Models ---

class Symbol(IntEnum):
    """
    Expert migration of Symbol enumeration#[cite: 3248, 3263].
    These codes are named for classicist Roger Pearse and used for pedagogical metadata.
    """
    UNKNOWN = 0        # 00
    INFLECTION = 1     # 01
    CITATION_FORM = 2  # 02
    GLOSS = 3          # 03
    UNKNOWN_NAME = 4   # 04 (Mapping for Unknowns_2)
    AFFIX = 5          # 05
    TRICK = 6          # 06


# --- Migration Service ---

class PearseCodeService:
    """
    Expert migration of the Words_Engine.Pearse_Code package to Python 3.12+ #[cite: 3250-3252].
    Provides standardized formatting for metadata identifiers in Whitaker's engine.
    """

    @staticmethod
    def format_code(s: Symbol) -> str:
        """
        Implementation of the Format function .
        
        Logic Parity:
        1. Ada Integer'Image(Pos(S)) creates a string with a leading space (e.g., " 1").
        2. Trim(Left) removes that space (e.g., "1").
        3. Tail(2, '0') pads to 2 digits (e.g., "01").
        4. Head(3, ' ') adds a trailing space (e.g., "01 ").
        
        Python implementation utilizes f-string formatting to achieve identical 
        bit-level alignment in a single operation.
        """
        # Formats the enum value as a 2-digit zero-padded string followed by a space 
        return f"{s.value:02} "

# --- Public API Stub (.pyi equivalent) ---

"""
from enum import IntEnum

class Symbol(IntEnum): ...

class PearseCodeService:
    @staticmethod
    def format_code(s: Symbol) -> str: ...
"""

# --- Example Usage ---
if __name__ == "__main__":
    # Test parity with Whitaker's '02 ' Citation Form marker
    print(f"'{PearseCodeService.format_code(Symbol.CITATION_FORM)}'")
