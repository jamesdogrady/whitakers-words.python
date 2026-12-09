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
import struct
from enum import IntEnum, auto
from typing import Final, List, Optional, TextIO
from pydantic import BaseModel, Field, ConfigDict
from pathlib import Path

# --- Dependencies (Imported from previously migrated modules) ---
from .latin_utils_config import MethodType

class ModeKind(IntEnum):
    TRIM_OUTPUT = 0
    HAVE_OUTPUT_FILE = 1
    WRITE_OUTPUT_TO_FILE = 2
    DO_UNKNOWNS_ONLY = 3
    WRITE_UNKNOWNS_TO_FILE = 4
    IGNORE_UNKNOWN_NAMES = 5
    IGNORE_UNKNOWN_CAPS = 6
    DO_COMPOUNDS = 7
    DO_FIXES = 8
    DO_TRICKS = 9
    DO_DICTIONARY_FORMS = 10
    SHOW_AGE = 11
    SHOW_FREQUENCY = 12
    DO_EXAMPLES = 13
    DO_ONLY_MEANINGS = 14
    DO_STEMS_FOR_UNKNOWN = 15
    # Boundary
    MODE_COUNT = 16


# Constants
MODE_FULL_NAME: Final[str] = "WORD.MOD"
OUTPUT_FULL_NAME: Final[str] = "WORD.OUT"
UNKNOWNS_FULL_NAME: Final[str] = "WORD.UNK"

