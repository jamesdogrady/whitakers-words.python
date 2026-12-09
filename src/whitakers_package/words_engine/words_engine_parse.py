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
from typing import List, Optional, Tuple, Final, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum
import struct
import logging

# --- External Type Stubs (Assumed from Project Context) ---
from ..inflections_package import (
    VparRecord, VerbRecord, SupineRecord,
    TenseType, VoiceType, MoodType, NumberType, PersonType, 
    PartOfSpeechType, MeaningType, MAX_MEANING_SIZE, MAX_STEM_SIZE, CaseType,
)
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import DictionaryEntry, NullParseRecord
from .words_engine_list_package import WordAnalysis, ParseRecord 
from ..inflections_package import NullEndingRecord,QualityRecord
from .words_engine_explanation_package import Explanations, NullMeaningType
from .words_engine_word_package import WordPackageService
from .words_engine_roman_numerals_package import RomanNumeralsService
from .words_engine_tricks import TricksService
from .words_context import word_package
from ..latin_utils.latin_utils_all_config import dev_params
from ..latin_utils.support_utils_word_parameters import ModeKind
from .words_engine_search_english import SearchEnglishService
from .words_engine_list_package import ListPackageService
from ..latin_utils.latin_utils_all_config import word_params
from ..latin_utils.support_utils_developer_parameters import MdevType
from ..dictionary_package.latin_utils_dictionary_package import DictionaryKind
from ..inflections_package import InflectionRecord, DecnRecord
from ..inflections_package.latin_utils_inflections_package_tense_voice_mood_record_io import TenseVoiceMoodRecord

# Setup basic error file logging mapped to Ada's output needs
logger = logging.getLogger("WordsEngine")

class ParseState(BaseModel):
    line_number: int = 0
    word_number: int = 0
    followed_by_period: bool = False
    capitalized: bool = False
    all_caps: bool = False
    no_syncope: bool = False
    storage_error_count: int = 0


class Participle(BaseModel):
    ppl_on: bool
    ppl_info: VparRecord
    compound_tvm: Tuple[TenseType, VoiceType, MoodType]
    ppp_meaning: str


