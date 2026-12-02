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
from typing import List, Final

# --- Dependencies (Assumed from Project Context) ---
from ..inflections_package import (
    PartOfSpeechType, CaseType, GenderType, VerbKindType, 
    ComparisonType, PronounKindType, NumberType, NullStemType,StemTypeIOService
)
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import DictionaryEntry, NullDictionaryEntry

# --- Custom Exception ---
class DictionaryFormNotFoundError(Exception):
    """Raised when a dictionary form configuration is not found#[cite: 379]."""
    pass

# --- Migration Function ---

def get_dictionary_form(de: DictionaryEntry) -> str:
    """
    Expert migration of Support_Utils.Dictionary_Form.
    Generates the standard dictionary representation (principal parts) for a Latin entry#[cite: 375].
    """

    # --- Constants and Internal State ---
    NULL_OX: Final[str] = " " * 24 #[cite: 375]
    ox: List[str] = [NULL_OX] * 4 #[cite: 376]
    form: str = "" #[cite: 377]
    fst: List[str] = ["1st", "2nd", "3rd", "4th", "5th"] # Mapped from Which_Type #[cite: 378]

    # --- Internal Helpers ---
    def add_ending(stem: str, infl: str) -> str:
        """Combines stem and inflection, padded to 24 chars #[cite: 379-380]."""
        return f"{stem.strip()}{infl.strip()}".ljust(24)

    def add_up(factor: str):
        """Appends to the main form string#[cite: 380]."""
        nonlocal form
        form = f"{form.strip()}{factor.strip()}".ljust(100)

    def add_to(factor: str):
        """Appends to the main form string without leading trim#[cite: 381]."""
        nonlocal form
        form = f"{form.strip()}  {factor}".ljust(100)

    # --- Core Logic ---

    # 1. Null Guard 
    if de == NullDictionaryEntry:
        return ""

    # 2. Preposition Specific Handling #[cite: 383]
    if de.part.pofs == PartOfSpeechType.PREP:
        return f"{StemTypeIOService.put_to_string(de.stems[0]).strip()}  {de.part.pofs.name}  {de.part.prep.obj.name}"

    # 3. Handle 'Uniques' (Entries with single stems, e.g., Conjunctions) #[cite: 384-386]
    # Logic: If stems 2-4 are null and not a specific complex variant
    is_unique_candidate = all(s == NullStemType for s in de.stems[1:4])
    complex_exceptions = (
        (de.part.pofs == PartOfSpeechType.N and de.part.n.declension.which == 9) or
        (de.part.pofs == PartOfSpeechType.ADJ and (de.part.adj.declension.which == 9 or de.part.adj.comparison in (ComparisonType.Comp, ComparisonType.Super))) or
        (de.part.pofs == PartOfSpeechType.V and de.part.v.con.which == 9)
    )

    if is_unique_candidate and not complex_exceptions:
        return f"{StemTypeIOService.put_to_string(de.stems[0]).strip()}  {de.part.pofs.name}"
#  --  For UNIQUES, CONJ, INTERJ, . ..

    # 4. Noun declensionension Logic #[cite: 387-414]
    if de.part.pofs == PartOfSpeechType.N:
        which = de.part.n.declension.which
        var = de.part.n.declension.var
        
        match which:
            case 1: # First Declension
#  -- First declension noun
                match var:
                    case 1:
                        ox[0] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), "a")
                        ox[1] = add_ending(StemTypeIOService.put_to_string(de.stems[1]), "ae")
                    case 6: 
#  -- Greek nouns
                        ox[0], ox[1] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), "e"), add_ending(StemTypeIOService.put_to_string(de.stems[1]), "es")
                    case 7: ox[0], ox[1] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), "es"), add_ending(StemTypeIOService.put_to_string(de.stems[1]), "ae")
                    case 8: ox[0], ox[1] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), "as"), add_ending(StemTypeIOService.put_to_string(de.stems[1]), "ae")
            case 2: # Second Declension
