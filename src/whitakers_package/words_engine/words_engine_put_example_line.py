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
from typing import Final, Optional, TextIO
from pydantic import BaseModel, Field, ConfigDict

# --- Dependencies (Imported from previously migrated modules) ---
from ..inflections_package import (
    InflectionRecord, PartOfSpeechType, 
    PersonType, NumberType, TenseType, VoiceType, MoodType, 
    CaseType, ComparisonType, VerbKindType
)
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io  import DictionaryEntry
from ..latin_utils.latin_utils_all_config import word_params

# --- Migration Service ---

class PutExampleLineService:
    """
    Expert migration of Words_Engine.Put_Example_Line to Python 3.12+.
    Generates English grammatical examples and glosses based on Latin inflectional metadata#[cite: 3427].
    """

    @staticmethod
    def put_verb_example( ir: InflectionRecord, vk: VerbKindType) -> None:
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
            voice_val = VoiceType.ACTIVE
        elif kind == VerbKindType.SemiDep and tense in (TenseType.PERF, TenseType.PLUP, TenseType.FUTP):
#  --  Should only have allowed PASSIVE at this point
            voice_val = VoiceType.ACTIVE

        # --- Internal Gloss Helpers ---

        def they() -> str:
            """Determines the English pronoun/subject #[cite: 3434-3447]."""
            if kind == VerbKindType.Imp:
                return "it "
            if mood == MoodType.INF:
                return "to "
            if mood == MoodType.IMP and tense == TenseType.PRES and number == NumberType.P:
                return "(you) "
            if mood == MoodType.SUB and tense == TenseType.PRES and person == PersonType.P1 and number == NumberType.P:
#  --  G&L 263 1
                return "let us "
            
            match number:
                case NumberType.S:
                    match person:
                        case PersonType.P1: return "I "
                        case PersonType.P2: return "you "
                        case PersonType.P3: return "he/it "
                case NumberType.P:
                    match person:
                        case PersonType.P1: return "we "
                        case PersonType.P2: return "you "
                        case PersonType.P3: return "they "
            return ""

        def sub_marker() -> str:
            """Determines subjunctive mood markers #[cite: 3505-3506]."""
            return "may/must/should " if mood == MoodType.SUB else ""

        def shall() -> str:
            """Determines future tense auxiliary markers #[cite: 3448-3460]."""
#  --  ACTIVE only  !!!!!!!!!!!!!!!!
            if tense in (TenseType.FUT, TenseType.FUTP):
                if mood in (MoodType.IND, MoodType.SUB):
                    return "shall " if person == PersonType.P1 else "will "
                if mood == MoodType.IMP:
                    return "will " if person == PersonType.P1 else "(shall) "
                if mood == MoodType.INF and tense == TenseType.FUT:
                    return "be about to be "
            return ""

        def have() -> str:
            """Determines perfect system auxiliary markers #[cite: 3461-3469]."""
            if tense in (TenseType.PRES, TenseType.IMPF, TenseType.FUT):
                return ""
            if tense == TenseType.PERF:
#  -- works for INF too
                return "has " if (person == PersonType.P3 and number == NumberType.S) else "have "
            if tense == TenseType.PLUP:
                return "had" if mood == MoodType.IND else "have "
            if tense == TenseType.FUTP:
                return "have "
            return ""

        def been() -> str:
            """Determines passive voice status markers #[cite: 3470-3487]."""
            if voice_val != VoiceType.PASSIVE:
                return ""
            
            match mood:
                case MoodType.IND:
                    match tense:
                        case TenseType.PRES:
                            if person == PersonType.P1 and number == NumberType.S: return "am/am being "
                            if person == PersonType.P3 and number == NumberType.S: return "is/is being "
                            return "are/are being "
                        case TenseType.IMPF:
                            if person in (PersonType.P1, PersonType.P3) and number == NumberType.S: return "was/was being "
                            return "were/were being "
                        case TenseType.FUT: return "be "
                        case TenseType.PERF:
                            if person in (PersonType.P1, PersonType.P3) and number == NumberType.S: return "been/was "
                            return "been/were "
                        case TenseType.PLUP | TenseType.FUTP: return "been "
