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
from typing import List, Optional, TYPE_CHECKING
from pydantic import BaseModel
import logging
logger=logging.getLogger(__name__)

# --- Dependencies (Simulated from Project Context) ---
if TYPE_CHECKING:
    from .latin_utils.inflections_package import Explanations
    from .latin_utils.dictionary_package import ParseRecord 

from ..inflections_package.latin_utils_inflections_package import (
    PartOfSpeechType, CaseType, NumberType, GenderType, NumeralSortType,
    AgeType, FrequencyType, MAX_STEM_SIZE, MAX_MEANING_SIZE
)
from ..inflections_package.latin_utils_inflections_package_decn_record_io import DecnRecord
from ..inflections_package.latin_utils_inflections_package_numeral_record_io import NumeralRecord
from ..inflections_package.latin_utils_inflections_package_quality_record_io import QualityRecord
from ..inflections_package.latin_utils_inflections_package_ending_record_io import EndingRecord
from ..inflections_package.latin_utils_inflections_package_inflection_record_io import InflectionRecord
from ..dictionary_package.latin_utils_dictionary_package import DictionaryKind
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import ParseRecord

# --- Custom Exceptions ---
class RomanNumeralsError(Exception):
    """Base exception for Roman numeral operations."""
    pass

class InvalidRomanNumeralError(RomanNumeralsError):
    """Raised when a Roman numeral string violates rigorous structural rules."""
    pass

