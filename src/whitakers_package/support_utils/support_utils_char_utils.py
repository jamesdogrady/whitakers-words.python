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
from enum import Enum
from typing import Final, List, Optional, Tuple, TextIO, TypeAlias, Annotated, Any
from pydantic import BaseModel, Field, ConfigDict
from pathlib import Path
from ..inflections_package import PartOfSpeechType

# --- Core Enumerations and Type Aliases ---


# Whitaker's system constraints
MAX_STEM_SIZE: Final[int] = 18 #[cite: 2322, 2575]
MAX_MEANING_SIZE: Final[int] = 80 #[cite: 2323, 2576]

StemType: TypeAlias = str
MeaningType: TypeAlias = str
StemKeyType: TypeAlias = Annotated[int, Field(ge=0, le=9)] #[cite: 2349, 2602]

# --- Support Utilities: Character and String Handling ---

class CharUtils:
    """Expert migration of Support_Utils.Char_Utils #[cite: 3453-3458, 3471-3476]."""
    
#   ---------------------------------------------------------------------------
#   -- Is C one of: " ,-;:.([{<)]}>"
    @staticmethod
    def is_punctuation(c: str) -> bool:
        """Checks if character is one of the defined punctuation marks #[cite: 3482-3484]."""
        return c in " ,-;:.([{<)]}>"

#   -- Is C alphabetic, or '.' or '-' ?
    @staticmethod
    def is_alpha_etc(c: str) -> bool:
        """Checks if character is alphabetic or '.', '-' #[cite: 3485-3486]."""
        return c.isalpha() or c in "-."

#   -- Converts V -> U, v -> u, J -> I, j -> i. Used in few select places.
#   -- Doesn't change character when it is not V/v or J/j.
    @staticmethod
    def v_to_u_and_j_to_i(c: str) -> str:
        """Normalizes Latin orthography for dictionary lookups #[cite: 3487-3489]."""
        match c:
            case 'V': return 'U'
            case 'v': return 'u'
            case 'J': return 'I'
            case 'j': return 'i'
            case _: return c


# --- Public API Stub ---

"""
class AddonsPackage:
    def subtract_prefix(self, word: str, item: PrefixItem) -> StemType: ...
    def subtract_suffix(self, word: str, item: SuffixItem) -> StemType: ...
"""
