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
import sys
from typing import Final, Optional, TextIO
from pydantic import BaseModel, Field, ConfigDict

# --- Dependencies (Imported from previously migrated modules) ---
from ..inflections_package import (
    InflectionRecord, PartOfSpeechType, 
    PersonType, NumberType, TenseType, VoiceType, MoodType, 
    CaseType, ComparisonType, VerbKindType
)
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import DictionaryEntry
from ..latin_utils.latin_utils_all_config import word_params
from ..latin_utils.latin_utils_config import ConfigurationType

# --- Migration Service ---

class PutExampleLineService:
    """
    Expert migration of Words_Engine.Put_Example_Line to Python 3.12+.
    Generates English grammatical examples and glosses based on Latin inflectional metadata#[cite: 3427].
    """

    @staticmethod
    def put_verb_example(ir: InflectionRecord, vk: VerbKindType) -> None:
        """
        Implementation of the internal procedure Put_Verb_Example #[cite: 3428-3510].
        Constructs a composite English translation string using grammatical markers.
        """
        verb = ir.qual.verb
        person: Final = verb.person
        number: Final = verb.number
        tense: Final = verb.tense_voice_mood.tense
        mood: Final = verb.tense_voice_mood.mood
        voice_val: VoiceType = verb.tense_voice_mood.voice
        kind: Final = vk
#  --  Nothing on  (part), gerund,

        # 1. Handle Deponent/Semideponent voice shifts 
#  --  PUT_VERB_EXAMPLE
        if kind == VerbKindType.Dep:
#  --  Should only have allowed PASSIVE at this point
            voice_val = VoiceType.Active
        elif kind == VerbKindType.Semidep and tense in (TenseType.Perf, TenseType.Plup, TenseType.Futp):
#  --  Should only have allowed PASSIVE at this point
            voice_val = VoiceType.Active

        # --- Internal Gloss Helpers ---

        def they() -> str:
            """Determines the English pronoun/subject #[cite: 3434-3447]."""
            if kind == VerbKindType.Impers:
                return "it "
            if mood == MoodType.Inf:
                return "to "
            if mood == MoodType.Imp and tense == TenseType.Pres and number == NumberType.P:
                return "(you) "
            if mood == MoodType.Sub and tense == TenseType.Pres and person == 1 and number == NumberType.P:
#  --  G&L 263 1
                return "let us "
            
            match number:
                case NumberType.S:
                    match person:
                        case 1: return "I "
                        case 2: return "you "
                        case 3: return "he/it "
                case NumberType.P:
                    match person:
                        case 1: return "we "
                        case 2: return "you "
                        case 3: return "they "
            return ""

        def sub_marker() -> str:
            """Determines subjunctive mood markers #[cite: 3505-3506]."""
            return "may/must/should " if mood == MoodType.Sub else ""

        def shall() -> str:
            """Determines future tense auxiliary markers #[cite: 3448-3460]."""
#  --  ACTIVE only  !!!!!!!!!!!!!!!!
            if tense in (TenseType.Fut, TenseType.Futp):
                if mood in (MoodType.Ind, MoodType.Sub):
                    return "shall " if person == 1 else "will "
                if mood == MoodType.Imp:
                    return "will " if person == 1 else "(shall) "
                if mood == MoodType.Inf and tense == TenseType.Fut:
                    return "be about to be "
            return ""

        def have() -> str:
            """Determines perfect system auxiliary markers #[cite: 3461-3469]."""
            if tense in (TenseType.Pres, TenseType.Impf, TenseType.Fut):
                return ""
            if tense == TenseType.Perf:
#  -- works for INF too
                return "has " if (person == 3 and number == NumberType.S) else "have "
            if tense == TenseType.Plup:
                return "had " if mood == MoodType.Ind else "have "
            if tense == TenseType.Futp:
                return "have "
            return ""

        def been() -> str:
            """Determines passive voice status markers #[cite: 3470-3487]."""
            if voice_val != VoiceType.Passive:
                return ""
            
            match mood:
                case MoodType.Ind:
                    match tense:
                        case TenseType.Pres:
                            if person == 1 and number == NumberType.S: return "am/am being "
                            if person == 3 and number == NumberType.S: return "is/is being "
                            return "are/are being "
                        case TenseType.Impf:
                            if person in (1, 3) and number == NumberType.S: return "was/was being "
                            return "were/were being "
                        case TenseType.Fut: return "be "
                        case TenseType.Perf:
                            if person in (1, 3) and number == NumberType.S: return "been/was "
                            return "been/were "
                        case TenseType.Plup | TenseType.Futp: return "been "
