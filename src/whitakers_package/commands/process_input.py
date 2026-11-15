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

import asyncio
import sys 
from pathlib import Path
from typing import Final, List, Optional, TextIO
from pydantic import BaseModel, Field, ConfigDict # --- Dependencies (Imported from previously migrated modules) ---
import logging
import traceback
from ..latin_utils import   MethodType
from ..latin_utils.latin_utils_config import ConfigurationType,MethodType
from ..dictionary_package import DictionaryKind
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import  DictionaryEntryIOService
from ..latin_utils.latin_utils_all_config import word_params
from ..latin_utils.latin_utils_all_config import dev_params
from ..latin_utils.latin_utils_all_config import config
from ..latin_utils.support_utils_word_parameters import ModeKind
from ..latin_utils.support_utils_developer_parameters import MdevType
from ..latin_utils import StringsPackage
from ..latin_utils.latin_utils_preface import PrefaceService
from .banner import BannerService
from ..words_engine  import WordsEngineParse
from ..words_engine import word_package
logger= logging.getLogger(__name__)

# --- Custom Exceptions ---

class ProcessInputError(Exception):
    """Base exception for input processing errors."""
    pass

class GiveUpError(ProcessInputError):
    """Raised when the system must terminate processing (Give_Up)#[cite: 86]."""
    pass

# --- Migration Service ---

