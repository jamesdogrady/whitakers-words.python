from __future__ import annotations
from typing import Final, List, Optional, Tuple, TYPE_CHECKING
from pydantic import BaseModel, Field, ConfigDict
import logging
logger = logging.getLogger(__name__)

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

# --- Dependencies (Imported from previously migrated modules) ---
if TYPE_CHECKING:
    from ..dictionary_package import  ParseRecord
    from .words_engine.explanation_package import Explanations
    from .words_engine.word_package import WordPackageService


from ..inflections_package import MAX_MEANING_SIZE, PartOfSpeechType, InflectionRecord
from ..dictionary_package import DictionaryKind
from ..latin_utils import StringsPackage
from .words_engine_trick_tables import TrickClass, Trick, get_tricks_table, get_slur_tricks_table, ANY_TRICKS, MEDIAEVAL_TRICKS
from ..latin_utils.latin_utils_all_config import word_params, dev_params
from ..latin_utils.support_utils_developer_parameters import MdevType
from ..latin_utils.support_utils_word_parameters import ModeKind
from .words_engine_roman_numerals_package import RomanNumeralsService
from .words_context import word_package

# --- Exceptions ---

class TricksError(Exception):
    """Base exception for the Tricks engine."""
    pass

# --- Helper Functions ---

def is_a_vowel(c: str) -> bool:
    if not c:
        return False
    return c.lower() in 'aeiouy'

# --- Migration Service ---