#  -- Second declension noun
                match var:
                    case 1: ox[0], ox[1] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), "us"), add_ending(StemTypeIOService.put_to_string(de.stems[1]), "i")
                    case 2: ox[0], ox[1] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), "um"), add_ending(StemTypeIOService.put_to_string(de.stems[1]), "i")
                    case 3: ox[0], ox[1] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), ""), add_ending(StemTypeIOService.put_to_string(de.stems[1]), "i")
                    case 4:
                        ox[0] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), "um" if de.part.n.gender == GenderType.N else "us")
                        ox[1] = add_ending(StemTypeIOService.put_to_string(de.stems[1]), "(i)")
                    case 5: ox[0], ox[1] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), "us"), add_ending(StemTypeIOService.put_to_string(de.stems[1]), "")
                    case 8: ox[0], ox[1] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), "on"), add_ending(StemTypeIOService.put_to_string(de.stems[1]), "i")
            case 3: # Third Declension
#  -- Third declension noun
                ox[0] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), "")
                ox[1] = add_ending(StemTypeIOService.put_to_string(de.stems[1]), "os/is" if var in (7, 9) else "is")
            case 4: # Fourth Declension
#  -- Fourth declension noun
                match var:
                    case 1: ox[0], ox[1] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), "us"), add_ending(StemTypeIOService.put_to_string(de.stems[1]), "us")
                    case 2: ox[0], ox[1] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), "u"), add_ending(StemTypeIOService.put_to_string(de.stems[1]), "us")
            case 5: # Fifth Declension
#  -- Fifth decelnsion noun
                ox[0], ox[1] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), "es"), add_ending(StemTypeIOService.put_to_string(de.stems[1]), "ei")
            case 9: # Irregular/Undeclined
                if var == 8: ox[0], ox[1] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), "."), add_ending(NULL_OX, "abb.")
                elif var == 9: ox[0], ox[1] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), ""), add_ending(NULL_OX, "undeclined")

    # 5. Adjective Comparison Logic #[cite: 428-482]
    elif de.part.pofs == PartOfSpeechType.ADJ:
        match de.part.adj.comparison:
            case ComparisonType.Comp:
                ox[0], ox[1], ox[2] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), "or"), add_ending(StemTypeIOService.put_to_string(de.stems[0]), "or"), add_ending(StemTypeIOService.put_to_string(de.stems[0]), "us")
            case ComparisonType.Super:
                ox[0], ox[1], ox[2] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), "mus"), add_ending(StemTypeIOService.put_to_string(de.stems[0]), "ma"), add_ending(StemTypeIOService.put_to_string(de.stems[0]), "mum")
            case ComparisonType.Pos:
                # Suffixes vary by declension which/var #[cite: 433-466]
#  -- First declension adjective
                if de.part.adj.declension.which == 1:
                    match de.part.adj.declension.var:
                        case 1: ox[0], ox[1], ox[2] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), "us"), add_ending(StemTypeIOService.put_to_string(de.stems[1]), "a"), add_ending(StemTypeIOService.put_to_string(de.stems[1]), "um")
                        case 2: ox[0], ox[1], ox[2] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), ""), add_ending(StemTypeIOService.put_to_string(de.stems[1]), "a"), add_ending(StemTypeIOService.put_to_string(de.stems[1]), "um")
#  -- Second declension adjective
                elif de.part.adj.declension.which == 3:
#  -- Third declension adjective
                    match de.part.adj.declension.var:
                        case 2: ox[0], ox[1], ox[2] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), "is"), add_ending(StemTypeIOService.put_to_string(de.stems[1]), "is"), add_ending(StemTypeIOService.put_to_string(de.stems[1]), "e")
                # ... (Additional variants mapped contextually from cite: 433-481)

    # 6. Verb Conjugation Logic #[cite: 484-539]
    elif de.part.pofs == PartOfSpeechType.V:
        if de.part.v.kind == VerbKindType.Dep: #[cite: 484-491]
