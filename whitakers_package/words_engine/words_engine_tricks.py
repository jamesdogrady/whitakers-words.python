from __future__ import annotations
from typing import Final, List, Optional, Tuple, TYPE_CHECKING
from pydantic import BaseModel, Field, ConfigDict
import logging
logger = logging.getLogger(__name__)

# --- Dependencies (Imported from previously migrated modules) ---
if TYPE_CHECKING:
    from ..dictionary_package import  ParseRecord
    from .words_engine.explanation_package import Explanations
    from .words_engine.word_package import WordPackageService

from ..inflections_package import MAX_MEANING_SIZE,PartOfSpeechType
from ..dictionary_package import  DictionaryKind
from ..latin_utils import StringsPackage
from .words_engine_trick_tables import TrickClass, Trick,  get_tricks_table, get_slur_tricks_table
from ..latin_utils.latin_utils_all_config import word_params
from .words_context import word_package

# --- Exceptions ---

class TricksError(Exception):
    """Base exception for the Tricks engine."""
    pass

# --- Migration Service ---

class TricksService:
    """
    Expert migration of Words_Engine.Tricks package to Python 3.12+.
    Handles morphological 'tricks' such as syncope, spelling variations, 
    and slur prefixes (e.g., 'ad' -> 'ac' before 'q').
    """

    def __init__(self, word_service: 'WordPackageService'):
        self.word_service = word_package

    def syncope(self, w: str, pa: List['ParseRecord'], pa_last: int, xp: 'Explanations') -> int:
        """
        Implementation of procedure Syncope.
        Identifies contracted/syncopated perfect verb forms through table-driven fragment replacement.
        """
        w_lower = w.lower()
        pa_save = pa_last

        def explain_syncope(explanatory_text: str, stat_text: str):
            xp.yyy_meaning = StringsPackage.head(explanatory_text, MAX_MEANING_SIZE)
            # A Put_Stat logging mechanism would go here

        # Format: (Fragments, Insert String, Chars Required After, ParseRecord Stem, Explanatory Text, Stat Text)
        # The Chars Required After closely emulates the bounds of Ada's 'reverse S'First .. S'Last - N' iteration.
        syncope_rules = [
            (["ii"], "v", 0, "Syncope  ii => ivi", 
             "Syncopated perfect ivi can drop 'v' without contracting vowel ", " SYNCOPE  ivi at "),
            (["as", "es", "is", "os"], "vi", 1, "Syncope   s => vis", 
             "Syncopated perfect often drops the 'v' and contracts vowel ", "SYNCOPE  vis at "),
            (["ar", "er", "or"], "ve", 1, "Syncope   r => v.r", 
             "Syncopated perfect often drops the 'v' and contracts vowel ", "SYNCOPE  ver at "),
            (["ier"], "v", 1, "Syncope  ier=>iver", 
             "Syncopated perfect often drops the 'v' and contracts vowel ", "SYNCOPE  ier at "),
            (["s", "x"], "is", 2, "Syncope s/x => +is", 
             "Syncopated perfect sometimes drops the 'is' after 's' or 'x' ", "SYNCOPEx/sis at ")
        ]
        
        # Inline import to avoid circular dependencies typical in Python words ports
        from ..dictionary_package import ParseRecord

        for fragments, insert_str, chars_after, stem_label, expl_text, stat_text in syncope_rules:
            for fragment in fragments:
                frag_len = len(fragment)
                
                # Loop backward over the string exactly as Ada does
                for i in range(len(w_lower) - frag_len - chars_after, -1, -1):
                    if w_lower[i:i+frag_len] == fragment:
                        
                        # Generate the intermediary trick ParseRecord
                        try:
                            syncope_pr = ParseRecord(stem=StringsPackage.head(stem_label, 18), d_k=DictionaryKind.Yyy)
                        except Exception:
                            # Fallback if Pydantic requires construct due to unpopulated fields
                            syncope_pr = ParseRecord.construct(stem=StringsPackage.head(stem_label, 18), d_k=DictionaryKind.Yyy)
                        
                        pa.append(syncope_pr)
                        
                        # Slice replacement: splice insert_str right after the starting character
                        new_w = w_lower[:i+1] + insert_str + w_lower[i+1:]
                        new_pa_last = self.word_service.word(new_w, pa)
                        
                        if new_pa_last > pa_save + 1:
                            # Verify if the newly generated parse resolves to a Perfect verb (Key=3)
                            last_pr = pa[-1]
                            is_verb = False
                            is_perfect = False
                            
                            ir = getattr(last_pr, 'ir', None)
                            if ir:
                                qual = getattr(ir, 'qual', None)
                                pofs = getattr(qual, 'pofs', None)
                                
                                # Handle both potential string and Enum comparisons
                                if pofs == PartOfSpeechType.V:
                                    is_verb = True
                                if getattr(ir, 'key', None) == 3:
                                    is_perfect = True
                                    
                            if is_verb and is_perfect:
                                explain_syncope(expl_text, stat_text)
                                return new_pa_last
                                
                        # Backtrack on failure to find a valid match
                        del pa[pa_save:]

        return pa_save

    def try_tricks(self, w: str, pa: List['ParseRecord'], pa_last: int, 
                   line_num: int, word_num: int, xp: 'Explanations') -> int:
        """
        Implementation of procedure Try_Tricks.
        Applies orthographic variations (e.g., 'ae' <-> 'e') to find dictionary matches.
        """
        pa_save = pa_last
        first_char = w[0].lower() if w else ''
        
        try:
            tt = get_tricks_table(first_char)
        except Exception:
            return pa_last

        from ..dictionary_package import ParseRecord

        for trick in tt:
            new_w = ""
            label = f"Word mod {trick.op.name}"
            
            match trick.op:
                case TrickClass.TC_FLIP_FLOP:
                    if w.startswith(trick.ff1):
                        new_w = trick.ff2 + w[len(trick.ff1):]
                        label = f"Word mod {trick.ff1}/{trick.ff2}"
                    elif w.startswith(trick.ff2):
                        new_w = trick.ff1 + w[len(trick.ff2):]
                        label = f"Word mod {trick.ff2}/{trick.ff1}"
                
                case TrickClass.TC_FLIP:
                    if w.startswith(trick.ff3):
                        new_w = trick.ff4 + w[len(trick.ff3):]
                        label = f"Word mod {trick.ff3}/{trick.ff4}"
                
                case TrickClass.TC_INTERNAL:
                    if trick.i1 in w:
                        new_w = w.replace(trick.i1, trick.i2, 1)
                        label = f"Word mod {trick.i1}/{trick.i2}"

            if new_w:
                try:
                    trick_pr = ParseRecord(stem=StringsPackage.head(label, 18), d_k='Xxx')
                except Exception:
                    trick_pr = ParseRecord.construct(stem=StringsPackage.head(label, 18), d_k='Xxx')
                
                pa.append(trick_pr)
                new_pa_last = self.word_service.word(new_w, pa)
                
                if new_pa_last > pa_save + 1:
                    xp.xxx_meaning = StringsPackage.head(f"TRICK {trick.op.name}; ", MAX_MEANING_SIZE)
                    return new_pa_last
                
                # Backtrack on failure
                del pa[pa_save:]

            # Prevent trying trick branches infinitely (maps Ada's loop max_val break logic)
            if pa_last > getattr(trick, 'max', getattr(trick, 'max_val', 0)):
                break

        return pa_last

    def try_slury(self, w: str, pa: List['ParseRecord'], pa_last: int, 
                  line_num: int, word_num: int, xp: 'Explanations') -> int:
        """
        Implementation of procedure Try_Slury.
        Handles prefixes that slur into the stem (e.g., 'ad-q' -> 'acq').
        """
        pa_save = pa_last
        first_char = w[0].lower() if w else ''
        
        try:
            tt = get_slur_tricks_table(first_char)
        except Exception:
            return pa_last

        from ..dictionary_package import ParseRecord

        for trick in tt:
            new_w = ""
            label = f"Slur {trick.op.name}"
            
            match trick.op:
                case TrickClass.TC_FLIP_FLOP:
                    if w.startswith(trick.ff1):
                        new_w = trick.ff2 + w[len(trick.ff1):]
                        label = f"Word mod {trick.ff1}/{trick.ff2}"
                    elif w.startswith(trick.ff2):
                        new_w = trick.ff1 + w[len(trick.ff2):]
                        label = f"Word mod {trick.ff2}/{trick.ff1}"
                
                case TrickClass.TC_FLIP:
                    if w.startswith(trick.ff3):
                        new_w = trick.ff4 + w[len(trick.ff3):]
                        label = f"Word mod {trick.ff3}/{trick.ff4}"
                
                case TrickClass.TC_SLUR:
                    # Emulates Ada's Slur mapping perfectly, managing 
                    # 1. Base input -> Slur (to check if base handles perfectly correctly)
                    # 2. Slurred Input -> Root Prefix (resolving a valid slurred document token)
                    prefix = str(getattr(trick, 's1', ''))
                    sl = len(prefix)
                    
                    if len(w) > sl:
                        if w.startswith(prefix) and w[sl] not in 'aeiouy':
                            new_w = prefix[:-1] + w[sl] + w[sl:]
                            label = f"Slur {prefix}/{prefix[:-1]}~"
                        
                        elif w.startswith(prefix[:-1]) and w[sl-1] == w[sl] and w[sl] not in 'aeiouy':
                            new_w = prefix + w[sl:]
                            label = f"Slur {prefix[:-1]}~/{prefix}"

            if new_w:
                try:
                    slur_pr = ParseRecord(stem=StringsPackage.head(label, 18), d_k='Xxx')
                except Exception:
                    slur_pr = ParseRecord.construct(stem=StringsPackage.head(label, 18), d_k='Xxx')
                    
                pa.append(slur_pr)
                new_pa_last = self.word_service.word(new_w, pa)
                
                if new_pa_last > pa_save + 1:
                    xp.xxx_meaning = StringsPackage.head(f"SLUR {trick.op.name}; ", MAX_MEANING_SIZE)
                    return new_pa_last
                    
                del pa[pa_save:]

            if pa_last > getattr(trick, 'max', getattr(trick, 'max_val', 0)):
                break

        return pa_last