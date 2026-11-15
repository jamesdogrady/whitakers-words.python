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
import asyncio
from typing import Final
from pydantic import BaseModel, ConfigDict

# --- Dependencies (Imported from previously migrated modules) ---
from ..latin_utils import PrefaceService
from ..latin_utils.latin_utils_all_config import  word_params

# --- Constants ---

VERSION: Final[str] = "1.97ED"  #

# --- Custom Exceptions ---

class BannerError(Exception):
    """Base exception for banner display operations."""
    pass

# --- Migration Service ---

class BannerService:
    """
    Expert migration of the Ada BANNER package to Python 3.12+.
    Provides standardized header output for all 'WORDS' system utilities.
    """

    def __init__(self, preface: PrefaceService):
        self.preface = preface

    def banner_words(self) -> None:
        """Displays the main WORDS program banner."""
        self.preface.new_line(2)  #
        self.preface.set_col(10)  #
        self.preface.put_line(f"WORDS {VERSION}")  #
        self.preface.set_col(10)  #
        self.preface.put_line("Latin Dictionary Program")  #
        self.preface.put_line ( "Input a word or line of Latin and ENTER to  get the forms and meanings");
        #self.preface.put_line ("    Or Input " + word_params.Start_File_Character + " and the name of a file containing words or lines");
        self.preface.put_line("    Or Input " + word_params.change_parameter_character + " to change parameters and mode of the program");
        #self.preface.put_line ("    Or Input " + word_params.Help_Character + " to get help wherever available on individual parameters");
        self.preface.put_line ( "Two empty lines (just a RETURN/ENTER) from the " + "keyboard exits the program");
        #self._put_attribution()

    def banner_meanings(self) -> None:
        """Displays the MEANINGS utility banner."""
        self.preface.new_line(2)  #
        self.preface.set_col(10)  #
        self.preface.put_line(f"MEANINGS {VERSION}")  #
        self.preface.set_col(10)  #
        self.preface.put_line("Latin Dictionary Program")  #
        #self._put_attribution()

    def banner_makedict(self) -> None:
        """Displays the MAKEDICT utility banner."""
        self.preface.new_line(2)  #
        self.preface.set_col(10)  #
        self.preface.put_line(f"MAKEDICT {VERSION}")  #
        self.preface.set_col(10)  #
        self.preface.put_line("Latin Dictionary Program - Dictionary Maintenance")  #
        #self._put_attribution()

    def banner_makeinfl(self) -> None:
        """Displays the MAKEINFL utility banner."""
        self.preface.new_line(2)  #
        self.preface.set_col(10)  #
        self.preface.put_line(f"MAKEINFL {VERSION}")  #
        self.preface.set_col(10)  #
        self.preface.put_line("Latin Dictionary Program - Inflection Maintenance")  #
        #self._put_attribution()

    def banner_makestem(self) -> None:
        """Displays the MAKESTEM utility banner."""
        self.preface.new_line(2)  #
        self.preface.set_col(10)  #
        self.preface.put_line(f"MAKESTEM {VERSION}")  #
        self.preface.put_line("");
        self.preface.set_col(10)  #
        self.preface.put_line("");