# Help Text Dictionary (Mapped to Ada Help_Type)
HELP_TEXT: Dict[ModeKind, List[str]] = {
    ModeKind.TRIM_OUTPUT: [
        "This option instructs the program to remove from the Output list of   ",
        "possible constructs those which are least likely.  There is now a fair",
        "amount of trimming, killing LOC and VOC plus removing Uncommon and    ",
        "non-classical (Archaic/Medieval) when more common results are found   ",
        "and this action is requested (turn it off in MDV (!) parameters).     ", #[cite: 17]
        "When a TRIM has been done, Output is usually followed by asterix (*). ",
        "The asterix may be missing depending on where the TRIM is done.       ",
        "There certainly is no absolute assurence that the items removed are   ",
        "not correct, just that they are statistically less likely.            ", #[cite: 18]
        "Note that poets are likely to employ unusual words and inflections for",
        "various reasons.  These may be trimmed out if this parameter in on.   ",
        "When in English mode, trim just reduces the Output to the top six     ",
        "results, if there are that many.  Asterix means there are more.       ", #[cite: 19, 20]
        "                                                The default is Y(es)  "
    ],
    ModeKind.HAVE_OUTPUT_FILE: [
        "This option instructs the program to Create a file which can hold the ",
        "Output for later study, otherwise the results are just displayed on   ", #[cite: 20]
        "the screen.  The Output file is named " + OUTPUT_FULL_NAME.ljust(30),
        "This means that one run will necessarily overWrite a previous run,    ", #[cite: 21]
        "unless the previous results are renamed or copied to a file of another",
        "name.  This is available if the METHOD is INTERACTIVE, no parameters. ",
        "The default is N(o), since this prevents the program from overwriting ",
        "previous work unintentionally.  Y(es) Creates the Output file.        " #[cite: 22]
    ],
    ModeKind.WRITE_OUTPUT_TO_FILE: [
        "This option instructs the program, when HAVE_OUTPUT_FILE is on, to    ",
        "Write results to the file " + OUTPUT_FULL_NAME.ljust(30), #[cite: 22]
        "This option may be turned on and off during running of the program,   ",
        "thereby capturing only certain desired results.  If the option        ", #[cite: 23]
        "HAVE_OUTPUT_FILE is off, the user will not be given a chance to turn  ",
        "this one on. Only for INTERACTIVE running.         Default is N(o).  ", #[cite: 24]
        "This works in English mode, but Output in somewhat different so far.  " #[cite: 25]
    ],
    ModeKind.DO_UNKNOWNS_ONLY: [
        "This option instructs the program to only Output those words that it  ",
        "cannot resolve.  Of course, it has to do processing on all words, but ",
        "those that are found (with prefix/suffix, if that option in on) will  ",
        "be ignored.  The purpose of this option is to allow a quick look to   ", #[cite: 25]
        "determine if the dictionary and process is going to do an acceptable  ", #[cite: 26]
        "job on the current text.  It also allows the user to assemble a list  ",
        "of unknown words to look up manually, and perhaps augment the system  ",
        "dictionary.  For those purposes, the system is usually run with the   ",
        "MINIMIZE_OUTPUT option, just producing a list.  Another use is to run ",
        "without MINIMIZE to an Output file.  This gives a list of the Input   ", #[cite: 27]
        "text with the unknown words, by line.  This functions as a spelling   ",
        "checker for Latin texts.  The default is N(o).                        ",
        "This does not work in English mode, but may in the future.            " #[cite: 28]
    ],
    ModeKind.WRITE_UNKNOWNS_TO_FILE: [
        "This option instructs the program to Write all unresolved words to a  ",
        "UNKNOWNS file named " + UNKNOWNS_FULL_NAME.ljust(30), #[cite: 28]
        "With this option on, the file of unknowns is written, even though     ",
        "the main Output contains both known and unknown (unresolved) words.   ",
        "One may wish to save the unknowns for later analysis, testing, or to  ", #[cite: 29]
        "form the basis for dictionary additions.  When this option is turned  ",
        "on, the UNKNOWNS file is written, destroying any file from a previous ",
        "run.  However, the Write may be turned on and off during a single run ",
        "without destroying the information written in that run.               ",
        "This option is for specialized use, so its default is N(o).           ", #[cite: 30]
        "This does not work in English mode, but may in the future.            "
    ],
    ModeKind.IGNORE_UNKNOWN_NAMES: [
        "This option instructs the program to assume that any capitalized word ",
        "longer than three letters is a proper name. As no dictionary can be  ", #[cite: 30]
        "expected to account for many proper names, many such occur that would ",
        "be called UNKNOWN. This contaminates the Output in most cases, and   ", #[cite: 31, 32]
        "it is often convenient to ignore these spurious UNKNOWN hits. This   ", #[cite: 33]
        "option implements that mode, and calls such words proper names.       ", #[cite: 34]
        "Any proper names that are in the dictionary are handled in the normal ",
        "manner. The default is Y(es).                                         " #[cite: 35]
    ],
    ModeKind.IGNORE_UNKNOWN_CAPS: [
        "This option instructs the program to assume that any all caps word    ",
        "is a proper name or similar designation.  This convention is often    ",
        "used to designate speakers in a discussion or play.  No dictionary can",
        "claim to be exhaustive on proper names, so many such occur that would ",
        "be called UNKNOWN.  This contaminates the Output in most cases, and   ", #[cite: 36]
        "it is often convenient to ignore these spurious UNKNOWN hits.  This   ",
        "option implements that mode, and calls such words names.  Any similar ",
        "designations that are in the dictionary are handled in the normal     ",
        "manner, as are normal words in all caps.    The default is Y(es).     "
    ],
    ModeKind.DO_COMPOUNDS: [
        "This option instructs the program to look ahead for the verb TO_BE (or", #[cite: 37]
        "iri) when it finds a verb participle, with the expectation of finding ",
        "a compound perfect tense or periphrastic. This option can also be a  ", #[cite: 38]
        "trimming of the output, in that VPAR that do not fit (not NOM) will be",
        "excluded, possible interpretations are lost. Default choice is Y(es).", #[cite: 39]
        "This processing is turned off with the choice of N(o).                " #[cite: 40]
    ],
    ModeKind.DO_FIXES: [
        "This option instructs the program, when it is unable to find a proper ",
        "match in the dictionary, to attach various prefixes and suffixes and  ",
        "try again.  This effort is successful in about a quarter of the cases ",
        "which would otherwise give UNKNOWN results, or so it seems in limited ",
        "tests.  For those cases in which a result is produced, about half give", #[cite: 40]
        "easily interpreted Output; many of the rest are etymologically True,  ", #[cite: 41]
        "but not necessarily obvious; about a tenth give entirely spurious     ",
        "derivations.  The user must proceed with caution.                     ",
        "The default choice is Y(es), since the results are generally useful.  ",
        "This processing can be turned off with the choice of N(o).            " #[cite: 42]
    ],
    ModeKind.DO_TRICKS: [
        "This option instructs the program, when it is unable to find a proper ",
        "match in the dictionary, and after various prefixes and suffixes, to  ",
        "try every dirty Latin trick it can think of, mainly common letter     ",
        "replacements like cl -> cul, vul -> vol, ads -> ass, inp -> imp, etc. ", #[cite: 42]
        "Together these tricks are useful, but may give False Positives (>10%).", #[cite: 43]
        "They provide for recognized variants in classical spelling. Most of  ", #[cite: 44]
        "the texts with which this program will be used have been well edited  ",
        "and standardized in spelling. Now, moreover,  the dictionary is being", #[cite: 45]
        "populated to such a state that the hit rate on tricks has fallen to a ",
        "low level. It is very seldom productive, and it is always expensive. ", #[cite: 46, 47]
        "The only excuse for keeping it as default is that now the dictionary  ",
        "is quite extensive and misses are rare. Default is now Y(es).        " #[cite: 48]
    ],
    ModeKind.DO_DICTIONARY_FORMS: [
        "This option instructs the program to Output a line with the forms     ",
        "normally associated with a dictionary entry (NOM and GEN of a noun,   ",
        "the four principal parts of a verb, M-F-N NOM of an adjective, ...).  ",
        "This occurs when there is other Output (i.e., not with UNKNOWNS_ONLY).", #[cite: 48]
        "The default choice is N(o), but it can be turned on with a Y(es).     " #[cite: 49]
    ],
    ModeKind.SHOW_AGE: [
        "This option causes a flag, like '<Late>' to appear for inflection or  ",
        "form in the Output.  The AGE indicates when this word/inflection was  ",
        "in use, at least from indications is dictionary citations.  It is     ",
        "just an indication, not controlling, useful when there are choices.   ", #[cite: 49]
        "No indication means that it is common throughout all periods.         ", #[cite: 50]
        "The default choice is Y(es), but it can be turned off with a N(o).    "
    ],
    ModeKind.SHOW_FREQUENCY: [
        "This option causes a flag, like '<rare>' to appear for inflection or  ",
        "form in the Output. The FREQ is indicates the relative usage of the  ", #[cite: 51]
        "word or inflection, from indications is dictionary citations. It is  ", #[cite: 52]
        "just an indication, not controlling, useful when there are choices.   ", #[cite: 53]
        "No indication means that it is common throughout all periods.         ", #[cite: 54]
        "The default choice is Y(es), but it can be turned off with a N(o).    " #[cite: 55]
    ],
    ModeKind.DO_EXAMPLES: [
        "This option instructs the program to provide examples of usage of the ",
        "cases/tenses/etc. that were constructed.  The default choice is N(o). ", #[cite: 55]
        "This produces lengthy Output and is turned on with the choice Y(es).  "
    ],
    ModeKind.DO_ONLY_MEANINGS: [
        "This option instructs the program to only Output the MEANING for a    ",
        "word, and omit the inflection details.  This is primarily used in     ", #[cite: 56]
        "analyzing new dictionary material, comparing with the existing.       ",
        "However it may be of use for the translator who knows most all of     ",
        "the words and just needs a little reminder for a few.                 ",
        "The default choice is N(o), but it can be turned on with a Y(es).     " #[cite: 57]
    ],
    ModeKind.DO_STEMS_FOR_UNKNOWN: [
        "This option instructs the program, when it is unable to find a proper ",
        "match in the dictionary, and after various prefixes and suffixes, to  ",
        "list the dictionary entries around the unknown. This will likely     ", #[cite: 58]
        "catch a substantive for which only the ADJ stem appears in dictionary,",
        "an ADJ for which there is only a N stem, etc.  This option should     ",
        "probably only be used with individual UNKNOWN words, and off-line     ",
        "from full translations, therefore the default choice is N(o).         ", #[cite: 59]
        "This processing can be turned on with the choice of Y(es).            " #[cite: 60]
    ]
}

