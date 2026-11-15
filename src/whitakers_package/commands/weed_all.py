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

import asyncio
from typing import Final, Set
from pydantic import BaseModel, Field, ConfigDict

# --- Dependencies (Imported from previously migrated modules) ---
from  ..inflections_package import PartOfSpeechType


# --- Custom Exceptions ---

class WeedError(Exception):
    """Base exception for English dictionary weeding operations."""
    pass

# --- Configuration & Constants ---

# Sets for O(1) lookup efficiency, replacing the Ada 'or' chains
STOP_WORDS: Final[Set[str]] = {"a", "an", "the", "The", "no"}
FRAGMENTS: Final[Set[str]] = {"ad", "de", "bi", "di", "re", "ex"}
ABBREVIATIONS: Final[Set[str]] = {"abb", "st", "nd", "rd", "th"}

# --- Migration Service ---

class WeedService:
    """
    Expert migration of Ada WEED_ALL to Python 3.12+.
    Filters English meanings during the dictionary creation phase by marking 
    invalid or low-value words with placeholders.
    """

    def __init__(self):
        self.model_config = ConfigDict(frozen=True)

    @staticmethod
    def weed_all(word: str, pofs: PartOfSpeechType) -> str:
        """
        Implementation of procedure WEED_ALL.
        If a word matches 'weed' criteria, it is replaced by backslashes.
        
        Args:
            word: The English word to evaluate.
            pofs: The part of speech context for the word.
            
        Returns:
            The original word or a string of backslashes if 'killed'.
        """
        kill: bool = False
        w = word.strip()

        # 1. Length Constraint
        if len(w) <= 1:
            kill = True
        
        else:
            # 2. Stop Words (Articles and small common words)
            if w in STOP_WORDS:
                kill = True
            
            # 3. Fragments (Latin/English prefix fragments)
            elif w in FRAGMENTS:
                kill = True
            
            # 4. Abbreviations and Number Suffixes
            elif w in ABBREVIATIONS:
                kill = True
            
            # 5. Trailing Indicators
            # Kill abbreviations ending in '.' or internal AREA tags ending in ':'
            elif w.endswith('.') or w.endswith(':'):
                kill = True

        # Action: If KILL, replace with backslashes to maintain record width
        if kill:
            # Ada loop: for I in W'RANGE loop W(I) := '\'; end loop;
            return "\\" * len(word)
        
        return word

# --- Public API Stubs ---

"""
from .inflections_package import PartOfSpeech

class WeedService:
    def weed_all( word: str, pofs: PartOfSpeechType) -> str: ...
"""
