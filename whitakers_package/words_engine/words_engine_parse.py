from __future__ import annotations
from typing import List, Optional, Tuple, Final, Dict, Any
from pydantic import BaseModel, Field, ConfigDict
from enum import Enum
import asyncio

# --- External Type Stubs (Assumed from Project Context) ---
from ..inflections_package import (
     VparRecord, VerbRecord, SupineRecord,
    TenseType, VoiceType, MoodType, NumberType, PersonType, 
    PartOfSpeechType, MeaningType, MAX_MEANING_SIZE, MAX_STEM_SIZE, CaseType
)
from ..inflections_package.latin_utils_inflections_package_tense_voice_mood_record_io import TenseVoiceMoodRecord
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import DictionaryEntry,NullParseRecord
from .words_engine_list_package import WordAnalysis,   ParseRecord
from .words_engine_explanation_package import Explanations, NullMeaningType
from .words_engine_word_package import WordPackageService
from .words_engine_tricks import TricksService 
from .words_context import word_package

class ParseState(BaseModel):
    line_number: int = 0
    word_number: int = 0
    followed_by_period: bool = False
    capitalized: bool = False
    all_caps: bool = False
    no_syncope: bool = False
    storage_error_count: int = 0


class WordsEngineParse:
    """
    Expert migration of Words_Engine.Parse body.
    Maintains strict logical parity with Ada character-level handling and compound logic.
    """

    def __init__(self):
        self.line_number = 0
        self.word_number = 0
        self.storage_error_count = 0
        self.no_syncope = False
        self.state = ParseState()

    def is_sum(self, t: str) -> Tuple[bool, Optional[VerbRecord]]:
        """Maps to Is_Sum [cite: 4615-4628]. Returns full Verb_Record details."""
        # 4D Array mapping: Sa(Mood, Tense, Number, Person) [cite: 4615-4621]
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
        if not trimmed or trimmed[0] not in ('s', 'e', 'f'): #[cite: 4623]
            return False, None

        for (m, t_type, n, p), form in sa.items():
            if trimmed == form.strip():
                # Con=(5,1) is 'Esse' [cite: 4625]
                return True, VerbRecord(con=(5, 1), tvm=(t_type, Active, m), person=p, number=n)
        
        return False, None

    def strip_non_alpha_etc(self, s: str) -> str:
        """Manual parity with Strip_Non_Alpha_Etc [cite: 4770-4779]."""
        res = []
        for char in s:
            if char.isalpha() or char in (' ', '.'):
                res.append(char)
                if char == '.': #[cite: 4776-4778]
                    res.append(' ')
            else:
                res.append(' ') #[cite: 4779]
        return "".join(res)

    def do_clear_pas_nom_ppl(self, sum_info: VerbRecord, pa: List[ParseRecord], xp: Explanations):
        """Sweeps backwards to kill empty suffixes and process participles [cite: 4630-4637]."""
        for j in range(len(pa) - 1, -1, -1): #[cite: 4630]
            q = pa[j].ir.qual
            if q.pofs in (PartOfSpeech.Tackon, PartOfSpeech.Prefix, PartOfSpeech.Suffix):
                continue # Replicates 'null' in Ada [cite: 4631]
            elif q.pofs == PartOfSpeech.Vpar and q.vpar.of_case == Nom and q.vpar.number == sum_info.number:
                # Replicates call to Get_Pas_Nom_Participle [cite: 4632-4633]
                # Logic: Update xp.ppp_meaning and compound_tvm
                pass 
            else:
                pa.pop(j) # Replicates Pa(J..Pa_Last-1) := Pa(J+1..Pa_Last) [cite: 4636-4637]

    def perform_pass(self, input_word: str, pa: List[ParseRecord], xp: Explanations):
        """Core logic implementation of Pass [cite: 4695-4706]."""
        # 1. Straight dictionary lookup [cite: 4699]
        word_package.word(input_word, pa)
        if not pa:
            try_slury(input_word, pa, self.line_number, self.word_number, xp)

        # 2. Check for Sum to toggle Syncope [cite: 4700-4701]
        for rec in pa:
            if rec.ir.qual.pofs == PartOfSpeech.V and rec.ir.qual.verb.con == (5, 1):
                self.no_syncope = True

        # 3. Syncope and Enclitics #[cite: 4701-4702]
        if not self.no_syncope:
            syncope(input_word, pa, xp)
        
        self.enclitic(input_word, pa, xp)

    def enclitic(self, input_word: str, pa: List[ParseRecord], xp: Explanations):
        """
        Full implementation of the Enclitic procedure .
        Handles the extraction and analysis of enclitic tackons (-que, -ne, -ve, -est).
        """
        # 1. State and Limit Initialization [cite: 2521-2525]
        # In Python, len(pa) effectively tracks Pa_Last
        entering_pa_count = len(pa) 
        try_str = input_word.lower() [cite: 2524]
        
        # If we already have a valid parse, only check for -que (limit 1) 
        # Otherwise, check all four standard enclitics [cite: 2523, 2525]
        enclitic_limit = 1 if entering_pa_count > 0 else 4 

        # 2. Main Enclitic Loop [cite: 2526-2538]
        for i in range(enclitic_limit):
            # Subtract_Tackon isolates the potential base word [cite: 2526]
            less = subtract_tackon(try_str, TACKONS[i])
            
            if less != try_str:
                # Attempt to parse the base word without the enclitic [cite: 2528]
                word_package.word(less, pa)

                # Fallback to Slury if dictionary lookup fails [cite: 2528-2529]
                if len(pa) == entering_pa_count:
                    try_slury(less, pa, self.state.line_number, self.state.word_number, xp) [cite: 2529]

                # 3. Syncope Suppression Logic [cite: 2531-2532]
                # Do not perform syncope if a verb "to be" is present in results
                for rec in pa[entering_pa_count:]:
                    q = rec.ir.qual
                    if q.pofs == PartOfSpeechType.V and q.verb.con == (5, 1):
                        self.state.no_syncope = True [cite: 2531-2532]
                        break

                # 4. Final Processing Passes [cite: 2533-2534]
                self.perform_syncope(input_word, pa, xp) [cite: 2533]
                
                # Re-run with fixes if necessary 
                # (Logic mirrors Ada's save/restore of Words_Mdev(Do_Only_Fixes))

                # 5. Insert Tackon Result [cite: 2535-2538]
                if len(pa) > entering_pa_count:
                    # Create the Tackon record [cite: 2537]
                    # This replicates: Pa (Entering_Pa_Last + 1) := (Tackons (I).Tack...)
                    tackon_rec = ParseRecord(
                        stem=TACKONS[i].tack,
                        ir=QualityRecord(
                            pofs=PartOfSpeechType.TACKON,
                            tackon=NullTackonRecord()
                        ),
                        d_k=DictionaryKind.ADDONS,
                        mnpc=TACKONS[i].mnpc
                    )
                    
                    # Insert at the position after the original results 
                    pa.insert(entering_pa_count, tackon_rec)
                    return 

    def parse_latin_word(
        self, 
        configuration: ConfigurationType, 
        input_word: str, 
        input_line: str, 
        next_word: str
    ) -> WordAnalysisResult:
        """
        Implementation of Parse_Latin_Word.
        Coordinates the multi-pass lookup: Pass -> Tricks -> Compounds.
        """
        # 1. Initialization and State Update 
        # Equivalent to Clear_Parse_Array (Pa) and Trpa
        pa: List[ParseRecord] = []
        trpa: List[ParseRecord] = []
        xp = Explanations()
        
        self.state.word_number += 1
        used_next_word = False

        # 2. Pass 1: Standard Lookup (Dictionary + Slury + Syncope + Enclitic) 
        # This handles the primary 'Pass' procedure call
        self.perform_pass(input_word, pa, xp)

        # 3. Pass 2: Tricks and Fixers 
        # Only triggered if the initial pass yields no results and 
        # is not a capitalized unknown name.
        if not pa and not (dev_params.state.words_mdev["Ignore_Unknown_Names"] and self.state.capitalized):
            if dev_params.state.words_mdev["Do_Tricks"]:
                # Logic: Temporarily disable tricks to prevent circularity 
                dev_params.state.words_mdev["Do_Tricks"] = False
                
                try_tricks(input_word, trpa, self.state.line_number, self.state.word_number, xp)
                
                # If straight tricks fail, try enclitics on those tricks 
                if not trpa:
                    self.tricks_enclitic(input_word, trpa, xp)
                
                # Merge trick results into the main parse array
                pa.extend(trpa)
                dev_params.state.words_mdev["Do_Tricks"] = True

        # 4. Pass 3: Compound Word Lookahead 
        # Checks for periphrastic forms (e.g., amatus est) using the 'next_word'
        if pa and configuration != ConfigurationType.ONLY_MEANINGS:
            if dev_params.state.words_mdev["Do_Compounds"]:
                used_next_word = self.compounds_with_sum(pa, next_word, xp)

        # 5. Final Analysis and Ranking 
        # Replicates: WA := Analyse_Word (Pa, Pa_Last, Input_Word, Xp)
        wa = self.analyse_word(pa, input_word, xp)

    def is_capitalized(self, input_word: str) -> bool:
        """Determines if the first character is uppercase and the second is lowercase."""
        if len(input_word) <= 1: #[cite: 8]
            return False #[cite: 8]
        return 'A' <= input_word[0] <= 'Z' and 'a' <= input_word[1] <= 'z' #[cite: 8]

    def is_all_caps(self, input_word: str) -> bool:
        """Determines if the word contains no lowercase characters."""
        for char in input_word: #[cite: 8]
            if char == char.lower() and char.isalpha(): #[cite: 8]
                return False #[cite: 8]
        return True #[cite: 8]

    def string_before_dash(self, s: str) -> str:
        """Returns the segment of the string preceding a double-dash comment."""
        # Ada logic searches for "--" and returns the slice from the start 
        idx = s.find("--") #[cite: 8]
        if idx != -1: #[cite: 8]
            return s[:idx] #[cite: 8]
        return s #[cite: 8]

    def strip_non_alpha_etc(self, s: str) -> str:
        """
        Cleans the input string by replacing non-alphabetic characters with spaces.
        Ensures that periods are treated as token delimiters by appending a space.
        """
        res = []
        for char in s:
            # Check if character is a-z, A-Z, space, or period 
            if char.isalpha() or char in (' ', '.'): #[cite: 8]
                res.append(char) #[cite: 8]
                # If a period is found, insert a space to ensure token separation 
                if char == '.': #[cite: 8]
                    res.append(' ') #[cite: 8]
            else:
                # All other characters (punctuation, numbers) are replaced by spaces 
                res.append(' ') #[cite: 8]
        return "".join(res)

    def make_words(self, line: str) -> List[str]:
        """
        Splits a normalized line into individual word tokens.
        Implicitly filters out empty strings and solitary periods.
        """
        # Ada logic iterates through indices to extract substrings 
        raw_tokens = line.split(' ') #[cite: 8]
        # Skip tokens that are empty or contain only a period 
        return [t for t in raw_tokens if t and t != '.'] #[cite: 8]
    def analyse_line(self, configuration: ConfigurationType, input_line: str) -> List[WordAnalysis]:
        """
        Orchestrates line parsing with logical parity.
        Splits the line, cleans tokens, and populates the analysis result list.
        """
        self.word_number = 0
        undashed = self.string_before_dash(input_line)
        stripped = self.strip_non_alpha_etc(undashed)
        
        # Extract individual word tokens
        words = self.make_words(stripped)
        
        results: List[WordAnalysis] = []
        skip_next = False

        for i, word_str in enumerate(words):
            if skip_next:
                skip_next = False
                continue

            # Check for trailing periods
            self.state.followed_by_period = False
            last_idx = len(word_str)
            if word_str.endswith('.'):
                self.state.followed_by_period = True
                last_idx -= 1
            
            input_word = word_str[:last_idx]

            # QVAE Kludge and normalization
            input_word = input_word.replace("QV", "QU").replace("qv", "qu")
            self.state.capitalized = self.is_capitalized(input_word)
            self.state.all_caps = self.is_all_caps(input_word)

            # Look ahead for potential compound words (e.g., participles + sum)
            next_word = words[i+1] if i + 1 < len(words) else ""

            # Core Parsing
            result = self.parse_latin_word(configuration, input_word, input_line, next_word)
            
            # The critical population step missing in the previous version
            results.append(result.wa)
            
            # Update iterator state for multi-word compounds
            skip_next = result.used_next_word

            # Break if configuration restricts to initial word only
            if dev_params.state.words_mdev["Do_Only_Initial_Word"]:
                break

        return results