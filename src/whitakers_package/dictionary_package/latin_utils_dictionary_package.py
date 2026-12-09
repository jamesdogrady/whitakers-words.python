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
from enum import Enum, auto
from typing import Final, List, Optional, Dict
from pydantic import BaseModel, Field, ConfigDict

# --- Dependencies (Imported from previously migrated Inflections_Package) ---
from ..inflections_package import (
    DecnRecord
)
from ..inflections_package.latin_utils_inflections_package import  (
        StemType,StemKeyType,MAX_STEM_SIZE,NullStemType,
        PartOfSpeechType,NounKindType,PronounKindType,VerbKindType,CaseType,NumeralValueType,
        MeaningType,NullMeaningType,NumeralSortType
)

from .latin_utils_dictionary_package_kind_entry_io import KindEntry
from .latin_utils_dictionary_package_verb_entry_io import VerbEntry

# --- Enumerations ---

class DictionaryKind(Enum):
    """Types of dictionary files used in the WORDS system#[cite: 2111, 2112]."""
    X = auto()        # null
    Addons = auto()   # For FIXES
    Xxx = auto()      # TRICKS
    Yyy = auto()      # Syncope
    Nnn = auto()      # Unknown Name
    Rrr = auto()      # Roman Numerals
    Ppp = auto()      # Compounds
    General = auto()
    Special = auto()
    Local = auto()
    Unique = auto()

class AreaType(Enum):
    """Subject matter areas for vocabulary classification #[cite: 2116-2118]."""
    X = "X"  # All or none
    A = "A"  # Agriculture, Flora, Fauna
    B = "B"  # Biological, Medical
    D = "D"  # Drama, Music, Theater
    E = "E"  # Ecclesiastic, Religious #[cite: 2117]
    G = "G"  # Grammar, Rhetoric, Literature
    L = "L"  # Legal, Government, Political
    P = "P"  # Poetic
    S = "S"  # Science, Philosophy, Math
    T = "T"  # Technical, Architecture
    W = "W"  # War, Military, Naval #[cite: 2118]
    Y = "Y"  # Mythology

class GeoType(Enum):
    """Geographical regions of Latin usage #[cite: 2120-2122]."""
    X = "X"  # All
    A = "A"  # Africa
    B = "B"  # Britain
    C = "C"  # China
    D = "D"  # Scandinavia
    E = "E"  # Egypt #[cite: 2121]
    F = "F"  # France, Gaul
    G = "G"  # Germany
    H = "H"  # Greece
    I = "I"  # Italy, Rome
    J = "J"  # India
    K = "K"  # Balkans
    N = "N"  # Netherlands #[cite: 2122]
    P = "P"  # Persia
    Q = "Q"  # Near East
    R = "R"  # Russia
    S = "S"  # Spain, Iberia
    U = "U"  # Eastern Europe

class SourceType(Enum):
    """Citations for dictionary entries #[cite: 2124-2131]."""
    X = "X"  # General/Unknown
    A = "A"
    B = "B"  # Beeson Medieval Latin
    C = "C"  # Cassell's #[cite: 2124]
    D = "D"  # Adams Sexual Vocab
    E = "E"  # Stelten Eccl. Latin #[cite: 2125]
    F = "F"  # Deferrari Aquinas
    G = "G"  # Gildersleeve Grammar
    H = "H"  # Collatinus
    I = "I"  # Leverett
    J = "J"  # Bracton #[cite: 2125]
    K = "K"  # Calepinus Novus #[cite: 2126]
    L = "L"  # Lewis Elementary
    M = "M"  # Latham Medieval
    N = "N"  # Lynn Nelson
    O = "O"  # OLD #[cite: 2126]
    P = "P"  # Souter Later Latin #[cite: 2127]
    Q = "Q"  # Other
    R = "R"  # Plater Grammar #[cite: 2127]
    S = "S"  # Lewis and Short
    T = "T"  # Translation #[cite: 2127]
    U = "U"
    V = "V"  # Blatt Saxo #[cite: 2128]
    W = "W"  # Whitaker's guess
    Y = "Y"  # Temp
    Z = "Z"  # User submission #[cite: 2128]

# --- Dictionary Records ---


# --- Global Constants & Utility Logic ---

ZZZ_STEM: Final[StemType] = "zzz" + (" " * (MAX_STEM_SIZE - 3)) #[cite: 2109]

def number_of_stems(part: PartOfSpeechType) -> int:
    """Returns the expected number of stems for a given POS ."""
    match part:
        case PartOfSpeechType.N | PartOfSpeechType.PRON | PartOfSpeechType.PACK:
            return 2 #[cite: 2438, 2439]
        case PartOfSpeechType.ADJ | PartOfSpeechType.NUM | PartOfSpeechType.V:
            return 4 #[cite: 2440, 2441]
        case PartOfSpeechType.ADV:
            return 3 #[cite: 2441]
        case PartOfSpeechType.PREP | PartOfSpeechType.CONJ | PartOfSpeechType.INTERJ:
            return 1 #[cite: 2443, 2444]
        case _:
            return 0 #[cite: 2442, 2444, 2445]

# --- Migration Services ---

class DictionaryPackageService:
    """
    Coordinates global initialization and metadata for the dictionary package.
    Equivalent to the package body initialization .
    """
    
    # Mapping for file extensions #[cite: 2114]
    EXTENSIONS: Final[Dict[DictionaryKind, str]] = {
        DictionaryKind.X: "X  ", DictionaryKind.Addons: "ADD",
        DictionaryKind.Xxx: "XXX", DictionaryKind.Yyy: "YYY",
        DictionaryKind.Nnn: "NNN", DictionaryKind.Rrr: "RRR",
        DictionaryKind.Ppp: "PPP", DictionaryKind.General: "GEN",
        DictionaryKind.Special: "SPE", DictionaryKind.Local: "LOC",
        DictionaryKind.Unique: "UNI"
    }

    @staticmethod
    def area_less_than_or_equal(left: AreaType, right: AreaType) -> bool:
        """Implements the overriding function for Area context#[cite: 2466, 2467]."""
        return right == left or right == AreaType.X #[cite: 2466]