class WordParameters(BaseModel):
    model_config = ConfigDict(validate_assignment=True)
    
    # Matches Ada Default_Mode_Array #[cite: 13-16]
    flags: List[bool] = Field(default_factory=lambda: [
        True,  # TRIM_OUTPUT
        False, # HAVE_OUTPUT_FILE
        False, # WRITE_OUTPUT_TO_FILE
        False, # DO_UNKNOWNS_ONLY
        False, # WRITE_UNKNOWNS_TO_FILE
        True,  # IGNORE_UNKNOWN_NAMES
        True,  # IGNORE_UNKNOWN_CAPS
        True,  # DO_COMPOUNDS
        True,  # DO_FIXES
        True,  # DO_TRICKS
        True,  # DO_DICTIONARY_FORMS
        False, # SHOW_AGE
        False, # SHOW_FREQUENCY
        False, # DO_EXAMPLES
        False, # DO_ONLY_MEANINGS
        False  # DO_STEMS_FOR_UNKNOWN
    ])

    def to_bytes(self) -> bytes:
        """Converts flags to a binary format compatible with Ada Boolean array."""
        # Ada Booleans are typically 1 byte: 0x00 (False), 0x01 (True)
        return struct.pack(f'{len(self.flags)}?', *self.flags)

    @classmethod
    def from_bytes(cls, data: bytes) -> 'WordParameters':
        """Creates instance from Ada binary data."""
        unpacked = struct.unpack(f'{ModeKind.MODE_COUNT}?', data)
        return cls(flags=list(unpacked))