# --- Serialization Mixin ---
class RomanNumeralsService:
    """
    Expert migration of Words_Engine.Roman_Numerals_Package to Python 3.12+.
    Provides logic for identifying and parsing Roman numerals in Latin text.
    """

    @staticmethod
    def a_roman_digit(char: str) -> bool:
        """Determines if a character is a valid Roman numeral digit#cite: 7, 8, 9, 10, 11]."""
        # --when 'U' | 'u'  => return TRUE;  --  possible but unlikely
        return char.upper() in ('M', 'D', 'C', 'L', 'X', 'V', 'I')

    @staticmethod
    def value(char: str) -> int:
        """Returns the integer value of a single Roman numeral digit#cite: 11, 12, 13, 14, 15, 16, 18, 19, 20, 21, 22]."""
        # --when 'U' | 'u'  => return    5;  --  possible but unlikely
        match char.upper():
            case 'M': return 1000
            case 'D': return 500
            case 'C': return 100
            case 'L': return 50
            case 'X': return 10
            case 'V': return 5
            case 'I': return 1
            case _: return 0

    def only_roman_digits(self, s: str) -> bool:
        """Checks if the entire string consists of valid Roman numeral digits#cite: 22, 23]."""
        return all(self.a_roman_digit(c) for c in s)

    def roman_number(self, st: str) -> int:
        """
        Determines and returns the value of a Roman numeral, or 0 if invalid#cite: 23].
        Enforces strict classical constraints.
        """
        # --  Determines and returns the value of a Roman numeral, or 0 if invalid
        logger.parse("roman_number %s",st)
        s = st.upper()
        if not self.only_roman_digits(s):
            return 0
        
        total = 0
        j = len(s) - 1
        
        try:
            # --
            # --NUMERALS IN A STRING ARE ADDED: CC = 200 ; CCX = 210.
            # --ONE NUMERAL TO THE LEFT of A LARGER NUMERAL IS SUBTRACTED FROM
            # --THAT NUMBER: IX = 9
            # --
            # --SUBTRACT ONLY A SINGLE LETTER FROM A SINGLE NUMERAL.
            # --VIII FOR 8, NOT IIX; 19 IS XIX, NOT IXX.
            # --
            # --SUBTRACT ONLY POWERS of TEN, SUCH AS I, X, or C.
            # --NOT VL FOR 45, BUT XLV.
            # --
            # --DON'T SUBTRACT A LETTER FROM ANOTHER LETTER MORE THAN TEN TIMES
            # --GREATER.
            # --ONLY SUBTRACT I FROM V or X, and X FROM L or C.
            # --NOT IL FOR 49, BUT XLIX. MIM is ILLEGAL.
            # --
            # --ONLY IF ANY NUMERAL PRECEDING IS AT LEAST TEN TIMES LARGER.
            # --NOT VIX FOR 14, BUT XIV.
            # --NOT  IIX, BUT VIII.
            # --ONLY IF ANY NUMERAL FOLLOWING IS SMALLER.
            # --NOT XCL FOR 140, BUT CXL.
            # --
            while j >= 0:
                # Ones #cite: 36, 37, 38, 39, 40]
                # --
                # --Legal in the Ones position
                # --  I
                # --  II
                # --  III
                # --  IIII    IV
                # --  V
                # --  VI
                # --  VII
                # --  VIII
                # --  VIIII   IX
                # --
                # --
                # --  Ones
                if s[j] == 'I':
                    total += 1
                    j -= 1
                    while j >= 0 and s[j] == 'I':
                        total += 1
                        if total >= 5: raise InvalidRomanNumeralError()
                        j -= 1
                    continue
                
                # Fives #cite: 41, 42, 43, 44, 45, 46]
                if s[j] == 'V':
                    total += 5
                    j -= 1
                    if j >= 0 and s[j] == 'I' and total == 5:
                        total -= 1
                        j -= 1
                    if j >= 0 and s[j] in ('I', 'V'):
                        raise InvalidRomanNumeralError()
                    continue

                # Tens #cite: 47, 48, 49, 50, 51, 52, 53, 54, 55, 56]
                # --
                # --Legal in the tens position
                # --  X
                # --  XX
                # --  XXX
                # --  XXXX    XL
                # --  L
                # --  LX
                # --  LXX
                # --  LXXX
                # --  LXXXX   XC
                # --
                #
                # --  Tens
                if s[j] == 'X':
                    total += 10
                    j -= 1
                    while j >= 0 and s[j] == 'X':
                        total += 10
                        if total >= 50: raise InvalidRomanNumeralError()
                        j -= 1
                    if j >= 0 and s[j] == 'I' and total == 10:
                        total -= 1
                        j -= 1
                    if j >= 0 and s[j] in ('I', 'V'):
                        raise InvalidRomanNumeralError()
                    continue

                # Fifties #cite: 56, 57, 58, 59, 60, 61]
                if s[j] == 'L':
                    total += 50
                    j -= 1
                    if j >= 0 and s[j] == 'X' and total <= 59:
                        total -= 10
                        j -= 1
                    if j >= 0 and s[j] in ('I', 'V', 'X', 'L'):
                        raise InvalidRomanNumeralError()
                    continue

                # Hundreds #cite: 66, 67, 68, 69, 70, 71, 72, 73, 74]
                if s[j] == 'C':
                    total += 100
                    j -= 1
                    while j >= 0 and s[j] == 'C':
                        total += 100
                        if total >= 500: raise InvalidRomanNumeralError()
                        j -= 1
                    if j >= 0 and s[j] == 'X' and total <= 109:
                        total -= 10
                        j -= 1
                    if j >= 0 and s[j] in ('I', 'V', 'X', 'L'):
                        raise InvalidRomanNumeralError()
                    continue

                # Five Hundreds #cite: 74, 75, 76, 77, 78, 79, 80, 81, 82, 83]
                if s[j] == 'D':
                    total += 500
                    j -= 1
                    if j >= 0 and s[j] == 'C' and total <= 599:
                        total -= 100
                        j -= 1
                    if j >= 0 and s[j] == 'M':
                        # In Ada, M here adds 1000 #cite: 78]
                        total += 1000
                        j -= 1
                    if j >= 0 and s[j] == 'C' and total <= 1099:
                        total -= 100
                        j -= 1
                    if j >= 0 and s[j] in ('I', 'V', 'X', 'L', 'C', 'D'):
                        raise InvalidRomanNumeralError()
                    continue

                # Thousands #cite: 83, 84, 85, 86, 87, 88, 89, 90, 91]
                if s[j] == 'M':
                    total += 1000
                    j -= 1
                    while j >= 0 and s[j] == 'M':
                        total += 1000
                        if total >= 5000: raise InvalidRomanNumeralError()
                        j -= 1
                    if j >= 0 and s[j] == 'C' and total <= 1099:
                        total -= 100
                        j -= 1
                    if j >= 0 and s[j] in ('I', 'V', 'X', 'L', 'C', 'D'):
                        raise InvalidRomanNumeralError()
                    continue

        except InvalidRomanNumeralError:
            return 0
        
        # --  On Only Roman digits
        return total

    def bad_roman_number(self, s: str) -> int:
        """
        Determines and returns the value of a Roman numeral using lax rules#cite: 102, 103, 114].
        """
        # --  Determines and returns the value of a Roman numeral, or 0 if invalid
        # --  This seems to allow all of Caesar's.   Actually there are no rules
        # --  if you look at some of the 12-15 century stuff
        if not s or not self.only_roman_digits(s):
            return 0
        
        # --  Already known that all the Characters may be valid numerals
        # --  Loop over the String to check validity, start with second place
        # --PUT_LINE (" In function BAD_ROMAN_NUMBER ");
        # --PUT_LINE (" BEFORE LOOP      S = " & S);
        s = s.upper()
        total = self.value(s[-1]) #cite: 105]
        decremented_from = total #cite: 106]
        
        for i in range(len(s) - 2, -1, -1):
            val_curr = self.value(s[i])
            val_next = self.value(s[i+1])
            
            if val_curr < val_next:
                # --  Decrement
                total -= val_curr #cite: 106]
                decremented_from = val_next #cite: 107]
            elif val_curr == val_next:
                if val_curr < decremented_from:
                    total -= val_curr #cite: 107]
                else:
                    total += val_curr #cite: 108]
            elif val_curr > val_next:
                total += val_curr #cite: 109]
                decremented_from = val_next #cite: 110]
        
        return total if total > 0 else 0 #cite: 111, 112]

    def roman_numerals(self, input_word: str, pa: List[ParseRecord], 
                       pa_last: int, xp: Explanations) -> int:
        """
        Populates the Parse_Array if the word is a valid strict Roman numeral.
        """
        w = input_word.strip()
        roman_number_w = self.roman_number(w)

        if self.only_roman_digits(w) and roman_number_w != 0:
            # Advance the parse array counter
            pa_last += 1
            
            # Construct the comprehensive ParseRecord matching Ada's literal initialization
            new_record = ParseRecord(
                stem=w.ljust(MAX_STEM_SIZE)[:MAX_STEM_SIZE],  # Replicates Ada's Head() function
                ir=InflectionRecord(
                    qual=QualityRecord(
                        Pofs=PartOfSpeechType.NUM,
                        num=NumeralRecord(
                            decl=DecnRecord(which=2, var=0),
                            of_case=CaseType.X,
                            number=NumberType.X,
                            gender=GenderType.X,
                            sort=NumeralSortType.Card
                        )
                    ),
                    key=0,
                    ending=EndingRecord(),  # Represents Null_Ending_Record
                    age=AgeType.X,
                    freq=FrequencyType.A
                ),
                d_k=DictionaryKind.Rrr,
                mnpc=0  # Represents Null_MNPC
            )
            
            # Assuming 'pa' is handled as a dynamic list in the Python port
            # If your 'pa' array is pre-allocated with null records (like Ada), use: pa[pa_last] = new_record
            if pa_last < len(pa):
                pa[pa_last] = new_record
            else:
                pa.insert(pa_last, new_record)
            
            # Format meaning string matching Ada's Integer'Image leading space and double spaces
            meaning_str = f" {roman_number_w}  as a ROMAN NUMERAL;"
            xp.rrr_meaning = meaning_str[:MAX_MEANING_SIZE]
            
        return pa_last
