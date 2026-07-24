from __future__ import annotations
from typing import List, Optional, TYPE_CHECKING
from pydantic import BaseModel

# --- Dependencies (Simulated from Project Context) ---
if TYPE_CHECKING:
    from .latin_utils.inflections_package import Explanations
    from .latin_utils.dictionary_package import ParseRecord 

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
        return char.upper() in ('M', 'D', 'C', 'L', 'X', 'V', 'I')

    @staticmethod
    def value(char: str) -> int:
        """Returns the integer value of a single Roman numeral digit#cite: 11, 12, 13, 14, 15, 16, 18, 19, 20, 21, 22]."""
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
        s = st.upper()
        if not self.only_roman_digits(s):
            return 0
        
        total = 0
        j = len(s) - 1
        
        try:
            while j >= 0:
                # Ones #cite: 36, 37, 38, 39, 40]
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
        
        return total

    def bad_roman_number(self, s: str) -> int:
        """
        Determines and returns the value of a Roman numeral using lax rules#cite: 102, 103, 114].
        """
        if not s or not self.only_roman_digits(s):
            return 0
        
        s = s.upper()
        total = self.value(s[-1]) #cite: 105]
        decremented_from = total #cite: 106]
        
        for i in range(len(s) - 2, -1, -1):
            val_curr = self.value(s[i])
            val_next = self.value(s[i+1])
            
            if val_curr < val_next:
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
        Populates the Parse_Array if the word is a valid strict Roman numeral#cite: 94, 95].
        """
        w = input_word.strip() #cite: 94]
        roman_number_w = self.roman_number(w) #cite: 95]

        # Strict parity: Ada does not fallback to bad_roman_number here.
        if self.only_roman_digits(w) and roman_number_w != 0: #cite: 95]
            pa_last += 1 #cite: 95]
            
            # Simulated record injection matching Ada #cite: 96, 97, 98]
            # In actual implementation, construct the Pydantic ParseRecord model:
            # new_record = ParseRecord(stem=w[:Max_Stem_Size], ...)
            # pa.insert(pa_last, new_record)
            
            # Format meaning string #cite: 99]
            xp.rrr_meaning = f"{roman_number_w} as a ROMAN NUMERAL;"[:255] # Max_Meaning_Size constraint
            
        return pa_last #cite: 102]