#  --????????
                case MoodType.INF:
                    return "be " if tense == TenseType.PRES else "been "
                case MoodType.IMP:
                    return "be "
            return ""

        def ed_suffix() -> str:
            """Determines past/passive suffixes and punctuation #[cite: 3488-3504]."""
            match mood:
                case MoodType.IMP:
                    return "!" if voice_val == VoiceType.ACTIVE else "ed!"
                case MoodType.INF:
                    return "" if voice_val == VoiceType.ACTIVE else "ed"
                case MoodType.IND:
                    if voice_val == VoiceType.ACTIVE:
                        match tense:
                            case TenseType.PRES: return "s" if (person == PersonType.P3 and number == NumberType.S) else ""
                            case TenseType.IMPF:
                                if person in (PersonType.P1, PersonType.P3) and number == NumberType.S: return "ed/was ~ing"
                                return "ed/were ~ing"
                            case TenseType.PERF | TenseType.PLUP | TenseType.FUTP: return "ed"
                    else:
                        return "ed"
                case MoodType.SUB:
                    return "ed" if tense in (TenseType.PERF, TenseType.PLUP) else ""
            return ""

        # Logic: Assemble They & Sub & Shall & Have & Been & "~" & Ed #[cite: 3510]
        result = f"{they()}{sub_marker()}{shall()}{have()}{been()}~{ed_suffix()}"
        sys.stdout.write(result)

    @staticmethod
    def put_example_line(configuration:bool ,  ir: InflectionRecord, de: DictionaryEntry) -> None:
        """
        Main execution logic for Put_Example_Line .
        Renders pedagogical English phrases for various Latin parts of speech.
        """
#  --  PUT_EXAMPLE_LINE
        if not word_params.get_flag("Do_Examples") or configuration == ConfigurationType.ONLY_MEANINGS:
            return

        match ir.qual.pofs:
            case PartOfSpeechType.N:
                # Logic: Noun case-specific examples #[cite: 3511-3519]
                match ir.qual.noun.of_case:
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
                    case ComparisonType.COMP: sys.stdout.write("~er; more/too _\n")
                    case ComparisonType.SUPER: sys.stdout.write("~est; most/very\n")

            case PartOfSpeechType.ADV:
                # Logic: Adverb comparison examples #[cite: 3523-3525]
                match ir.qual.adv.comparison:
                    case ComparisonType.COMP: sys.stdout.write("more/too ~(ly)\n")
                    case ComparisonType.SUPER: sys.stdout.write("most/very ~(ly)\n")

            case PartOfSpeechType.V:
#  --  Verb info too much for same line
                # Logic: Standard verb examples #[cite: 3527-3528]
                sys.stdout.write("     ")
                self.put_verb_example(sys.stdout, ir, de.part.v.kind)
                sys.stdout.write("\n")

            case PartOfSpeechType.VPAR:
#  --  Verb info too much for same line
                # Logic: Participle system examples #[cite: 3529-3543]
                match ir.qual.vpar.tense_voice_mood.tense:
                    case TenseType.PERF:
                        sys.stdout.write("~ed  PERF PASSIVE PPL often used as ADJ or N (amatus => belov.ed)\n")
                    case TenseType.PRES:
                        sys.stdout.write("~ing  PRES ACTIVE PPL often used as ADJ or N (lov.ing, curl.y)\n")
                    case TenseType.FUT:
                        if ir.qual.vpar.tense_voice_mood.voice == VoiceType.ACTIVE:
                            sys.stdout.write("about/going/intending/destined to ~  FUT ACTIVE PPL often used as ADJ or N \n")
                        else:
                            # Gerundive/Passive Future Participle logic #[cite: 3534-3543]
                            prefix = "to (/must) be ~ed  FUT PASSIVE PPL, often used as gerund or gerundive "
                            match ir.qual.vpar.of_case:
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