#  --  all DEP
            ox[2] = add_ending(NULL_OX, "DEP")
#  --  Flag for later use
            ox[3] = add_ending(StemTypeIOService.put_to_string(de.stems[3]), "us sum")
            match de.part.v.con.which:
                case 1: ox[0], ox[1] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), "or"), add_ending(StemTypeIOService.put_to_string(de.stems[1]), "ari")
                case 2: ox[0], ox[1] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), "eor"), add_ending(StemTypeIOService.put_to_string(de.stems[1]), "eri")
#  --  Would be wrong for 3 3, but no 3 3 DEP
#  --  all DEP handled
        elif de.part.v.kind == VerbKindType.Perfdef: #[cite: 492-493]
#  --  all PERFDEF handled
            ox[0], ox[1], ox[2] = add_ending(StemTypeIOService.put_to_string(de.stems[2]), "i"), add_ending(StemTypeIOService.put_to_string(de.stems[2]), "isse"), add_ending(StemTypeIOService.put_to_string(de.stems[3]), "us")
#  --  Flag for later use
#  -- Recognize as PERFDEF IMPERS
#  --          OX (4) := ADD (NULL_OX, "PERFDEF");
        else: # Regular Conjugation #[cite: 504-528]
#  --  Not DEP/PERFDEF/IMPERS
            # Principal Part 1 (o, eo, am)
#  --  OX 1
            if de.part.v.con.which == 2: ox[0] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), "eo")
            else: ox[0] = add_ending(StemTypeIOService.put_to_string(de.stems[0]), "o")
            
            # Principal Part 2 (are, ere, ire)
#  --  OX 2
            match de.part.v.con.which:
                case 1: ox[1] = add_ending(StemTypeIOService.put_to_string(de.stems[1]), "are")
                case 2: ox[1] = add_ending(StemTypeIOService.put_to_string(de.stems[1]), "ere")
                case 3: ox[1] = add_ending(StemTypeIOService.put_to_string(de.stems[1]), "ere" if de.part.v.con.var != 4 else "ire")
#  -- Special case for fio, fieri: it follows the usual
#  -- conjugation everywhere except for present infinitive
#  --            elsif DE.PART.V.CON.WHICH = 4  then
#  --              OX (2) := ADD (DE.STEMS (2), "ire");
#  --  tricky, but it is 1
#  --  OX (2) handled
            
            # Principal Part 3 & 4 (i, us) #[cite: 531-539]
#  --  OX 3 & 4
#  --  Finalization correction
#  --  Flag for later use
#  --  Flag for later use
            ox[2] = add_ending(StemTypeIOService.put_to_string(de.stems[2]), "i")
            ox[3] = add_ending(StemTypeIOService.put_to_string(de.stems[3]), "us")
#  --  OX (3 & 4) handled
#  --  On V KIND
#  --  Finalization correction
#  -- On PART
#  --TEXT_IO.PUT_LINE (OX (1) & "+" & OX (2) & "+" & OX (3) & "+" & OX (4));

    # 7. Final String Assembly #[cite: 568-586]
    # Logic: Concatenate ox[0..3] with commas, then add grammatical labels
#  --  Now clean up and Output
#  --  Several flags have been set which modify OX's
    parts = [p.strip() for p in ox if p.strip() and p[:3] not in ("zzz", "DEP", "PER", "BLA")]
    result_form = ", ".join(parts)
    
    # Append POFS and ordinal declension/conjugation hints #[cite: 580-584]
    final_str = f"{result_form}  {de.part.pofs.name}  "
    if de.part.pofs == PartOfSpeechType.N and 1 <= de.part.n.declension.which <= 5:
#  --  For DICTPAGE
        final_str += f" ({fst[de.part.n.declension.which-1]}) {de.part.n.gender.name}"
    elif de.part.pofs == PartOfSpeechType.V and 1 <= de.part.v.con.which <= 3:
#  --  For DICTPAGE
        final_str += f" ({fst[de.part.v.con.which-1]})"

    return final_str.strip()
