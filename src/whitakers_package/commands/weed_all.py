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

from typing import Final, Set
from pydantic import BaseModel, Field, ConfigDict
from typing import Final, Set

class WeedAllService:
    """
    Expert migration of Ada WEED_ALL to Python 3.12+.
    Filters English meanings during the dictionary creation phase by marking 
    invalid or low-value words with placeholders according to exact Ada logic.
    """

    # --  WORDS words
    _WORDS_WORDS: Final[Set[str]] = {
        "DECL", "DAT", "ACC", "ABL", "ADJ", "AD", "BC", "COMP", "SUPER",
        "DEMONST", "INDEF", "INF", "KLUDGE", "NE", "NW", "SE", "SW", "NT",
        "OT", "PASS", "L+S", "St"
    }

    # --  Articles and Others
    _ARTICLES_OTHERS: Final[Set[str]] = {
        "a", "an", "the", "The", "no"
    }

    # --  Fragments
    _FRAGMENTS: Final[Set[str]] = {
        "ad", "de", "bi", "di", "re", "ex"
    }

    # --  Abbreviation / Number suffixes
    _ABBREVIATIONS: Final[Set[str]] = {
        "abb", "st", "nd", "rd", "th"
    }

    @staticmethod
    def weed_all(word: str) -> str:
        # --  In contrast to the Latin phase where the prioritization takes
        # --  is at runtime for the English most of the work is done beforehand
        # --  both the setting of a priority class for each entry in the scan
        # --  of DICTLINE and the WEEDing/TRIMming done herein
        kill = False

        if len(word) <= 1:
            # --if W (1)  not in  'A'..'Z'  then
            kill = True
            # --end if;
        else:
            if word in WeedAllService._WORDS_WORDS:
                kill = True
            elif word in WeedAllService._ARTICLES_OTHERS:
                kill = True
            elif word in WeedAllService._FRAGMENTS:
                kill = True
            elif word in WeedAllService._ABBREVIATIONS:
                kill = True
            
            # --  Kill abbreviations
            if word.endswith('.'):
                kill = True
            
            # --  Kill internal AREA
            if word.endswith(':'):
                kill = True

        if kill:
            # -- for I in W'Range  loop
            # --    W (I) := '\';
            # -- end loop;
            return "\\" * len(word)
        
        return word