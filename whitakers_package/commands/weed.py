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
from enum import Enum
from  ..inflections_package import PartOfSpeechType
# --- Dependencies (Imported from previously migrated inflections_package) ---

# --- Migration Service ---

class WeedService:
    """
    Expert migration of Ada WEED to Python 3.12+.
    Filters common English "noise" words (pronouns, supporting verbs) by marking 
    them with placeholders to assist in dictionary indexing and secondary parsing.
    """

    # Using Sets for O(1) lookup efficiency, replacing the Ada 'or' chains.
    # Includes articles, pronouns, and supporting/compounding verbs found in the source.
    STOP_WORDS: Final[Set[str]] = {
        # Articles & Common Indicators
        "a", "an", "the", "The", "no",
        
        # Pronouns
        "she", "her", "hers", "he", "him", "his", "it", "its",
        "they", "them", "their", "theirs", "we", "us", "our", "ours",
        "you", "your", "yours", "I", "me", "my", "mine",
        "who", "whose", "whom", "which", "what", "that", "those",
        "this", "these", "some", "any", "all", "every", "each",
        
        # Numbers (Active in source)
        "one", "two", "three", "four", "five", "six",
        
        # Compounding & Supporting Verbs
        "have", "has", "had", "was", "be", "become", 
        "can", "do", "may", "must", "let", "is", "been", "begin"
    }

    @staticmethod
    def weed( word: str, pofs: PartOfSpeechType) -> str:
        """
        Implementation of procedure WEED.
        If a word matches the "noise" criteria, it is replaced by backslashes 
        to maintain string length and record alignment.
        
        Args:
            word: The English word to evaluate.
            pofs: The part of speech context (currently preserved for logic parity).
            
        Returns:
            The original word or a backslash placeholder of the same length.
        """
        #
        w = word.strip()
        kill = False

        if w in WeedService.STOP_WORDS:
            kill = True
        
        # Logic: if KILL then for I in W'RANGE loop W(I) := '\'; end loop;
        # Pythonic implementation preserves character count for fixed-width records.
        if kill:
            return "\\" * len(word)
        
        return word

# --- Public API Stubs (.pyi equivalent) ---

"""
from .inflections_package import PartOfSpeechType

class WeedService:
    def weed( word: str, pofs: PartOfSpeechType) -> str: ...
"""
