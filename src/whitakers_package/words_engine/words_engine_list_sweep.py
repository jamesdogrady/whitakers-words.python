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
from typing import Final, List, Optional, Tuple
from pydantic import BaseModel, Field, ConfigDict
import logging

# --- Dependencies (Imported from previously migrated modules) ---
from ..inflections_package import (
    PartOfSpeechType, 
    InflectionRecord, 
    FrequencyType,
    DecnRecord,
    QualityRecordIOService,
    AgeType,
    NumberType,
    CaseType,
    MoodType,
    VerbKindType,
    VoiceType,
    TenseType
)
from ..inflections_package import QualityRecord
from ..dictionary_package import ParseRecord,DictionaryKind
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import DictionaryEntry
from .words_context import word_package
from ..latin_utils.latin_utils_all_config import word_params,dev_params
from ..latin_utils import MdevType

logger = logging.getLogger(__name__)

# --- Migration Service ---

class ListSweepService:
    """
    Expert migration of Words_Engine.List_Sweep.
    Provides post-parse refinement logic to compress the parse array and 
    normalize specific morphological categories.
    """
    trimmed = False;
    
    @staticmethod 
    def set_trimmed(val: bool) :
        ListSweepService.trimmed = val

    @staticmethod 
    def get_trimmed() -> bool:
        return ListSweepService.trimmed



    @staticmethod
    def allowed_stem(pr: ParseRecord, dict_service: Any) -> bool:
        #  --  modify as necessary and return it
        allowed = True

        #  -- TEXT_IO.PUT ("ALLOWED? >");
        #  -- PARSE_RECORD_IO.PUT (PR);
        #  -- TEXT_IO.NEW_LINE;
        #  -- FIXME: duplicates (commented) code below
        if pr.d_k not in (DictionaryKind.General, DictionaryKind.Special, DictionaryKind.Local):
            return True

        de = word_package.read_dictionary_entry(pr.d_k, pr.mnpc)
        if not de:
            return False

        # the port uses getattr because it doesn't trust object types.  
        # this leads to in my view overly complex code.
        if not isinstance(pr.ir.qual,QualityRecord) :
            return False;
        pofs = pr.ir.qual.pofs

        #  --  NOUN CHECKS
        if pofs == PartOfSpeechType.N:
            if dev_params.get_mdev_flag(MdevType.For_Word_List_Check):
                noun_case = pr.ir.qual.noun.case
                noun_num = pr.ir.qual.noun.number
                # Assuming Nom=1, S=1, P=2 mapping based on standard inflections
                # in teh ADA, the else case won't be true if the if cas is true.
                if CaseType.Nom <= noun_case  and NumberType.S <= noun_num :
                    allowed = True
                elif CaseType.Nom <= noun_case  and noun_num == NumberType.P:
                    allowed = False
                    mean_str = getattr(de, 'mean', "")
                    if "pl." in mean_str:
                        allowed = True
                else:
                    allowed = False

        elif pofs == PartOfSpeechType.ADJ:
            if dev_params.get_mdev_flag(MdevType.For_Word_List_Check):
                adj_case = pr.ir.qual.adj.case
                adj_num = pr.ir.qual.adj.number
                adj_gen = pr.ir.qual.adj.gender
                allowed = (adj_case >= 1) and (adj_num >= 1) and (adj_gen >= 1)

        #  --  VERB CHECKS
        elif pofs == PartOfSpeechType.V:
            #  --TEXT_IO.PUT ("VERB  ");
            stem_val = pr.stem.strip().lower()
            verb_con = pr.ir.qual.verb.con
            verb_tvm = pr.ir.qual.verb.tense_voice_mood
            verb_per = pr.ir.qual.verb.person
            verb_num = pr.ir.qual.verb.number
            
            # Check for Verb 3 1 dic/duc/fac/fer shortened imperative
            #  --  Check for Verb 3 1  dic/duc/fac/fer shortened imperative
            #  --  See G&L 130.5
            if verb_con == DecnRecord(which=3, var=1) and verb_tvm.mood == MoodType.Imp and verb_per == 2 and verb_num == NumberType.S:
                #  --  For this special case
                if pr.ir.ending.size == 0:
                    if len(stem_val) >= 3:
                        last_three = stem_val[-3:]
                        if last_three not in ("dic", "duc", "fac", "fer"):
                            allowed = False
                    else:
                        allowed = False

            # Check Verb Imperative permitted person
            #  --  Check for Verb Imperative being in permitted person
            if verb_tvm.mood  == MoodType.Imp:
                tense = verb_tvm.tense
                if not ((tense == TenseType.Pres and verb_per == 2) or 
                        (tense == TenseType.Fut and verb_per in (2, 3))):
                    allowed = False

            v_kind = de.part.v.kind
            
            # Check Impersonal
            #  --  Check for V IMPERS and demand that only 3rd person
            if v_kind == VerbKindType.Impers and verb_per != 3:
                allowed = False

            # Check Deponent Passive
            #  --  Check for V DEP    and demand PASSIVE
            if v_kind == VerbKindType.Dep:
                #  --TEXT_IO.PUT ("DEP  ");
                if verb_tvm.voice == VoiceType.Active and verb_tvm.mood == MoodType.Inf and verb_tvm.tense == TenseType.Fut:
                    #  --TEXT_IO.PUT ("PASSIVE  ");
                    allowed = True
                elif verb_tvm.voice == VoiceType.Active and verb_tvm.mood in (MoodType.Ind, MoodType.Sub, MoodType.Imp, MoodType.Inf):
                    #  --TEXT_IO.PUT ("ACTIVE  ");
                    allowed = False

            # Check Semi-Deponent
            #  --  Check for V SEMIDEP    and demand PASSIVE ex Perf
            if v_kind == VerbKindType.Semidep:
                if verb_tvm.mood in (MoodType.Ind, MoodType.Sub, MoodType.Imp):
                    voice = verb_tvm.voice
                    tense = verb_tvm.tense
                    if (voice == VoiceType.Passive and tense in (TenseType.Pres, TenseType.Impf, TenseType.Fut)) or (voice == VoiceType.Active and tense in (TenseType.Perf, TenseType.Plup, TenseType.Futp)):
                        allowed = False

            if dev_params.get_mdev_flag(MdevType.For_Word_List_Check):
                if verb_per == 1 and verb_num == 1:
                    allowed = (verb_tvm.tense == TenseType.Pres and verb_tvm.voice == VoiceType.Active and verb_tvm.mood == MoodType.Ind) and (v_kind in (VerbKindType.X, VerbKindType.Trans, VerbKindType.Intrans, VerbKindType.Dep, VerbKindType.Semidep, VerbKindType.Perfdef))
                elif v_kind == VerbKindType.Impers:
                    allowed = (verb_per == 3 and verb_num == 1 and verb_tvm.tense == TenseType.Pres and verb_tvm.voice == VoiceType.Active and verb_tvm.mood == MoodType.Ind)
                else:
                    allowed = False

        #  --  Non parts
        if dev_params.get_mdev_flag(MdevType.For_Word_List_Check):
            if pofs in (PartOfSpeechType.VPAR, PartOfSpeechType.SUPINE):
                allowed = False

        logger.parse(f"allowed_stems.allowed {str(pr)}, {allowed}")
        return allowed

    #  -- FIXME: Pa is effectively passed in twice; Sl is often a slice of Pa
    @classmethod
    def order_parse_array(cls, pa: List[ParseRecord], start_idx: int, end_idx: int, dict_service: Any) -> int:
        if end_idx <= start_idx:
            return 0
            
        sl_last_initial = end_idx - start_idx
        sl_last = sl_last_initial

        def depr(pr: ParseRecord) -> DictionaryEntry:
            #  -- TEXT_IO.PUT ("DEPR  ");
            #  -- PARSE_RECORD_IO.PUT (PR);
            #  -- TEXT_IO.NEW_LINE;
            #  -- FIXME: duplicates (commented) code above
            if pr.mnpc == 0:
                return None
            if pr.d_k in (DictionaryKind.General, DictionaryKind.Special, DictionaryKind.Local):
                #  --if PR.MNPC /= OMNPC  then
                #  --OMNPC := PR.MNPC;
                #  --ODE := DE;
                #  --else
                #  --DE := ODE;
                #  --end if;
                return word_package.read_dictionary_entry(pr.d_k, pr.mnpc)
            elif pr.d_k == DictionaryKind.Unique:
                return word_package.uniques.uniques_de[pr.mnpc]
            return None

        def quality_less_than(left: 'QualityRecord', right: 'QualityRecord') -> bool:
            if (left.pofs == right.pofs and 
            left.pofs == PartOfSpeechType.PRON and 
            left.pron.declension.which == 1):
                return left.pron.declension.var < right.pron.declension.var
            # calls the base compare on QR
            return left < right

        def quality_equ(left: 'QualityRecord', right: 'QualityRecord') -> bool:
            if (left.pofs == right.pofs and 
                left.pofs == PartOfSpeechType.PRON and 
                left.pron.declension.which == 1):
                return left.pron.declension.var == right.pron.declension.var
            # calls the base compare on QR
            return left == right

        def compare(l: ParseRecord, r: ParseRecord) -> bool:
            #  --  Maybe <   =  on PR.STEM  -  will have to make up "<"
            #  --  Actually STEM and PART  --  and check that later in print
            l_dk_val = getattr(l.d_k, 'value', 0)
            r_dk_val = getattr(r.d_k, 'value', 0)
            
            if r_dk_val > l_dk_val: return True
            #  --  Let DICT.LOC list first
            if r_dk_val == l_dk_val and r.mnpc < l.mnpc: return True
            
            if r_dk_val == l_dk_val and r.mnpc == l.mnpc:
                # Mocking Inflections_Package."<"
                # If equal qual, check meaning
                l_qual_val = l.ir.qual
                r_qual_val = r.ir.qual
                if quality_less_than(r_qual_val,l_qual_val) :
                    return True;
                
                if quality_equ(l_qual_val,r_qual_val) :
                    mean_r = getattr(depr(r), 'mean', "")
                    mean_l = getattr(depr(l), 'mean', "")
                    if mean_r < mean_l: return True
                    
                    #  --  | is > letter
                    if mean_r == mean_l:
                        r_size = getattr(r.ir.ending, 'size', 0)
                        l_size = getattr(l.ir.ending, 'size', 0)
                        if r_size < l_size: return True
                        else:
                            return r_qual_val < l_qual_val
            return False

        # Bubble Sort
        #  -- FIXME: this code looks like it's duplicated in another file
        #  --  Bubble sort since this list should usually be very small (1-5)
        while True:
            hits = 0
            #  --  Need to remove duplicates in ARRAY_STEMS
            #  --  This sort is very sloppy
            #  --  One problem is that it can mix up some of the order of
            #  --  PREFIX, XXX, LOC
            #  --  I ought to do this for every set of results from
            #  --  different approaches not just in one fell swoop
            #  --  at the end !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
            for i in range(start_idx, start_idx + sl_last - 1):
                if compare(pa[i], pa[i + 1]):
                    pa[i], pa[i + 1] = pa[i + 1], pa[i]
                    hits += 1
                else:
                    pass
            if hits == 0:
                break

        # Trim Pass
        #  --  Fix up the Archaic/Medieval
        has_noun_abbrev = False
        not_only_archaic = False
        not_only_medieval = False
        not_only_uncommon = False

        if word_params.get_flag("Trim_Output"):
            #  --  Check to see if we can afford to TRIM,
            #  --  if there will be something left over
            for i in range(start_idx, start_idx + sl_last):
                pr = pa[i]
                if pr.d_k in (DictionaryKind.General, DictionaryKind.Special, DictionaryKind.Local):
                    #  --TEXT_IO.PUT (INTEGER'IMAGE (INTEGER (SL (I).MNPC)));
                    de = depr(pr)
                    #  --DICTIONARY_ENTRY_IO.PUT (DE); TEXT_IO.NEW_LINE;
                    if de:
                        ir_age = getattr(pr.ir, 'age', AgeType.X)
                        de_age = getattr(de.tran, 'age', AgeType.X)
                        if (ir_age == AgeType.X or ir_age > AgeType.A) and (de_age == AgeType.X or de_age > AgeType.A):
                            not_only_archaic = True
                        #  --  Or E????
                        if (ir_age == AgeType.X or ir_age < AgeType.F) and (de_age == AgeType.X or de_age < AgeType.F):
                            not_only_medieval = True
                            
                        ir_freq = getattr(pr.ir, 'freq', FrequencyType.X)
                        de_freq = getattr(de.tran, 'freq', FrequencyType.X)
                        #  --  A/X < C   --  C for inflections is uncommon  !!!!
                        #  --     --  E for DICTLINE is uncommon  !!!!
                        if (ir_freq == FrequencyType.X or ir_freq < FrequencyType.C ) and (de_freq == FrequencyType.X or de_freq < FrequencyType.D):
                            not_only_uncommon = True

                        if getattr(pr.ir.qual, 'pofs', PartOfSpeechType.X) == PartOfSpeechType.N and getattr(pr.ir.qual.noun, 'declension', None) == DecnRecord(which=9, var=8):
                            has_noun_abbrev = True

            #  --  We order and Trim  within a subset SL, but have to correct the
            #  --  big set PA also
            #  --  Kill not ALLOWED first, then check the remaining from the top
            #  --  I am assuming there is no Trim ming of FIXES for AGE/ .. .
            i = start_idx + sl_last - 1
            while i >= start_idx:
                pr = pa[i]
                remove = False
                if  pr == ParseRecord() :
                    ListSweepService.set_trimmed(True)
                    remove = True

                if not cls.allowed_stem(pr, dict_service):
                    ListSweepService.set_trimmed(True)
                    remove = True
                elif not_only_archaic and dev_params.get_mdev_flag(MdevType.Omit_Archaic) and getattr(pr.ir, 'age', AgeType.X) == AgeType.A:
                    ListSweepService.set_trimmed(True)
                    remove = True
                elif not_only_medieval and dev_params.get_mdev_flag(MdevType.Omit_Medieval) and getattr(pr.ir, 'age', AgeType.X) >= AgeType.F:
                    ListSweepService.set_trimmed(True)
                    remove = True
                #  --  Remember A < C
                elif not_only_uncommon and dev_params.get_mdev_flag(MdevType.Omit_Uncommon) and getattr(pr.ir, 'freq', FrequencyType.X) >= FrequencyType.C:
                    ListSweepService.set_trimmed(True)
                    remove = True
                #  ----Big problem.  This area has been generaing exceptions.
                #  ----At least one difficulty is that suffixes change POFS.
                #  ----So one has a N inflection (SL) but a V DE
                #  ----When the program checks for VOC, it wants a N
                #  ---- and then asks about KIND (P, N, T, .. .)
                #  ---- But the DE (v) does not have those
                #  ---- The solution would be to fix ADD SUFFIX
                #  ---- to do somethnig about
                #  --   passing the ADDON KIND
                #  ----  I do not want to face that now
                #  ----  It is likely that all this VOC/LOC is worthless anyway.
                #  ---    Maybe lower FREQ in INFLECTS
                #  ----
                #  ----  A further complication is the GANT and AO give
                #  --    different results (AO no exception)
                #  ----  That is probably because the program is in
                #  --    error and the result threrfore unspecified
                #  ----
                #  ----
                #  --  This is really working much too hard!
                #  --  just to kill Roman numeral for three single letters
                #  --  Also strange in that code depends on dictionary knowledge
                elif has_noun_abbrev and word_package.word_support.all_caps and word_package.word_support.followed_by_period:
                    # Check against A, C, D, L, M
                    pofs = getattr(pr.ir.qual, 'pofs', None)
                    stem_val = pr.stem.strip()
                    if pofs != PartOfSpeechType.N or (getattr(pr.ir.qual.noun, 'declension', None) != DecnRecord(which=9, var=8)) and (len(stem_val) == 1 and stem_val[0] in ('A', 'C', 'D', 'L', 'M')):
                        #  --SL (I).STEM (1) = 'K'  or      --  No problem here
                        #  --  or
                        ListSweepService.set_trimmed(True)
                        remove = True

                if remove:
                    logger.parse("order_parse_array removing %d",i)
                    pa.pop(i)
                    sl_last -= 1
                i -= 1

        #  --  On TRIM
        if len(pa) > 0 :
            for i in pa :
                logger.parse("order_parse_array: return    pa is %s",str(i))

        return sl_last_initial - sl_last

    @classmethod
    def list_sweep(cls, pa: List[ParseRecord], dict_service: Any) -> int:
        #  --  This procedure is supposed to process the Output PARSE_ARRAY at
        #  --  PA level
        #  --  before it gets turned into SIRAA and DMNPCA in LIST_PACKAGE
        #  --  Since it does only PARSE_ARRAY it is just cheaking INFLECTIONS, not
        #  --  DICTIONARY
        if not pa:
            return 0

        pa_last = len(pa)

        for i in range(pa_last):
            pr = pa[i]
            if pr.d_k == DictionaryKind.General:
                de = word_package.read_dictionary_entry(pr.d_k, pr.mnpc)
                if de and getattr(de.part, 'pofs', None) == PartOfSpeechType.PRON and getattr(de.part.pron.declension, 'which', 0) == 1:
                    new_decl = DecnRecord(which = pr.ir.qual.pron.declension.which,var=de.part.pron.kind)
                    new_pron =pr.ir.qual.pron.model_copy(update={'declension': new_decl})
                    new_qual = pr.ir.qual.model_copy(update={'pron': new_pron})
                    new_ir = pr.ir.model_copy(update={'qual': new_qual})
                    pr = pr.model_copy(update={'ir': new_ir})
                    pa[i] = pr
                    


        #  --  NEED TO REMOVE DISALLOWED BEFORE DOING ANYTHING - BUT
        #  --  WITHOUT REORDERING
        #  --  The problem I seem to have to face first, if not the first problem,
        #  --  is the situation in which there are several sets of identical IRs
        #  --  with different MNPC. These may be variants with some other stem
        #  --  (e.g., K=3) not affecting the (K=1) word. Or they might be
        #  --  identical forms with different meanings (| additional meanings)
        #  --  I need to group such common inflections - and pass this on somehow
        #  --  To remove disallowed stems/inflections and resulting dangling fixes
        fix_on = False
        pw_on = False
        p_first = 0
        p_last = -1
        diff_j = 0
        for i in pa :
            logger.parse("list_sweep pa %s",str(i))
        
        #  --  Sweep backwards over PA
        # Sweeping backwards to group addons
        j = pa_last - 1
        while j >= 0:
            pr = pa[j]
            pofs = getattr(pr.ir.qual, 'pofs', None)
            
            #  --  first FIX/TRICK after regular
            if (pr.d_k in (DictionaryKind.Addons, DictionaryKind.Xxx,DictionaryKind.Yyy) or pofs in (PartOfSpeechType.TACKON, PartOfSpeechType.SUFFIX)) and pw_on:
                fix_on = True
                pw_on = False
                p_first = j + 1
                
                jj = j
                while jj + 1 < len(pa) and getattr(pa[jj + 1].ir.qual, 'pofs', None) == getattr(pa[jj].ir.qual, 'pofs', None):
                    p_last = jj + 1
                    # Internal loop exception tracking skipped for direct python break if needed
                    break
                    
                #  ----Order internal to this set of inflections
                diff = cls.order_parse_array(pa, p_first, p_last + 1, dict_service)
                pa_last -= diff
                p_first = 0
                p_last = -1
                
            #  --  another FIX
            elif (pr.d_k in (DictionaryKind.Addons, DictionaryKind.Xxx) or pofs in (PartOfSpeechType.TACKON, PartOfSpeechType.SUFFIX)) and fix_on:
                pass
            #  --  Kills TRICKS stuff
            elif (pr.d_k in (DictionaryKind.Addons, DictionaryKind.Xxx) or pofs == PartOfSpeechType.X) and not pw_on:
                pa.pop(j)
                pa_last -= 1
                p_last -= 1
            else:
                #  --  check PART
                pw_on = True
                fix_on = False
                if p_last <= -1:
                    p_last = j
                if j == 0:
                    diff = cls.order_parse_array(pa, 0, p_last + 1, dict_service)
                    pa_last -= diff
            j -= 1

        #  --  Last chance to weed out duplicates
        # Compression Loop (Duplicates)
        # NOTE (Intentional Ada parity): The `opr` update at the end of every iteration
        # (including after `pa.pop(j)`), skipping `j += 1` in the kept-record branch so
        # the next pass sees `pr == opr`, and advancing on `pr == opr` match the original
        # Ada `List_Sweep` loop verbatim. Keep as-is for parity with Whitaker's output.
        if pa_last > 0:
            opr = pa[0]
            j = 1
            while j < pa_last:
                pr = pa[j]
                if pr != opr:
                    #  --  !!!!!!!!!!!!!!!!!!!!!!!!!!
                    if pr.d_k not in (DictionaryKind.Xxx, DictionaryKind.Yyy, DictionaryKind.Ppp):
                        if pr.ir.qual == opr.ir.qual and pr.mnpc == opr.mnpc:
                            #  --  Get rid of duplicates, if ORDER is OK
                            #  --  Shift PA down 1
                            #  --  because found key duplicate
                            logger.parse("list_sweep remove dup qual/mnpc %s",str(pr))
                            pa.pop(j)
                            pa_last -= 1
                        #  -- Elsif suppresses duplicate lines; e.g., "ludica"
                        #  -- when TRIM_OUTPUT is off.  See #76.
                        elif j + 1 < pa_last and pa[j] == pa[j + 1]:
                            pa.pop(j)
                            pa_last -= 1
                            logger.parse("list_sweep remove dup %s",str(pr))
                    else :
                        j  = j + 1;
                else :
                    j=j+1
                opr = pr  # Intentional Ada parity; see note above.

        #  --  Destroy the artificial VAR for PRON 1 X
        # Destroy artificial VAR for PRON 1 X & Fix Verb Conjugations
        for i in range(pa_last):
            pr = pa[i]
            pofs = getattr(pr.ir.qual, 'pofs', None)
            
            if pofs == PartOfSpeechType.PRON and getattr(pr.ir.qual.pron.declension, 'which', 0) == 1:
                new_decl = DecnRecord(which = pr.ir.qual.pron.declension.which,var=0)
                new_pron = pr.ir.qual.pron.model_copy(update={'declension': new_decl})
                new_qual = pr.ir.qual.model_copy(update={'pron': new_pron})
                new_ir = pr.ir.model_copy(update={'qual': new_qual})
                pa[i] = pr.model_copy(update={'ir': new_ir})

            if pofs == PartOfSpeechType.V:
                #  --  Fix V 3 4 to be 4th conjugation
                if getattr(pr.ir.qual.verb.con, 'which', 0) == 3 and getattr(pr.ir.qual.verb.con, 'var', 0) == 4:
                    new_decl = DecnRecord(which=4,var=1)
                    new_verb = pr.ir.qual.verb.model_copy(update={'con': new_decl})
                    new_qual = pr.ir.qual.model_copy(update={'verb': new_verb})
                    new_ir = pr.ir.model_copy(update={'qual': new_qual})
                    pa[i] = pr.model_copy(update={'ir': new_ir})
                #  --    else
                #  --    --  Set to 0 other VAR for V
                #  --      PA (I).IR.QUAL.V.CON.VAR := 0;

        for i in pa :
            logger.parse("list_sweep Done pa %s",str(i))
        return pa_last
# --- Migration Service ---