class TricksService:
    """
    Expert migration of Words_Engine.Tricks package to Python 3.12+.
    Handles morphological 'tricks' such as syncope, spelling variations, 
    and slur prefixes.
    """

    def __init__(self, word_service: 'WordPackageService'):
        self.word_service = word_service
        # this is barely a class so just instantiate a new one.  It probably should be static only.
        self.roman_numerals = RomanNumeralsService()

    def roman_numerals(self, input_word: str, pa: List['ParseRecord'], pa_last: int, xp: 'Explanations') -> int:
        return self.roman_numerals.roman_numerals(input_word, pa, pa_last, xp)

    def syncope(self, w: str, pa: List['ParseRecord'], pa_last: int, xp: 'Explanations') -> int:
        s = w.lower()
        pa_save = pa_last

        def explain_syncope(explanatory_text: str, stat_text: str):
            xp.yyy_meaning = StringsPackage.head(explanatory_text, MAX_MEANING_SIZE)
            # Put_Stat logging mechanism integration would occur here

        from ..dictionary_package import ParseRecord

        #  --  Syncopated forms (see Gildersleeve and Lodge, 131)
        #  --  This one has to go first --  special for 3 4
        #  --  ivi  => ii ,  in perfect  (esp. for V 3 4)
        #  --  This is handled in WORDS as syncope
        #  --  It seems to appear in texts as alternative stems  ii and ivi
        # ivi => ii
        for i in range(len(s) - 2, -1, -1):
            if s[i:i+2] == "ii":
                try:
                    pr = ParseRecord(stem=StringsPackage.head("Syncope  ii => ivi", 18), d_k=DictionaryKind.Yyy)
                except Exception:
                    pr = ParseRecord.construct(stem=StringsPackage.head("Syncope  ii => ivi", 18), d_k=DictionaryKind.Yyy)
                pa.append(pr)
                pa_last += 1
                
                new_w = s[:i+1] + "v" + s[i+1:]
                logger.parse("syncope:  calling word %s",new_w)
                pa_last = self.word_service.word(new_w, pa)
                if pa_last > pa_save + 1:
                    break
            #  --  No luck, or it would have exited above
            pa_last = pa_save
            del pa[pa_save:]

        if (pa_last > pa_save + 1 and 
            getattr(pa[-1].ir.qual, 'pofs', None) == PartOfSpeechType.V and
            getattr(pa[-1].ir, 'key', None) == 3):
                #  --  Perfect system
                explain_syncope("Syncopated perfect ivi can drop 'v' without contracting vowel ", " SYNCOPE  ivi at ")
                return pa_last
        else:
            pa_last = pa_save
            del pa[pa_save:]

        #  -- avis => as, evis => es, ivis => is, ovis => os   in perfect
        #  --  Need isse
        # avis => as, evis => es, ivis => is, ovis => os
        for i in range(len(s) - 3, -1, -1):
            frag = s[i:i+2]
            if frag in ["as", "es", "is", "os"]:
                try:
                    pr = ParseRecord(stem=StringsPackage.head("Syncope   s => vis", 18), d_k=DictionaryKind.Yyy)
                except Exception:
                    pr = ParseRecord.construct(stem=StringsPackage.head("Syncope   s => vis", 18), d_k=DictionaryKind.Yyy)
                pa.append(pr)
                pa_last += 1
                
                new_w = s[:i+1] + "vi" + s[i+1:]
                logger.parse("syncope:  calling word %s",new_w)
                pa_last = self.word_service.word(new_w, pa)
                if pa_last > pa_save + 1:
                    #  --  Exit loop here if SYNCOPE found hit
                    break
            #  --  No luck, or it would have exited above
            pa_last = pa_save
            del pa[pa_save:]

        #  --  Loop over the resulting solutions
        if (pa_last > pa_save + 1 and 
            getattr(pa[-1].ir.qual, 'pofs', None) == PartOfSpeechType.V and
            getattr(pa[-1].ir, 'key', None) == 3):
                #  --  Perfect system
                explain_syncope("Syncopated perfect often drops the 'v' and contracts vowel ", "SYNCOPE  vis at ")
                return pa_last
        else:
            pa_last = pa_save
            del pa[pa_save:]

        #  --  end loop;   --  over resulting solutions
        #  -- aver => ar, ever => er, in perfect
        # aver => ar, ever => er, over => or
        for i in range(len(s) - 3, 0, -1):
            frag = s[i:i+2]
            if frag in ["ar", "er", "or"]:
                try:
                    pr = ParseRecord(stem=StringsPackage.head("Syncope   r => v.r", 18), d_k=DictionaryKind.Yyy)
                except Exception:
                    pr = ParseRecord.construct(stem=StringsPackage.head("Syncope   r => v.r", 18), d_k=DictionaryKind.Yyy)
                pa.append(pr)
                pa_last += 1
                
                new_w = s[:i+1] + "ve" + s[i+1:]
                logger.parse("syncope:  calling word %s",new_w)
                pa_last = self.word_service.word(new_w, pa)
                if pa_last > pa_save + 1:
                    break
            #  --  No luck, or it would have exited above
            pa_last = pa_save
            del pa[pa_save:]

        if (pa_last > pa_save + 1 and 
            getattr(pa[-1].ir.qual, 'pofs', None) == PartOfSpeechType.V and
            getattr(pa[-1].ir, 'key', None) == 3):
                #  --  Perfect system
                explain_syncope("Syncopated perfect often drops the 'v' and contracts vowel ", "SYNCOPE  ver at ")
                return pa_last
        else:
            pa_last = pa_save
            del pa[pa_save:]

        #  -- iver => ier,  in perfect
        # iver => ier
        for i in range(len(s) - 4, -1, -1):
            if s[i:i+3] == "ier":
                try:
                    pr = ParseRecord(stem=StringsPackage.head("Syncope  ier=>iver", 18), d_k=DictionaryKind.Yyy)
                except Exception:
                    pr = ParseRecord.construct(stem=StringsPackage.head("Syncope  ier=>iver", 18), d_k=DictionaryKind.Yyy)
                pa.append(pr)
                pa_last += 1
                
                new_w = s[:i+1] + "v" + s[i+1:]
                logger.parse("syncope:  calling word %s",new_w)
                pa_last = self.word_service.word(new_w, pa)
                if pa_last > pa_save + 1:
                    break
            #  --  No luck, or it would have exited above
            pa_last = pa_save
            del pa[pa_save:]

        if (pa_last > pa_save + 1 and 
            getattr(pa[-1].ir.qual, 'pofs', None) == PartOfSpeechType.V and
            getattr(pa[-1].ir, 'key', None) == 3):
                #  --  Perfect system
                explain_syncope("Syncopated perfect often drops the 'v' and contracts vowel ", "SYNCOPE  ier at ")
                return pa_last
        else:
            pa_last = pa_save
            del pa[pa_save:]

        #  --         -- sis => s, xis => x, in perfect
        # sis => s, xis => x
        for i in range(len(s) - 3, -1, -1):
            frag = s[i]
            if frag in ['s', 'x']:
                try:
                    pr = ParseRecord(stem=StringsPackage.head("Syncope s/x => +is", 18), d_k=DictionaryKind.Yyy)
                except Exception:
                    pr = ParseRecord.construct(stem=StringsPackage.head("Syncope s/x => +is", 18), d_k=DictionaryKind.Yyy)
                pa.append(pr)
                pa_last += 1
                
                new_w = s[:i+1] + "is" + s[i+1:]
                logger.parse("syncope:  calling word %s",new_w)
                pa_last = self.word_service.word(new_w, pa)
                if pa_last > pa_save + 1:
                    #  --  Exit loop here if SYNCOPE found hit
                    break
            #  --  No luck, or it would have exited above
            pa_last = pa_save
            del pa[pa_save:]

        #  --  Loop over the resulting solutions
        if (pa_last > pa_save + 1 and 
            getattr(pa[-1].ir.qual, 'pofs', None) == PartOfSpeechType.V and
            getattr(pa[-1].ir, 'key', None) == 3):
                #  --  Perfect system
                explain_syncope("Syncopated perfect sometimes drops the 'is' after 's' or 'x' ", "SYNCOPEx/sis at ")
                return pa_last
        else:
            pa_last = pa_save
            del pa[pa_save:]

        #  --  end loop;   --  over resulting solutions
        #  --  Just to clear the tries
        #try:
        #    pa.append(ParseRecord())
        #except Exception:
        #    pass
        return pa_last

    def _tword(self, w: str, pa: List['ParseRecord'], pa_last: int, xp: 'Explanations') -> int:
        pa_last = self.word_service.word(w, pa)
        pa_last = self.syncope(w, pa, pa_last, xp)
        return pa_last

    def try_tricks(self, w: str, pa: List['ParseRecord'], pa_last: int, line_num: int, word_num: int, xp: 'Explanations') -> int:
        #  --  Since the chances are 1/1000 that we have one,
        #  --  Ignore the possibility of two in the same word
        #  --  That is called lying with statistics
        s = w
        pa_save = pa_last
        from ..dictionary_package import ParseRecord

        def flip(x1: str, x2: str, explanation: str = "") -> int:
            #  --  At the beginning of Input word, replaces X1 by X2
            nonlocal pa_last
            if len(s) >= len(x1) + 1 and s.startswith(x1):
                try:
                    pr = ParseRecord(stem=StringsPackage.head(f"Word mod {x1}/{x2}", 18), d_k=DictionaryKind.Xxx)
                except Exception:
                    pr = ParseRecord.construct(stem=StringsPackage.head(f"Word mod {x1}/{x2}", 18), d_k=DictionaryKind.Xxx)
                pa.append(pr)
                pa_last += 1
                new_w = x2 + s[len(x1):]
                logger.parse("try_tricks flip:  calling tword %s",new_w)
                pa_last = self._tword(new_w, pa, pa_last, xp)
                
                if pa_last > pa_save + 1 and getattr(pa[pa_last - 2].ir.qual, 'pofs', None) != PartOfSpeechType.TACKON:
                    xp.xxx_meaning = StringsPackage.head(explanation or f"An initial '{x1}' may have replaced usual '{x2}'", MAX_MEANING_SIZE)
                    return pa_last
                
                pa_last = pa_save
                del pa[pa_save:]
            return pa_save

        def flip_flop(x1: str, x2: str, explanation: str = "") -> int:
            #  --  At the beginning of Input word, replaces X1 by X2 - then X2 by X1
            #  --  To be used only when X1 and X2 start with the same letter because
            #  --  it will be called from a point where the first letter is
            #  --  established
            nonlocal pa_last
            if len(s) >= len(x1) + 1 and s.startswith(x1):
                try:
                    pr = ParseRecord(stem=StringsPackage.head(f"Word mod {x1}/{x2}", 18), d_k=DictionaryKind.Xxx)
                except Exception:
                    pr = ParseRecord.construct(stem=StringsPackage.head(f"Word mod {x1}/{x2}", 18), d_k=DictionaryKind.Xxx)
                pa.append(pr)
                pa_last += 1
                new_w = x2 + s[len(x1):]
                logger.parse("try_tricks flip_flop:  calling tword %s",new_w)
                pa_last = self._tword(new_w, pa, pa_last, xp)
                
                if pa_last > pa_save + 1 and getattr(pa[pa_last - 2].ir.qual, 'pofs', None) != PartOfSpeechType.TACKON:
                    xp.xxx_meaning = StringsPackage.head(explanation or f"An initial '{x1}' may be rendered by '{x2}'", MAX_MEANING_SIZE)
                    return pa_last
                pa_last = pa_save
                del pa[pa_save:]
            
            if len(s) >= len(x2) + 1 and s.startswith(x2):
                try:
                    pr = ParseRecord(stem=StringsPackage.head(f"Word mod {x2}/{x1}", 18), d_k=DictionaryKind.Xxx)
                except Exception:
                    pr = ParseRecord.construct(stem=StringsPackage.head(f"Word mod {x2}/{x1}", 18), d_k=DictionaryKind.Xxx)
                pa.append(pr)
                pa_last += 1
                new_w = x1 + s[len(x2):]
                logger.parse("try_tricks flip_flop:  calling tword %s",new_w)
                pa_last = self._tword(new_w, pa, pa_last, xp)
                
                if pa_last > pa_save + 1 and getattr(pa[pa_last - 2].ir.qual, 'pofs', None) != PartOfSpeechType.TACKON:
                    xp.xxx_meaning = StringsPackage.head(explanation or f"An initial '{x2}' may be rendered by '{x1}'", MAX_MEANING_SIZE)
                    return pa_last
                pa_last = pa_save
                del pa[pa_save:]
            return pa_save

        def internal(x1: str, x2: str, explanation: str = "") -> int:
            #  --  Replaces X1 with X2 anywhere in word and tries it for validity
            nonlocal pa_last
            for i in range(len(s) - len(x1) + 1):
                if s[i:i+len(x1)] == x1:
                    try:
                        pr = ParseRecord(stem=StringsPackage.head(f"Word mod {x1}/{x2}", 18), d_k=DictionaryKind.Xxx)
                    except Exception:
                        pr = ParseRecord.construct(stem=StringsPackage.head(f"Word mod {x1}/{x2}", 18), d_k=DictionaryKind.Xxx)
                    pa.append(pr)
                    pa_last += 1
                    new_w = s[:i] + x2 + s[i+len(x1):]
                    logger.parse("try_tricks internal:  calling tword %s",new_w)
                    pa_last = self._tword(new_w, pa, pa_last, xp)
                    
                    if pa_last > pa_save + 1 and getattr(pa[pa_last - 2].ir.qual, 'pofs', None) != PartOfSpeechType.TACKON:
                        xp.xxx_meaning = StringsPackage.head(explanation or f"An internal '{x1}' might be rendered by '{x2}'", MAX_MEANING_SIZE)
                        return pa_last
                    
                    pa_last = pa_save
                    del pa[pa_save:]
            return pa_save

        def adj_terminal_iis() -> int:
            nonlocal pa_last
            #  --  Terminal 'is'
            if len(s) > 3 and s[-2:] == "is":
                try:
                    pr = ParseRecord(stem=StringsPackage.head("Word mod iis -> is", 18), d_k=DictionaryKind.Xxx)
                except Exception:
                    pr = ParseRecord.construct(stem=StringsPackage.head("Word mod iis -> is", 18), d_k=DictionaryKind.Xxx)
                pa.append(pr)
                pa_last += 1
                new_w = s[:-2] + "iis"
                logger.parse("try_tricks adj_terminal_iis:  calling word %s",new_w)
                pa_last = self.word_service.word(new_w, pa)
                
                if pa_last > pa_save + 1:
                    i = pa_last - 1
                    while i > pa_save:
                        rec = pa[i]
                        # Filter down to ADJ 1 1 DAT/ABL P
                        qual = getattr(rec.ir, 'qual', None)
                        if getattr(qual, 'pofs', None) == PartOfSpeechType.ADJ:
                            adj_rec = getattr(qual, 'adj', None)
                            if adj_rec and getattr(adj_rec.declension, 'which', 0) == 1 and getattr(adj_rec.declension, 'var', 0) == 1:
                                case_val = getattr(adj_rec, 'case', None)
                                num_val = getattr(adj_rec, 'number', None)
                                if (case_val == getattr(CaseType, 'Dat', None) or case_val == getattr(CaseType, 'Abl', None)) and num_val == getattr(NumberType, 'P', None):
                                    #  --  Only for ADJ 1 1 DAT/ABL P
                                    i -= 1
                                    continue
                        # Remove invalid entries
                        del pa[i]
                        pa_last -= 1
                        i -= 1

                if pa_last > pa_save + 1:
                    xp.xxx_meaning = StringsPackage.head("A Terminal 'iis' on ADJ 1 1 DAT/ABL P might drop 'i'", MAX_MEANING_SIZE)
                    return pa_last
                pa_last = pa_save
                del pa[pa_save:]
            return pa_save
            
        def double_consonants() -> int:
            #  --  Medieval often replaced a classical doubled consonant with single
            #  --  The problem is to take possible medieval words
            #  --  and double (all) (isolated) consonants
            nonlocal pa_last
            #  --  probably don't need to go to end
            for i in range(1, len(s) - 1):
                if not is_a_vowel(s[i]) and is_a_vowel(s[i-1]) and is_a_vowel(s[i+1]):
                    try:
                        pr = ParseRecord(stem=StringsPackage.head(f"Word mod {s[i]} -> {s[i]}{s[i]}", 18), d_k=DictionaryKind.Xxx)
                    except Exception:
                        pr = ParseRecord.construct(stem=StringsPackage.head(f"Word mod {s[i]} -> {s[i]}{s[i]}", 18), d_k=DictionaryKind.Xxx)
                    pa.append(pr)
                    pa_last += 1
                    new_w = s[:i+1] + s[i] + s[i+1:]
                    logger.parse("try_tricks double_consonants:  calling tword %s",new_w)
                    pa_last = self._tword(new_w, pa, pa_last, xp)
                    
                    if pa_last > pa_save + 1 and getattr(pa[pa_last - 2].ir.qual, 'pofs', None) != PartOfSpeechType.TACKON:
                        xp.xxx_meaning = StringsPackage.head("A doubled consonant may be rendered by just the single MEDIEVAL", MAX_MEANING_SIZE)
                        return pa_last
                    pa_last = pa_save
                    del pa[pa_save:]
            return pa_save

        def two_words() -> int:
            #  --  This procedure examines the word to determine if it is made up
            #  --  of two separate inflectted words
            #  --  They are usually an adjective and a noun or two nouns
            nonlocal pa_last
            #  --if S (S'FIRST) /= 'q'  then    --  qu words more complicated
            if len(s) < 5:
                #  --  Don't try on too short words
                return pa_save
                
            #  --  Smallest is re-publica, but that killed by PREFIX, meipsum
            for i in range(2, len(s) - 2):
                try:
                    pr = ParseRecord(stem=StringsPackage.head("Two words", 18), d_k=DictionaryKind.Xxx)
                except Exception:
                    pr = ParseRecord.construct(stem=StringsPackage.head("Two words", 18), d_k=DictionaryKind.Xxx)
                pa.append(pr)
                pa_last += 1
                
                # Check first word
                save_syncope = dev_params.get_mdev_flag(MdevType.Do_Syncope)
                if save_syncope:
                    dev_params.set_mdev_flag(MdevType.Do_Syncope, False)
                logger.parse("try_tricks two_words:  calling word %s",s[:i])
                pa_last = self.word_service.word(s[:i], pa)
                if save_syncope:
                    dev_params.set_mdev_flag(MdevType.Do_Syncope, True)
                    
                if pa_last > pa_save + 1:
                    i_mid = i
                    # Check second word
                    #  --  Now for second word
                    try:
                        sep_pr = ParseRecord()
                    except Exception:
                        sep_pr = ParseRecord.construct()
                    pa.append(sep_pr)
                    pa_last += 1
                    pa_second = pa_last
                    
                    if save_syncope:
                        dev_params.set_mdev_flag(MdevType.Do_Syncope, False)
                    pa_last = self.word_service.word(s[i_mid:], pa)
                    if save_syncope:
                        dev_params.set_mdev_flag(MdevType.Do_Syncope, True)
                        
                    #  --  No + 1 since XXX taken care of above
                    if pa_last > pa_second and getattr(pa[pa_last - 2].ir.qual, 'pofs', None) != PartOfSpeechType.TACKON:
                        #  --  Should check that cases correspond
                        #  --  Clear out any non-NUM if we are in TRIM
                        xp.xxx_meaning = StringsPackage.head(f"May be 2 words combined ({s[:i_mid]}+{s[i_mid:]}) If not obvious, probably incorrect", MAX_MEANING_SIZE)
                        return pa_last
                        
                pa_last = pa_save
                del pa[pa_save:]
            #  --  No success, so reset to clear the TRICK PA
            #  --  I could try to check cases/gender/number for matches
            #  --  Discard all that do not have a match
            #  --  ADJ, N, NUM
            #  --  But that is probably being too pedantic for a case which may be
            #  --  sloppy
            return pa_save

        #  -- FIXME: next two declarations (Finished and Iter_Tricks) duplicated
        #  -- entirely, pending reintegration
        def iter_tricks(tt: List[Trick]) -> bool:
            nonlocal pa_last
            for trick in tt:
                match trick.op:
                    case TrickClass.TC_FLIP_FLOP:
                        if flip_flop(trick.ff1, trick.ff2) > pa_save: return True
                    case TrickClass.TC_FLIP:
                        if flip(trick.ff3, trick.ff4) > pa_save: return True
                    case TrickClass.TC_INTERNAL:
                        if internal(trick.i1, trick.i2) > pa_save: return True
                    case TrickClass.TC_SLUR:
                        pass
                if pa_last > getattr(trick, 'max_val', 0):
                    return True
            return False

        #  --  These things might be genericized, at least the PA (1) assignments
        #  --TEXT_IO.PUT_LINE ("TRICKS called");
        #  --  If there is no satisfaction from above, we will try further
        first_char = s[0].lower() if s else ''
        
        #  --  case on first letter
        # 'i' exception check
        if first_char == 'i' and len(s) > 1 and s.startswith("is"):
            #  -- for some forms of eo the stem "i" grates with an "is .. ." ending
            try:
                pr = ParseRecord(stem=StringsPackage.head("Word mod is => iis", 18), d_k=DictionaryKind.Xxx)
            except Exception:
                pr = ParseRecord.construct(stem=StringsPackage.head("Word mod is => iis", 18), d_k=DictionaryKind.Xxx)
            pa.append(pr)
            pa_last += 1
            pa_last = self._tword("i" + s, pa, pa_last, xp)
            
            if pa_last > pa_save + 1 and getattr(pa[pa_last - 2].ir.qual, 'pofs', None) != PartOfSpeechType.TACKON:
                last_pr = pa[pa_last - 1]
                if getattr(last_pr.ir.qual, 'pofs', None) == PartOfSpeechType.V and getattr(last_pr.ir.qual.verb.con, 'which', 0) == 6 and getattr(last_pr.ir.qual.verb.con, 'var', 0) == 1:
                    #  --    Check it is V 6 1 eo
                    xp.xxx_meaning = StringsPackage.head("Some forms of eo stem 'i' grates with an 'is .. .' ending, so 'is' -> 'iis' ", MAX_MEANING_SIZE)
                    return pa_last
            pa_last = pa_save
            del pa[pa_save:]

        logger.parse("try_tricks:  tricks_table")
        try:
            tt = get_tricks_table(first_char)
            if iter_tricks(tt): return pa_last
        except Exception:
            pass

        logger.parse("try_tricks:  ANY_TRICKS")
        if iter_tricks(ANY_TRICKS): return pa_last
        
        logger.parse("try_tricks:  adj_terminal_iis")
        if adj_terminal_iis() > pa_save: return pa_last

        #  ---------------------------------------------------------------
        logger.parse("try_tricks:  mediaeval tricks")
        if dev_params.get_mdev_flag(MdevType.Do_Medieval_Tricks):
            #  --      Medieval  ->  Classic
            if iter_tricks(MEDIAEVAL_TRICKS): return pa_last
            if double_consonants() > pa_save: return pa_last

        #  --  Medieval Tricks
        #  ---------------------------------------------------------------
        # Two Words Check
        logger.parse("try_tricks:  Two words")
        is_capitalized = s.istitle() # Emulates capital check
        if not (word_params.get_flag(ModeKind.IGNORE_UNKNOWN_NAMES.name) and is_capitalized):
            #  --  Don't try on Names
            if dev_params.get_mdev_flag(MdevType.Do_Two_Words):
                logger.parse("try_tricks:  two_words")
                if two_words() > pa_save: return pa_last

        #  --  It could be an improperly formed Roman Numeral
        # Roman Numerals Check
        logger.parse("try_tricks:  Roman numerals")
        if self.roman_numerals.only_roman_digits(w):
            try:
                pr_bad = ParseRecord(stem=StringsPackage.head("Bad Roman Numeral?", 18), d_k=DictionaryKind.Xxx)
                pr_num = ParseRecord(stem=StringsPackage.head(w, 18), d_k=DictionaryKind.Rrr)
            except Exception:
                pr_bad = ParseRecord.construct(stem=StringsPackage.head("Bad Roman Numeral?", 18), d_k=DictionaryKind.Xxx)
                pr_num = ParseRecord.construct(stem=StringsPackage.head(w, 18), d_k=DictionaryKind.Rrr)
                
            pa.append(pr_bad)
            pa.append(pr_num)
            pa_last += 2
            
            val = self.roman_numerals.bad_roman_number(w)
            xp.rrr_meaning = StringsPackage.head(f"{val}  as ill-formed ROMAN NUMERAL?;", MAX_MEANING_SIZE)
            return pa_last

        #  --  I want to ignore anything that happens in TRICKS
        #  --  Just to clear the tries
        #  --  ERROR_FILE,
        return pa_last

    def try_slury(self, w: str, pa: List['ParseRecord'], pa_last: int, line_num: int, word_num: int, xp: 'Explanations') -> int:
        #  --  Since the chances are 1/1000 that we have one,
        #  --  Ignore the possibility of two in the same word
        #  --  That is called lying with statistics
        s = w
        pa_save = pa_last
        from ..dictionary_package import ParseRecord

        def tword_no_prefix(w_sub: str, pa_list: List['ParseRecord'], p_last: int) -> int:
            save_use_prefixes = dev_params.get_mdev_flag(MdevType.Use_Prefixes)
            dev_params.set_mdev_flag(MdevType.Use_Prefixes, False)
            p_last = self.word_service.word(w_sub, pa_list)
            p_last = self.syncope(w_sub, pa_list, p_last, xp)
            dev_params.set_mdev_flag(MdevType.Use_Prefixes, save_use_prefixes)
            return p_last

        def flip(x1: str, x2: str, explanation: str = "") -> int:
            #  --  At the beginning of Input word, replaces X1 by X2
            nonlocal pa_last
            if len(s) >= len(x1) + 1 and s.startswith(x1):
                try:
                    pr = ParseRecord(stem=StringsPackage.head(f"Word mod {x1}/{x2}", 18), d_k=DictionaryKind.Xxx)
                except Exception:
                    pr = ParseRecord.construct(stem=StringsPackage.head(f"Word mod {x1}/{x2}", 18), d_k=DictionaryKind.Xxx)
                pa.append(pr)
                pa_last += 1
                new_w = x2 + s[len(x1):]
                logger.parse("try_slury flip:  calling tword_no_prefix %s",new_w)
                pa_last = tword_no_prefix(new_w, pa, pa_last)
                
                if pa_last > pa_save + 1 and getattr(pa[pa_last - 2].ir.qual, 'pofs', None) != PartOfSpeechType.TACKON:
                    xp.xxx_meaning = StringsPackage.head(explanation or f"An initial '{x1}' may be rendered by '{x2}'", MAX_MEANING_SIZE)
                    return pa_last
                pa_last = pa_save
                del pa[pa_save:]
            return pa_save

        def flip_flop(x1: str, x2: str, explanation: str = "") -> int:
            #  --  At the beginning of Input word, replaces X1 by X2 - then X2 by X1
            #  --  To be used only when X1 and X2 start with the same letter because
            #  --  it will be called from a point where the first letter is
            #  --  established
            nonlocal pa_last
            if len(s) >= len(x1) + 1 and s.startswith(x1):
                try:
                    pr = ParseRecord(stem=StringsPackage.head(f"Word mod {x1}/{x2}", 18), d_k=DictionaryKind.Xxx)
                except Exception:
                    pr = ParseRecord.construct(stem=StringsPackage.head(f"Word mod {x1}/{x2}", 18), d_k=DictionaryKind.Xxx)
                pa.append(pr)
                pa_last += 1
                new_w = x2 + s[len(x1):]
                logger.parse("try_slury flip:  calling tword_no_prefix %s",new_w)
                pa_last = tword_no_prefix(new_w, pa, pa_last)
                
                if pa_last > pa_save + 1 and getattr(pa[pa_last - 2].ir.qual, 'pofs', None) != PartOfSpeechType.TACKON:
                    xp.xxx_meaning = StringsPackage.head(explanation or f"An initial '{x1}' may be rendered by '{x2}'", MAX_MEANING_SIZE)
                    return pa_last
                pa_last = pa_save
                del pa[pa_save:]
                
            if len(s) >= len(x2) + 1 and s.startswith(x2):
                try:
                    pr = ParseRecord(stem=StringsPackage.head(f"Word mod {x2}/{x1}", 18), d_k=DictionaryKind.Xxx)
                except Exception:
                    pr = ParseRecord.construct(stem=StringsPackage.head(f"Word mod {x2}/{x1}", 18), d_k=DictionaryKind.Xxx)
                pa.append(pr)
                pa_last += 1
                new_w = x1 + s[len(x2):]
                logger.parse("try_slury flip:  calling tword_no_prefix %s",new_w)
                pa_last = tword_no_prefix(new_w, pa, pa_last)
                
                if pa_last > pa_save + 1 and getattr(pa[pa_last - 2].ir.qual, 'pofs', None) != PartOfSpeechType.TACKON:
                    xp.xxx_meaning = StringsPackage.head(explanation or f"An initial '{x2}' may be rendered by '{x1}'", MAX_MEANING_SIZE)
                    return pa_last
                pa_last = pa_save
                del pa[pa_save:]
            return pa_save

        def slur(x1: str, explanation: str = "") -> int:
            nonlocal pa_last
            sl = len(x1)
            if len(s) >= sl + 1:
                if s.startswith(x1) and not is_a_vowel(s[sl]):
                    #  --  Initial  X1
                    try:
                        pr = ParseRecord(stem=StringsPackage.head(f"Slur {x1}/{x1[:sl-1]}~", 18), d_k=DictionaryKind.Xxx)
                    except Exception:
                        pr = ParseRecord.construct(stem=StringsPackage.head(f"Slur {x1}/{x1[:sl-1]}~", 18), d_k=DictionaryKind.Xxx)
                    pa.append(pr)
                    pa_last += 1
                    
                    new_w = x1[:sl-1] + s[sl] + s[sl:]
                    logger.parse("try_slury slur:  calling tword_no_prefix %s %s %s",new_w,s,x1)
                    pa_last = tword_no_prefix(new_w, pa, pa_last)
                    
                    if pa_last > pa_save + 1 and getattr(pa[pa_last - 2].ir.qual, 'pofs', None) != PartOfSpeechType.TACKON:
                        xp.xxx_meaning = StringsPackage.head(explanation or f"An initial '{x1}' may be rendered by {x1[:sl-1]}~", MAX_MEANING_SIZE)
                        return pa_last
                    pa_last = pa_save
                    del pa[pa_save:]
                    
                elif s.startswith(x1[:sl-1]) and s[sl-1] == s[sl] and not is_a_vowel(s[sl]):
                    #  --  double letter
                    try:
                        pr = ParseRecord(stem=StringsPackage.head(f"Slur {x1[:sl-1]}~/{x1}", 18), d_k=DictionaryKind.Xxx)
                    except Exception:
                        pr = ParseRecord.construct(stem=StringsPackage.head(f"Slur {x1[:sl-1]}~/{x1}", 18), d_k=DictionaryKind.Xxx)
                    pa.append(pr)
                    pa_last += 1
                    
                    new_w = x1 + s[sl:]    
                    logger.parse("try_slury slur:  calling tword_no_prefix %s",new_w)
                    pa_last = tword_no_prefix(new_w, pa, pa_last)
                    
                    if pa_last > pa_save + 1 and getattr(pa[pa_last - 2].ir.qual, 'pofs', None) != PartOfSpeechType.TACKON:
                        xp.xxx_meaning = StringsPackage.head(explanation or f"An initial '{x1[:sl-1]}~' may be rendered by {x1}", MAX_MEANING_SIZE)
                        return pa_last
                    pa_last = pa_save
                    del pa[pa_save:]
            return pa_save

        #  -- FIXME: next two declarations (Finished and Iter_Tricks) duplicated
        #  -- entirely, pending reintegration
        def iter_tricks(tt: List[Trick]) -> bool:
            nonlocal pa_last
            for trick in tt:
                match trick.op:
                    case TrickClass.TC_FLIP_FLOP:
                        if flip_flop(trick.ff1, trick.ff2) > pa_save: return True
                    case TrickClass.TC_FLIP:
                        if flip(trick.ff3, trick.ff4) > pa_save: return True
                    case TrickClass.TC_INTERNAL:
                        pass # Internal not used in Slur
                    case TrickClass.TC_SLUR:
                        if slur(trick.s1) > pa_save: return True
                        
                if pa_last > getattr(trick, 'max_val', 0):
                    return True
            return False

        #  --XXX_MEANING := NULL_MEANING_TYPE;
        #  --  If there is no satisfaction from above, we will try further
        first_char = s[0].lower() if s else ''
        if first_char in ['a', 'c', 'i', 'n', 'o', 'q', 's']:
            #  --  if on first letter
            try:
                tt = get_slur_tricks_table(first_char)
                if iter_tricks(tt):
                    return pa_last
            except Exception:
                pass
                
        #  --  I want to ignore anything that happens in SLURY
        #  --  Just to clear the tries
        #  --  ERROR_FILE,
        return pa_last