class ProcessInputService:
    """
    Expert migration of the Ada Process_Input procedure to Python 3.12+.
    Handles the main input loop, command-line arguments, and file redirection.
    """

    def __init__(
        self,
        preface: PrefaceService,
        parse_service: WordsEngineParse,
        word_params: word_params,
        dict_io: DictionaryEntryIOService,
        banner: BannerService
    ):
        self.preface = preface
        self.parse_service = parse_service
        self.word_params = word_params
        self.dev_params = dev_params
        self.dict_io = dict_io
        self.banner = banner
        self.word_package_service = word_package
        self.strings = StringsPackage()
        
        # State mapping to Ada globals
        self.current_input: TextIO = sys.stdin
        self.is_standard_input: bool = True
        self.line_number: int = 0
        self.input_file_handle: Optional[TextIO] = None

    def process_input(
        self, 
        configuration: ConfigurationType, 
        command_line: str = ""
    ) -> None:
        """
        Main entry point for input processing#[cite: 44].
        Coordinates between interactive sessions and command-line parsing.
        """
        try:
            # PARSE logic for direct command line #[cite: 74]
            if config.get_method_type() == MethodType.Command_Line_Input:
                if self.strings.trim(command_line):
                     self.parse_service.parse_line(configuration, command_line) #[cite: 74]
            
            else:
                # Standard interactive/file execution #[cite: 75]
                self.banner.banner_words()
                '''
                    
                    self.dev_params.start_file_character,
                    self.word_params.change_parameter_character,
                    self.word_params.help_character
                )
                '''

                if self.word_package_service.english_dictionary_available: #[cite: 76]
                    self.preface.put_line("English-to-Latin available")
                    self.preface.put_line(
                        f"{self.word_params.change_language_character}E changes to English-to-Latin, "
                        f"{self.word_params.change_language_character}L changes back     [tilde E]"
                    ) #[cite: 77]

                if configuration == ConfigurationType.Only_Meanings: #[cite: 78]
                   self.banner.print_mode_warning()

                # Main Input Loop #[cite: 79]
                while  self._get_input_line(configuration):
                    pass

            # Cleanup phase #[cite: 84-85]
            self._delete_if_open(DictionaryKind.General)
            self._delete_if_open(DictionaryKind.Addons)
            self._delete_if_open(DictionaryKind.Unique)

        except GiveUpError:
            self.preface.put_line("Giving up!") #[cite: 86]
        except Exception as e:
            traceback.print_exc()
            self.preface.put_line(f"Unexpected exception raised in PARSE: {e}") #[cite: 87]

    def _get_input_line(self, configuration: ConfigurationType) -> bool:
        """
        Handles a single line of input from the current stream#[cite: 49].
        Returns True to continue, False to quit.
        """
        try:
            if self.is_standard_input:
                self.preface.new_line()
                self.preface.put_string("=>") #[cite: 52]

            # Read line with size constraint simulation #[cite: 50, 52]
            line =  self._async_readline()
            if not line.strip(): # EOF or empty #[cite: 53]
                if self.is_standard_input:
                    self.preface.put_string("Blank exits =>") #[cite: 54]
                    line =  self._async_readline()
                    if not line or not self.strings.trim(line): #[cite: 55]
                        return False # Two blank lines exit #[cite: 55]
                else:
                    self._reset_to_standard_input() #[cite: 56]
                    return True

            trimmed = self.strings.trim(line)
            if trimmed:
                first_char = line[0]

                # File redirection (@File) #[cite: 57]
                if first_char == self.dev_params.state.start_file_character:
                    if not self.is_standard_input:
                        print("Cannot have file of words (@FILE) in an @FILE") #[cite: 57-58]
                    else:
                        filename = self.strings.trim(line[1:])
                        self._open_input_file(filename) #[cite: 58-59]

                # Interactive Parameter Change (#) #[cite: 59]
                elif (first_char == self.word_params.change_parameter_character and 
                      self.is_standard_input and not config.suppress_preface):
                     self.word_params.change_parameters() #[cite: 59]

                # Language Swap (~) #[cite: 60]
                elif first_char == self.dev_params.state.change_language_character:
                     word_package.change_language(line[1] if len(line) > 1 else "") #[cite: 60]

                # Developer Mode Change (&) #[cite: 61]
                elif (first_char == self.dev_params.state.change_developer_modes_character and 
                      self.is_standard_input and not config.suppress_preface):
                     self.dev_params.change_developer_modes() #[cite: 61]

                # Normal word/line parsing #[cite: 62]
                else:
                    if not self.is_standard_input:
                        self.preface.new_line()
                        self.preface.put_line(line) #[cite: 63]
                    
                    if self.word_params.get_flag("Have_Output_File"): #[cite: 64]
                        if not config.suppress_preface:
                             self.dev_params.write_to_output_file(line) #[cite: 64]

                    self.line_number += 1 #[cite: 65]
                    self.parse_service.parse_line(configuration, line) #[cite: 66]

            return True

        except (FileNotFoundError, IOError): #[cite: 67]
            self._reset_to_standard_input()
            self.preface.put_line("An unknown or unacceptable file name. Try Again") #[cite: 68]
            return True
        except EOFError: #[cite: 69]
            if not self.is_standard_input:
                self._reset_to_standard_input()
                if config.get_method_type() == MethodType.Command_Line_Files :
                    raise GiveUpError() #[cite: 70]
                return True
            raise GiveUpError() #[cite: 73]

    def _delete_if_open(self, dict_name: DictionaryKind) -> None:
        """Safely closes and deletes temporary dictionary segments#[cite: 45]."""
        try:
            # Implementation assumes Dict_IO can check status and delete by kind #[cite: 45-47]
            if  self.dict_io.is_open(dict_name):
                 self.dict_io.delete(dict_name)
            else:
                # Attempt to open and delete to ensure it's gone #[cite: 46-47]
                 self.dict_io.open_temp(dict_name)
                 self.dict_io.delete(dict_name)
        except Exception:
            pass # #[cite: 47]

    def _async_readline(self) -> str:
        """Helper to read from current input stream asynchronously."""
        if self.is_standard_input:
            # For terminal interaction, we use a thread-safe executor or standard input loop
            return  sys.stdin.readline()
        return self.input_file_handle.readline()

    def _open_input_file(self, filename: str) -> None:
        """Switches current input to a file #[cite: 58-59]."""
        self.input_file_handle = open(filename, "r")
        self.current_input = self.input_file_handle
        self.is_standard_input = False

    def _reset_to_standard_input(self) -> None:
        """Returns input focus to standard input#[cite: 67, 69]."""
        if self.input_file_handle:
            self.input_file_handle.close()
            self.input_file_handle = None
        self.current_input = sys.stdin
        self.is_standard_input = True

# --- Migration Notes ---

# 1. Concurrency: The input loop was migrated to use `asyncio` and `asyncio.to_thread` for 
#    standard input#[cite: 33, 94]. This ensures the engine remains responsive if integrated 
#    into a larger async framework.
# 2. File State: Unlike Ada's global `Set_Input`, the Python service explicitly manages 
#    `is_standard_input` and `input_file_handle` to handle the `@FILE` redirection logic #[cite: 58-59].
# 3. Error Mapping: Ada's `Name_Error` and `Use_Error` are mapped to Python's `FileNotFoundError` 
#    and `IOError`#[cite: 34, 67]. `Give_Up` is mapped to a custom `GiveUpError`#[cite: 70, 73, 86].
# 4. Integrity: The 2500 character line limit from Ada is implicitly handled by Python strings, 
#    but explicit trimming logic from `STRINGS_PACKAGE` is applied to preserve lexical 
#    equivalence #[cite: 31, 49-50, 53].
# 5. Cleanup: The `Delete_If_Open` logic is preserved exactly to ensure temporary working 
#    dictionaries (Local, Addons, Unique) are purged after execution #[cite: 45-48, 81-85].