class WordParametersService:
    def __init__(self):
        self.config_dir = Path(".")
        self.words_mode = WordParameters()
        self.output_file = None
        self.unknowns_file = None
        self.change_parameter_character = '#'
        self.change_language_character = '~'
        self.mode = MethodType.Interactive

    def put_modes(self):
        """Saves modes to WORD.MOD in a formatted text style #[cite: 65-66]."""
        mode_path = self.config_dir / MODE_FULL_NAME
        with open(mode_path, "w") as f:
            for kind in ModeKind:
                if kind == ModeKind.MODE_COUNT: continue
                # Emulate Ada's Set_Col(35)
                name = kind.name.ljust(34)
                val = "Y" if self.words_mode.flags[kind] else "N"
                f.write(f"{name}{val}\n")

    def inquire(self, kind: ModeKind):
        """Recursive inquiry logic ."""
        current_val = "Y" if self.words_mode.flags[kind] else "N"
        prompt = f"{kind.name} ?".ljust(44) + f"(Currently  {current_val} => "
        
        user_input = input(prompt).strip().upper()

        if not user_input:
            return # Return accepts current value #[cite: 77]
        
        if user_input == " ":
            raise StopIteration("Blank Input - skipping rest of parameters")

        if user_input == "?":
            for line in HELP_TEXT.get(kind, ["No help available."]):
                print(line)
            self.inquire(kind)
        else:
            self.words_mode.flags[kind] = (user_input == "Y")

    def change_parameters(self):
        """Interactive parameter setup #[cite: 77-99]."""
        print("To set/change parameters reply Y/y or N/n. Return accepts current value.")
        print("A '?' reply gives information/help on that parameter. A space skips the rest.\n")
        
        try:
            for kind in ModeKind:
                if kind == ModeKind.MODE_COUNT: continue
                
                # Logic branch for Output File dependencies #[cite: 83-86]
                if kind == ModeKind.WRITE_OUTPUT_TO_FILE and not self.words_mode.flags[ModeKind.HAVE_OUTPUT_FILE]:
                    continue
                
                self.inquire(kind)
                
            save = input("Do you wish to save this set of parameters? Y or N (Default) => ").strip().upper()
            if save == "Y":
                self.put_modes()
                print(f"MODE_ARRAY saved in file {MODE_FULL_NAME}")
                
        except StopIteration:
            print("Blank Input, skipping the rest of CHANGE_PARAMETERS")

    def initialize(self):
        """Coordinates initialization #[cite: 100-111]."""
        # 1. Attempt to load existing modes
        try:
            mode_path = self.config_dir / MODE_FULL_NAME
            if mode_path.exists():
                # Simplified text-based read matching Ada Get_Modes #[cite: 67-70]
                with open(mode_path, "r") as f:
                    for line in f:
                        parts = line.split()
                        if len(parts) >= 2:
                            kind_name, val = parts[0], parts[1]
                            if kind_name in ModeKind.__members__:
                                self.words_mode.flags[ModeKind[kind_name]] = (val == "Y")
                print("MODE_FILE found - Using those modes and parameters")
        except Exception:
            print("MODE_FILE corrupted - Default modes used")

        # 2. File handle management #[cite: 108-111]
        if self.words_mode.flags[ModeKind.HAVE_OUTPUT_FILE]:
            self.output_file = open(self.config_dir / OUTPUT_FULL_NAME, "a")
            
        if self.words_mode.flags[ModeKind.WRITE_UNKNOWNS_TO_FILE]:
            self.unknowns_file = open(self.config_dir / UNKNOWNS_FULL_NAME, "a")
    
    def get_flag(self, flag_name: str) -> bool:
        return self.words_mode.flags[ModeKind[flag_name.upper()]]

    def set_flag(self, flag_name: str, value:bool) -> None:
        self.words_mode.flags[ModeKind[flag_name.upper()]] = value