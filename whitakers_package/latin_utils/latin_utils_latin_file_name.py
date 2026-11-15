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
from typing import Final
from pydantic import BaseModel, ConfigDict


class LatinFileNames(BaseModel):
    """
    Expert migration of the Latin_Utils.Latin_File_Names package.
    Centralizes the system-dependent external file names used by the WORDS engine .
    """
    model_config = ConfigDict(frozen=True)

    # Single files with fixed full names #[cite: 767-769]
    inflections_full_name: Final[str] = "INFLECTS.LAT"
    inflections_sections_name: Final[str] = "INFLECTS.SEC"
    uniques_full_name: Final[str] = "UNIQUES.LAT"
    addons_full_name: Final[str] = "ADDONS.LAT"

    # Engine operational and diagnostic files #[cite: 770-772]
    mode_full_name: Final[str] = "WORD.MOD"
    output_full_name: Final[str] = "WORD.OUT"
    unknowns_full_name: Final[str] = "WORD.UNK"

    # Base names for dictionary components (typically appended with extensions like .GEN, .SPE, .LOC) #[cite: 773-778]
    dictionary_file_name: Final[str] = "DICT"
    dict_file_name: Final[str] = "DICTFILE"
    dict_line_name: Final[str] = "DICTLINE"
    stem_list_name: Final[str] = "STEMLIST"
    stem_file_name: Final[str] = "STEMFILE"
    indx_file_name: Final[str] = "INDXFILE"


# Export as a singleton for system-wide access
LATIN_FILE_NAMES: Final[LatinFileNames] = LatinFileNames()