#  --????????
                case MoodType.Inf:
                    return "be " if tense == TenseType.Pres else "been "
                case MoodType.Imp:
                    return "be "
            return ""

        def ed_suffix() -> str:
            """Determines past/passive suffixes and punctuation #[cite: 3488-3504]."""
            match mood:
                case MoodType.Imp:
                    return "!" if voice_val == VoiceType.Active else "ed!"
                case MoodType.Inf:
                    return "" if voice_val == VoiceType.Active else "ed"
                case MoodType.Ind:
                    if voice_val == VoiceType.Active:
                        match tense:
                            case TenseType.Pres: return "s" if (person == 3 and number == NumberType.S) else ""
                            case TenseType.Impf:
                                if person in (1, 3) and number == NumberType.S: return "ed/was ~ing"
                                return "ed/were ~ing"
                            case TenseType.Perf | TenseType.Plup | TenseType.Futp: return "ed"
                    else:
                        return "ed"
                case MoodType.Sub:
                    return "ed" if tense in (TenseType.Perf, TenseType.Plup) else ""
            return ""

        # Logic: Assemble They & Sub & Shall & Have & Been & "~" & Ed #[cite: 3510]
        result = f"{they()}{sub_marker()}{shall()}{have()}{been()}~{ed_suffix()}"
        sys.stdout.write(result)

    @staticmethod
    def put_example_line(configuration: ConfigurationType, ir: InflectionRecord, de: DictionaryEntry) -> None:
        """
        Main execution logic for Put_Example_Line .
        Renders pedagogical English phrases for various Latin parts of speech.
        """
#  --  PUT_EXAMPLE_LINE
        if not word_params.get_flag("Do_Examples") or configuration == ConfigurationType.Only_Meanings:
            return

        match ir.qual.pofs:
            case PartOfSpeechType.N:
                # Logic: Noun case-specific examples #[cite: 3511-3519]
                match ir.qual.noun.nCase:
                    case CaseType.Gen: sys.stdout.write("~'s; of ~\n")
                    case CaseType.Abl: 
#  --  Info too much for same line
                        sys.stdout.write("\n     from _ (separ); because of ~ (cause); than ~ (compar); of ~ (circumstance)\n")
                    case CaseType.Dat:
#  --  Info too much for same line
                        sys.stdout.write("\n     for _ (purpose, reference); to ~ (w/adjectives); to ~ (double dative)\n")
                    case CaseType.Loc: sys.stdout.write("at ~ (place where)\n")

            case PartOfSpeechType.ADJ:
                # Logic: Adjective comparison examples #[cite: 3520-3522]
                match ir.qual.adj.comparison:
                    case ComparisonType.Comp: sys.stdout.write("~er; more/too _\n")
                    case ComparisonType.Super: sys.stdout.write("~est; most/very\n")

            case PartOfSpeechType.ADV:
                # Logic: Adverb comparison examples #[cite: 3523-3525]
                match ir.qual.adv.comparison:
                    case ComparisonType.Comp: sys.stdout.write("more/too ~(ly)\n")
                    case ComparisonType.Super: sys.stdout.write("most/very ~(ly)\n")

            case PartOfSpeechType.V:
#  --  Verb info too much for same line
                # Logic: Standard verb examples #[cite: 3527-3528]
                sys.stdout.write("     ")
                PutExampleLineService.put_verb_example(ir, de.part.v.kind)
                sys.stdout.write("\n")

            case PartOfSpeechType.VPAR:
#  --  Verb info too much for same line
                # Logic: Participle system examples #[cite: 3529-3543]
                match ir.qual.vpar.tense_voice_mood.tense:
                    case TenseType.Perf:
                        sys.stdout.write("~ed  PERF PASSIVE PPL often used as ADJ or N (amatus => belov.ed)\n")
                    case TenseType.Pres:
                        sys.stdout.write("~ing  PRES ACTIVE PPL often used as ADJ or N (lov.ing, curl.y)\n")
                    case TenseType.Fut:
                        if ir.qual.vpar.tense_voice_mood.voice == VoiceType.Active:
                            sys.stdout.write("about/going/intending/destined to ~  FUT ACTIVE PPL often used as ADJ or N \n")
                        else:
                            # Gerundive/Passive Future Participle logic #[cite: 3534-3543]
                            prefix = "to (/must) be ~ed  FUT PASSIVE PPL, often used as gerund or gerundive "
                            match ir.qual.vpar.case:
                                case CaseType.Gen: sys.stdout.write(f"{prefix}(of ~ing)\n")
                                case CaseType.Dat: sys.stdout.write(f"{prefix}(to/for ~ing)\n")
                                case CaseType.Abl: sys.stdout.write(f"{prefix}(by/in ~ing)\n")
                                case CaseType.Acc: sys.stdout.write(f"{prefix}(for ~ing/to ~)\n")
                                case _: sys.stdout.write(f"{prefix}(~ing)\n")
#  --  TENSE

            case PartOfSpeechType.SUPINE:
                # Logic: Supine system examples #[cite: 3456-3548]
                if ir.qual.supine.of_case == CaseType.Acc:
                    sys.stdout.write("to ~  expresses purpose of verb of motion; may take a direct object\n")
                elif ir.qual.supine.of_case == CaseType.Abl:
                    sys.stdout.write("to ~  after ADJ indicating aspect/respect in which something is/is done\n")
#  --  PART

# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO
from .latin_utils.inflections_package import InflectionRecord, DictionaryEntry
from .latin_utils.config import ConfigurationType

class PutExampleLineService:
    def put_example_line(self, configuration: ConfigurationType, output: TextIO, 
                         ir: InflectionRecord, de: DictionaryEntry) -> None: ...
"""