class WordsEngineParse:
    """
    Expert migration of Words_Engine.Parse body.
    Maintains strict logical parity with Ada character-level handling and compound logic.
    """

    def __init__(self):
        self.state = ParseState()
        self.tricks_service = TricksService(word_package)
        self.search_english_service = SearchEnglishService(word_package.ewds_file)
        self.roman_numerals_service = RomanNumeralsService()
        self.list_service = ListPackageService()


    def is_esse(self, t: str) -> bool:
        return t.strip().lower() == "esse"

    def is_fuisse(self, t: str) -> bool:
        return t.strip().lower() == "fuisse"

    def is_iri(self, t: str) -> bool:
        return t.strip().lower() == "iri"

    def is_sum(self, t: str) -> Tuple[bool, Optional[VerbRecord]]:
        # Map omitted for brevity, matches your original provided dictionary logic
        sa: Dict[Tuple[MoodType, TenseType, NumberType, PersonType], str] = {
            # Mapped from Sa constant in Words_Engine.Parse
            # --- INDICATIVE MOOD (Ind) ---
    
            # Present (Pres)
            (MoodType.Ind, TenseType.Pres, NumberType.S, 1): "sum",
            (MoodType.Ind, TenseType.Pres, NumberType.S, 2): "es",
            (MoodType.Ind, TenseType.Pres, NumberType.S, 3): "est",
            (MoodType.Ind, TenseType.Pres, NumberType.P, 1): "sumus",
            (MoodType.Ind, TenseType.Pres, NumberType.P, 2): "estis",
            (MoodType.Ind, TenseType.Pres, NumberType.P, 3): "sunt",

            # Imperfect (Impf)
            (MoodType.Ind, TenseType.Impf, NumberType.S, 1): "eram",
            (MoodType.Ind, TenseType.Impf, NumberType.S, 2): "eras",
		    (MoodType.Ind, TenseType.Impf, NumberType.S, 3): "erat",
		    (MoodType.Ind, TenseType.Impf, NumberType.P, 1): "eramus",
		    (MoodType.Ind, TenseType.Impf, NumberType.P, 2): "eratis",
		    (MoodType.Ind, TenseType.Impf, NumberType.P, 3): "erant",
		
		    # Future (Fut)
		    (MoodType.Ind, TenseType.Fut, NumberType.S, 1): "ero",
		    (MoodType.Ind, TenseType.Fut, NumberType.S, 2): "eris",
		    (MoodType.Ind, TenseType.Fut, NumberType.S, 3): "erit",
		    (MoodType.Ind, TenseType.Fut, NumberType.P, 1): "erimus",
		    (MoodType.Ind, TenseType.Fut, NumberType.P, 2): "eritis",
		    (MoodType.Ind, TenseType.Fut, NumberType.P, 3): "erunt",
		
		    # Perfect (Perf)
		    (MoodType.Ind, TenseType.Perf, NumberType.S, 1): "fui",
		    (MoodType.Ind, TenseType.Perf, NumberType.S, 2): "fuisti",
		    (MoodType.Ind, TenseType.Perf, NumberType.S, 3): "fuit",
		    (MoodType.Ind, TenseType.Perf, NumberType.P, 1): "fuimus",
		    (MoodType.Ind, TenseType.Perf, NumberType.P, 2): "fuistis",
		    (MoodType.Ind, TenseType.Perf, NumberType.P, 3): "fuerunt",
		
		    # Pluperfect (Plup)
		    (MoodType.Ind, TenseType.Plup, NumberType.S, 1): "fueram",
		    (MoodType.Ind, TenseType.Plup, NumberType.S, 2): "fueras",
		    (MoodType.Ind, TenseType.Plup, NumberType.S, 3): "fuerat",
		    (MoodType.Ind, TenseType.Plup, NumberType.P, 1): "fueramus",
		    (MoodType.Ind, TenseType.Plup, NumberType.P, 2): "fueratis",
		    (MoodType.Ind, TenseType.Plup, NumberType.P, 3): "fuerant",
		
		    # Future Perfect (Futp)
		    (MoodType.Ind, TenseType.Futp, NumberType.S, 1): "fuero",
		    (MoodType.Ind, TenseType.Futp, NumberType.S, 2): "fueris",
		    (MoodType.Ind, TenseType.Futp, NumberType.S, 3): "fuerit",
		    (MoodType.Ind, TenseType.Futp, NumberType.P, 1): "fuerimus",
		    (MoodType.Ind, TenseType.Futp, NumberType.P, 2): "fueritis",
		    (MoodType.Ind, TenseType.Futp, NumberType.P, 3): "fuerunt",
		
		    # --- SUBJUNCTIVE MOOD (Sub) ---
		    
		    # Present (Pres)
		    (MoodType.Sub, TenseType.Pres, NumberType.S, 1): "sim",
		    (MoodType.Sub, TenseType.Pres, NumberType.S, 2): "sis",
		    (MoodType.Sub, TenseType.Pres, NumberType.S, 3): "sit",
		    (MoodType.Sub, TenseType.Pres, NumberType.P, 1): "simus",
		    (MoodType.Sub, TenseType.Pres, NumberType.P, 2): "sitis",
		    (MoodType.Sub, TenseType.Pres, NumberType.P, 3): "sint",
		
		    # Imperfect (Impf)
		    (MoodType.Sub, TenseType.Impf, NumberType.S, 1): "essem",
		    (MoodType.Sub, TenseType.Impf, NumberType.S, 2): "esses",
		    (MoodType.Sub, TenseType.Impf, NumberType.S, 3): "esset",
		    (MoodType.Sub, TenseType.Impf, NumberType.P, 1): "essemus",
		    (MoodType.Sub, TenseType.Impf, NumberType.P, 2): "essetis",
		    (MoodType.Sub, TenseType.Impf, NumberType.P, 3): "essent",
		
		    # Perfect (Perf)
		    (MoodType.Sub, TenseType.Perf, NumberType.S, 1): "fuerim",
		    (MoodType.Sub, TenseType.Perf, NumberType.S, 2): "fueris",
		    (MoodType.Sub, TenseType.Perf, NumberType.S, 3): "fuerit",
		    (MoodType.Sub, TenseType.Perf, NumberType.P, 1): "fuerimus",
		    (MoodType.Sub, TenseType.Perf, NumberType.P, 2): "fueritis",
		    (MoodType.Sub, TenseType.Perf, NumberType.P, 3): "fuerint",
		
		    # Pluperfect (Plup)
		    (MoodType.Sub, TenseType.Plup, NumberType.S, 1): "fuissem",
		    (MoodType.Sub, TenseType.Plup, NumberType.S, 2): "fuisses",
		    (MoodType.Sub, TenseType.Plup, NumberType.S, 3): "fuisset",
		    (MoodType.Sub, TenseType.Plup, NumberType.P, 1): "fuissemus",
		    (MoodType.Sub, TenseType.Plup, NumberType.P, 2): "fuissetis",
		    (MoodType.Sub, TenseType.Plup, NumberType.P, 3): "fuissent",
        }
        
        trimmed = t.strip().lower()
        if not trimmed or trimmed[0] not in ('s', 'e', 'f'):
            return False, None

        for (m, t_type, n, p), form in sa.items():
            if trimmed == form.strip():
                # Con=(5,1) is 'Esse' [cite: 4625]
                return True, VerbRecord(
                    con=DecnRecord(which=5, var=1),
                    tense_voice_mood=TenseVoiceMoodRecord(tense=t_type, voice=VoiceType.Active, mood=m),
                    person=p,
                    number=n,
                )
        return False, None

    def get_compound_tense_nom(self, tense: TenseType) -> TenseType:
        if tense in (TenseType.Pres, TenseType.Perf): return TenseType.Perf
        if tense in (TenseType.Impf, TenseType.Plup): return TenseType.Plup
        if tense == TenseType.Fut: return TenseType.Futp
        return TenseType.X

    def do_clear_pas_nom_ppl(self, sum_info: VerbRecord, pa: List[ParseRecord], xp: Explanations) -> Tuple[bool, TenseVoiceMoodRecord, Optional[VparRecord]]:
        ppl_on = False
        compound_tvm = TenseVoiceMoodRecord()
        ppl_info = None

        # Sweep backwards
        for j in range(len(pa) - 1, -1, -1):
            q = pa[j].ir.qual
            if q.pofs in (PartOfSpeechType.TACKON, PartOfSpeechType.SUFFIX) and ppl_on:
                pass
            elif q.pofs == PartOfSpeechType.VPAR and q.vpar.case == CaseType.Nom and q.vpar.number == sum_info.number:
                # Match participle logic
                ppl_on = True
                ppl_info = q.vpar
                compound_tvm = TenseVoiceMoodRecord(
                    tense=self.get_compound_tense_nom(sum_info.tense_voice_mood.tense),
                    voice=VoiceType.Passive,
                    mood=sum_info.tense_voice_mood.mood,
                )
                xp.ppp_meaning = "PERF PASSIVE PPL + verb TO_BE => PASSIVE perfect system"[:MAX_MEANING_SIZE]
            else:
                pa.pop(j)
                ppl_on = False
        
        return ppl_on, compound_tvm, ppl_info

    def do_clear_pas_ppl(self, next_word: str, pa: List[ParseRecord], xp: Explanations) -> Tuple[bool, TenseVoiceMoodRecord, Optional[VparRecord]]:
        ppl_on = False
        compound_tvm = TenseVoiceMoodRecord()
        ppl_info = None

        for j in range(len(pa) - 1, -1, -1):
            q = pa[j].ir.qual
            if q.pofs in (PartOfSpeechType.TACKON, PartOfSpeechType.SUFFIX) and ppl_on:
                pass
            elif q.pofs == PartOfSpeechType.VPAR:
                ppl_on = True
                ppl_info = q.vpar
                compound_tvm = TenseVoiceMoodRecord(
                    tense=TenseType.Perf if self.is_esse(next_word) else TenseType.Fut,
                    voice=q.vpar.tense_voice_mood.voice,
                    mood=MoodType.Inf,
                )
                xp.ppp_meaning = "PPL Compound Mapping"[:MAX_MEANING_SIZE]
            else:
                pa.pop(j)
                ppl_on = False
                
        return ppl_on, compound_tvm, ppl_info

    def do_clear_pas_supine(self, pa: List[ParseRecord], xp: Explanations) -> Tuple[bool, Optional[SupineRecord], bool]:
        ppl_on = False
        supine_info = None
        used_next_word = False

        for j in range(len(pa) - 1, -1, -1):
            q = pa[j].ir.qual
            if q.pofs in (PartOfSpeechType.TACKON, PartOfSpeechType.SUFFIX) and ppl_on:
                pass
            elif q.pofs == PartOfSpeechType.SUPINE and q.supine.of_case == CaseType.Acc:
                ppl_on = True
                supine_info = q.supine

                verb_rec = VerbRecord(
                    con=supine_info.con,
                    tense_voice_mood=TenseVoiceMoodRecord(
                        tense=TenseType.Fut,
                        voice=VoiceType.Passive,
                        mood=MoodType.Inf,
                    ),
                    person=0,
                    number=NumberType.X,
                )
                pa.append(ParseRecord(
                    stem="SUPINE + iri"[:MAX_STEM_SIZE],
                    ir=InflectionRecord(qual=QualityRecord(Pofs=PartOfSpeechType.V, verb=verb_rec)),
                    d_k=DictionaryKind.Ppp,
                ))
                xp.ppp_meaning = "SUPINE + iri => FUT PASSIVE INF"[:MAX_MEANING_SIZE]
                used_next_word = True
            else:
                pa.pop(j)
                ppl_on = False

        return ppl_on, supine_info, used_next_word

    def perform_syncope(self, input_word: str, pa: List[ParseRecord], xp: Explanations):
        sypa: List[ParseRecord] = []
        if dev_params.get_mdev_flag(MdevType.Do_Syncope) and not self.state.no_syncope:
            logger.parse("Performing syncope")
            self.tricks_service.syncope(input_word, sypa, 0,xp)
            #  --  Make syncope another array to avoid PA-LAST = 0 problems
            #  --  Add SYPA to PA
            pa.extend(sypa) # Mirroring concatenation avoiding PA_LAST = 0 edgecase
            #  --  Clean up so it does not repeat
        self.state.no_syncope = False

    def perform_pass(self, input_word: str, pa: List[ParseRecord], xp: Explanations):
        #  --  This is the core logic of the program, everything else is details
        save_do_fixes = word_params.get_flag("Do_Fixes")
        save_do_only_fixes = dev_params.get_mdev_flag(MdevType.Do_Only_Fixes)

        #  --  Do straight WORDS without FIXES/TRICKS, is the word in the dictionary
        word_params.set_flag("Do_Fixes", False)
        self.roman_numerals_service.roman_numerals(input_word, pa,len(pa), xp)
        logger.info("perform_pass calling word");
        word_package.word(input_word, pa)

        if not pa:
            logger.info("perform_pass word found no match, call try_slury")
            self.tricks_service.try_slury(input_word, pa, 0, self.state.line_number, self.state.word_number, xp)

        #  --  Do not SYNCOPE if there is a verb TO_BE or compound already there
        for rec in pa:
            if rec.ir.qual.pofs == PartOfSpeechType.V and rec.ir.qual.verb.con == DecnRecord(which=5, var=1):
                self.state.no_syncope = True

        #  --  Pure SYNCOPE
        logger.info("perform_pass word trying syncope")
        self.perform_syncope(input_word, pa, xp)
        
        #  --  There may be a valid simple parse, if so it is most probable
        #  --  But I have to allow for the possibility that -que is answer,
        #  --  not colloque V
        have_done_enclitic = False
        self.enclitic(input_word, pa, have_done_enclitic, xp)
 
        #  --  Restore FIXES
        word_params.set_flag("Do_Fixes", save_do_fixes)

        #  --  Now with only fixes
        if not pa and word_params.get_flag("Do_Fixes"):
            dev_params.set_mdev_flag(MdevType.Do_Only_Fixes,True)
            logger.info("perform_pass no results, try fixes")
            word_package.word(input_word, pa)
            self.perform_syncope(input_word, pa, xp)
            self.enclitic(input_word, pa, have_done_enclitic, xp)
            dev_params.set_mdev_flag(MdevType.Do_Only_Fixes,save_do_only_fixes)
        for rec in pa:
            logger.parse("perform_pass return pa is %s",str(rec))
        

    def enclitic(self, input_word: str, pa: List[ParseRecord], have_done_enclitic: bool, xp: Explanations):
        if have_done_enclitic: return
        
        entering_pa_count = len(pa)
        try_str = input_word.lower()
        enclitic_limit = 1 if entering_pa_count > 0 else 4

        TACKONS = getattr(word_package.addons, 'tackons', [])
        
        #  --  If have parse, only do que of que, ne, ve, (est)
        for i in range(enclitic_limit):
            tack = TACKONS[i].tack.strip();
            less = try_str

            if try_str.endswith(tack):
                less = try_str[:-len(tack)]
            logger.parse("enclitic call %d to word [%s]  [%s] [%s]",i,tack,try_str,less)
            if less != try_str:
                #  --  LESS is less
                word_package.word(less, pa)
                if len(pa) == entering_pa_count:
                    self.tricks_service.try_slury(less, pa, entering_pa_count, self.state.line_number, self.state.word_number, xp)

                #  --  Do not SYNCOPE if there is a verb TO_BE or compound
                #  --  already there; I do this here and below, it might be
                #  --  combined but it workd now
                for rec in pa[entering_pa_count:]:
                    q = rec.ir.qual
                    if q.pofs == PartOfSpeechType.V and q.verb.con == DecnRecord(which=5, var=1):
                        self.state.no_syncope = True
                        break

                self.perform_syncope(input_word, pa, xp)
                #  --  Restore FIXES
                save_do_only_fixes = dev_params.get_mdev_flag(MdevType.Do_Only_Fixes)
                dev_params.set_mdev_flag(MdevType.Do_Only_Fixes,True)
                word_package.word(input_word, pa)
                dev_params.set_mdev_flag(MdevType.Do_Only_Fixes,save_do_only_fixes)
                if len(pa) > entering_pa_count:
                    #  --  have a possible word
                    qr=QualityRecord(Pofs=PartOfSpeechType.TACKON)
                    ir=InflectionRecord(qual=qr)
                    tackon_record = ParseRecord(
                        stem=TACKONS[i].tack,
                        ir=ir,
                        d_k=DictionaryKind.Addons,
                            mnpc=TACKONS[i].mnpc
                    )
                    logger.parse("enclitic adding %s %s %d",str(tackon_record),TACKONS[i].tack,entering_pa_count)
                    pa.insert(entering_pa_count, tackon_record)
                    have_done_enclitic = True
                # note that we'll match at most one tackon, so quit when we find one.  No need to do all.
                logger.parse("enclitic return");
                return

    def tricks_enclitic(self, input_word: str, trpa: List[ParseRecord], xp: Explanations):
        entering_trpa_last = len(trpa)
        try_str = input_word.lower()

        TACKONS = getattr(word_package.addons, 'tackons', [])
        for i in range(4): # que, ne, ve, (est)
            tackon_entry = TACKONS[i]
            tack = tackon_entry.tack.strip()
            less = try_str[:-len(tack)] if try_str.endswith(tack) else try_str
            
            if less != try_str:
                self.tricks_service.try_tricks(less, trpa, len(trpa),self.state.line_number, self.state.word_number, xp)
                
                # If trick parses were added, insert the enclitic record at the start of the new block
                if len(trpa) > entering_trpa_last:
                    #  --  have a possible word
                    qr=QualityRecord(Pofs=PartOfSpeechType.TACKON)
                    ir=InflectionRecord(qual=qr)
                    tackon_record = ParseRecord(
                        stem=TACKONS[i].tack,
                        ir=ir,
                        d_k=DictionaryKind.Addons,
                        mnpc=TACKONS[i].mnpc
                    )
                    trpa.insert(entering_trpa_last, tackon_record)
                    
                return

    def compounds_with_sum(self, pa: List[ParseRecord], next_word: str, xp: Explanations) -> bool:
        used_next_word = False
        is_verb_to_be, sum_info = self.is_sum(next_word)

        if is_verb_to_be:
            #  --  On NEXT_WORD = sum, esse, iri
            for rec in pa:
                q = rec.ir.qual
                if q.pofs == PartOfSpeechType.VPAR and q.vpar.case == CaseType.Nom and q.vpar.number == sum_info.number:
                    #  --  There is at least one hit;
                    #  --  fix PA, and advance J over the sum
                    used_next_word = True
                    break

            if used_next_word:
                #  --  There was a PPL hit
                ppl_on, compound_tvm, ppl_info = self.do_clear_pas_nom_ppl(sum_info, pa, xp)
                verb_rec = VerbRecord(
                    con=ppl_info.con,
                    tense_voice_mood=compound_tvm,
                    person=sum_info.person,
                    number=sum_info.number,
                )
                pa.append(ParseRecord(
                    stem=("PPL+" + next_word)[:MAX_STEM_SIZE],
                    ir=InflectionRecord(qual=QualityRecord(Pofs=PartOfSpeechType.V, verb=verb_rec)),
                    d_k=DictionaryKind.Ppp,
                ))

        elif self.is_esse(next_word) or self.is_fuisse(next_word):
            #  --  On NEXT_WORD
            for rec in pa:
                q = rec.ir.qual
                if q.pofs == PartOfSpeechType.VPAR:
                    #  --  There is at least one hit;
                    #  --  fix PA, and advance J over the sum
                    used_next_word = True
                    break
            
            if used_next_word:
                 #  --  There was a PPL hit
                 ppl_on, compound_tvm, ppl_info = self.do_clear_pas_ppl(next_word, pa, xp)
                 verb_rec = VerbRecord(
                     con=ppl_info.con,
                     tense_voice_mood=compound_tvm,
                     person=0,
                     number=NumberType.X,
                 )
                 pa.append(ParseRecord(
                     stem=("PPL+" + next_word)[:MAX_STEM_SIZE],
                     ir=InflectionRecord(qual=QualityRecord(Pofs=PartOfSpeechType.V, verb=verb_rec)),
                     d_k=DictionaryKind.Ppp,
                 ))

        elif self.is_iri(next_word):
            #  --  On NEXT_WORD = sum, esse, iri
            #  --  Look ahead for sum
            for rec in pa:
                if rec.ir.qual.pofs == PartOfSpeechType.SUPINE and rec.ir.qual.supine.of_case == CaseType.Acc:
                    #  --  There is at least one hit;
                    #  --  fix PA, and advance J over the iri
                    used_next_word = True
                    break
            
            if used_next_word:
                #  --  There was a SUPINE hit
                self.do_clear_pas_supine(pa, xp)

        return used_next_word

    def parse_latin_word(self, configuration: int, input_word: str, input_line: str, next_word: str) -> WordAnalysis:
        pa: List[ParseRecord] = []
        trpa: List[ParseRecord] = []
        xp = Explanations()
        
        self.state.word_number += 1
        used_next_word = False
        logger.info("called:  parse_latin_word %s",input_word)

        self.perform_pass(input_word, pa, xp)

        if not pa and not (word_params.words_mode.flags[ModeKind.IGNORE_UNKNOWN_NAMES] and self.state.capitalized):
            #  --  WORD failed, try to modify the word
            logger.info("No results after pass, trying tricks");
            if word_params.get_flag("Do_Tricks") :
                #  --  Turn it off so won't be circular
                word_params.set_flag("Do_Tricks",False)
                self.tricks_service.try_tricks(input_word, trpa, 0,self.state.line_number, self.state.word_number, xp)
                if not trpa:
                    self.tricks_enclitic(input_word, trpa, xp)
                #  --  Make TRICKS another array to avoid PA-LAST = 0 problems
                #  --  Add SYPA to PA
                pa.extend(trpa)
                #  --  Clean up so it does not repeat
                word_params.set_flag("Do_Tricks",True)

        #  --  At this point we have done what we can with individual words
        #  --  Now see if there is something we can do with word combinations
        #  --  For this we have to look ahead
        if pa and configuration != 0: # configuration enum Only_Meanings check
            #  --  But PA may be killed by ALLOW in LIST_STEMS
            if word_params.get_flag("Do_Compounds"):
                used_next_word = self.compounds_with_sum(pa, next_word, xp)

        return self.list_service.analyse_word(pa, len(pa), input_word, xp)

    def do_qvae_kludge(self, chars: List[str], j2: int, k: int):
        #  -- QVAE Kludge? No-one's seen QVAAKLUDES since the '70s!
        for i in range(j2, k - 1):
            if chars[i] == 'Q' and chars[i+1] == 'V':
                chars[i+1] = 'U'
            elif chars[i] == 'q' and chars[i+1] == 'v':
                chars[i+1] = 'u'

    def parse_english_word(self, input_word: str, line: str, last_idx: int, l2: int):
        #  --  Extract from the rest of the line
        #  --  Should do AUX here !!!!!!!!!!!!!!!!!!!!!!!!
        self.search_english_service.search_english(input_word, PartOfSpeechType.X)

    def report_unknown_error(self, input_line: str):
        logger.error(f"Exception in PARSE_LINE processing {input_line}")
        if word_params.get_flag("Write_Unknowns_To_File"):
            # Fixed column alignments mimicking Ada Integer_Text_IO and Set_Col
            padding = max(0, 30 - len(input_line))
            log_str = f"{input_line}{' ' * padding}{self.state.line_number:5}{self.state.word_number:3}    ========   ERROR      "
            logger.error(log_str)

    def parse_line(self, configuration: int, input_line: str):
        try:
            analyses_list = self.analyse_line(configuration, input_line)
            undashed = input_line.split("--")[0] if "--" in input_line else input_line
            # Output logic analogous to Put_Analysis:
            # put_analysis is just list_stems plus 
            #self.list_service.put_analysis(configuration, analyses)
            for a in analyses_list :
                self.list_service.list_stems(configuration, a, undashed)
        except MemoryError:
            self.state.storage_error_count += 1
            if self.state.storage_error_count >= 4:
                raise
        except Exception:
            self.report_unknown_error(input_line)
            raise

    def analyse_line(self, configuration: int, input_line: str) -> List[WordAnalysis]:
        self.state.word_number = 0
        undashed = input_line.split("--")[0] if "--" in input_line else input_line
        logger.info("Called : analyse_line")
        
        chars = []
        for c in undashed:
            if c.isalpha() or c in (' ', '.'):
                chars.append(c)
                if c == '.': chars.append(' ')
            else:
                chars.append(' ')
                
        words = [w for w in "".join(chars).split(' ') if w and w != '.']
        results: List[WordAnalysis] = []
        skip_next = False

        for i, word_str in enumerate(words):
            if skip_next:
                skip_next = False
                continue

            self.state.followed_by_period = False
            last_idx = len(word_str)
            if word_str.endswith('.'):
                self.state.followed_by_period = True
                last_idx -= 1
            
            # Explicit Char Array iteration for QVAE
            word_chars = list(word_str[:last_idx])
            self.do_qvae_kludge(word_chars, 0, len(word_chars))
            input_word = "".join(word_chars)

            self.state.capitalized = len(input_word) > 1 and input_word[0].isupper() and input_word[1].islower()
            self.state.all_caps = input_word.isalpha() and input_word.isupper()

            if word_package.language == "English_To_Latin":
                self.parse_english_word(input_word, undashed, last_idx, len(undashed))
                break

            next_word = words[i+1] if i + 1 < len(words) else ""
            result = self.parse_latin_word(configuration, input_word, input_line, next_word)
            results.append(result)
            
            if dev_params.get_mdev_flag(MdevType.Do_Only_Initial_Word):
                break

        return results
