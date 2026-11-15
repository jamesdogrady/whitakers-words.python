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
from typing import List, NoReturn
import logging
import traceback

# --- Dependencies (Imported from previously migrated modules) ---
from ..latin_utils import   MethodType
from ..latin_utils.latin_utils_config import ConfigurationType,MethodType
from ..latin_utils import PrefaceService
from .banner import BannerService
from .process_input import ProcessInputService
from ..words_engine import WordsEngineParse, word_package
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import DictionaryEntryIOService
#from ..words_engine import ListPackageService, WordService 
from ..words_engine.words_engine_list_package import ListPackageService, WordAnalysis
from ..words_engine.words_engine_word_package import WordPackageService
from ..latin_utils.latin_utils_all_config import dev_params
from ..latin_utils.latin_utils_all_config import word_params
from ..latin_utils.latin_utils_all_config import config
from ..words_engine import InitializationService
from ..support_utils.initialize_logging import initialize_logging
# --- Custom Exceptions ---


logger = logging.getLogger(__name__)

class WordsMainError(Exception):
    """Base exception for the WORDS_MAIN top-level procedure."""
    pass

# --- Logic Implementation ---

class WordsMainService:
    """
    Expert migration of the Ada WORDS_MAIN procedure to Python 3.12+.
    Serves as the primary entry point controller for the Latin dictionary engine.
    """

    def __init__(self, args: List[str]):
        self.args = args[1:]  # Exclude script name (sys.argv[0])
        self.suppress_preface = False;
        # this mattters for interactive non-interactive
        self.preface = PrefaceService()
        
        # Core Engine Services
        self.dev_params = dev_params
        self.word_params = word_params
        self.dict_io = DictionaryEntryIOService()
        self.parse_service = WordsEngineParse()
        self.banner = BannerService(self.preface)
        
        # Input Processor
        self.processor = ProcessInputService(
            preface=self.preface,
            parse_service=self.parse_service,
            word_params=self.word_params,
            dict_io=self.dict_io,
            banner=self.banner
        )

    def run(self, configuration: ConfigurationType = ConfigurationType.User_Version) -> NoReturn:
        """
        Main execution flow mapping to 'procedure WORDS_MAIN'.
        Coordinates initialization and hands off to the input processor.
        """
        try:
            arg_count = len(self.args)
            method = None
            input_line = ""
            arguments_start=0

            if arg_count == 0:
                # Simple WORDS execution
                method = MethodType.Interactive
                config.set_method(method)
                self.suppress_preface = False
                InitializationService.initialize_engine()
                logger.info("WordsMainService:  calling process_input -- Interactive mode")
                self.processor.process_input(configuration=configuration)

            else:
                self.suppress_preface = True
                InitializationService.initialize_engine()

                if arg_count == 1:
                    input_name = self.args[0].strip()
                    try:
                        # Try to open as file (The Ada NAME_ERROR kludge)
                        with open(input_name, 'r') as in_file:
                            method = MethodType.Command_Line_Files
                            config.set_method(method)
                            sys.stdin = in_file  # Redirect input
                            logger.info("WordsMainService:  calling process_input -- input file")
                            self.processor.process_input(configuration=configuration)
                            sys.stdin = sys.__stdin__ # Restore
                    except FileNotFoundError:
                        # Triggers on INPUT - Raised NAME_ERROR therefore it's a word
                        method = MethodType.Command_Line_Input
                        config.set_method(method)

                elif arg_count == 2:
                    input_name = self.args[0].strip()
                    output_name = self.args[1].strip()

                    if input_name.startswith(word_params.change_language_character):
                        if len(input_name) > 1:
                            word_package.change_language(input_name[1])
                            arguments_start = 1
                            method = MethodType.Command_Line_Input
                            config.set_method(method)
                    else:
                        try:
                            # Try to open files (The Ada NAME_ERROR kludge)
                            in_file = open(input_name, 'r')
                            out_file = open(output_name, 'w')
                            
                            method = MethodType.Command_Line_Files
                            config.set_method(method)
                            sys.stdin = in_file
                            sys.stdout = out_file

                            self.suppress_preface = True
                            self.word_params.output_screen_size = sys.maxsize

                            logger.info("WordsMainService:  calling process_input -- input and output file")
                            self.processor.process_input(configuration=configuration)

                            # Clean up
                            sys.stdin = sys.__stdin__
                            sys.stdout = sys.__stdout__
                            in_file.close()
                            out_file.close()

                        except FileNotFoundError:
                            method = MethodType.Command_Line_Files
                            # Clean up partial opens if needed
                            if 'in_file' in locals() and not in_file.closed: in_file.close()

                elif arg_count == 3:
                    arg1 = self.args[0].strip()
                    if arg1.startswith(word_params.change_language_character):
                        if len(arg1) > 1:
                            word_package.change_language(arg1[1])
                            arguments_start = 1
                            method = MethodType.Command_Line_Input
                            config.set_method(method)
                    else:
                        method = MethodType.Command_Line_Input
                        config.set_method(method)
                else:
                    # More than three arguments
                    method = MethodType.Command_Line_Input
                    config.set_method(method)

                # Process words in command line if we fell back to this method
                if method == MethodType.Command_Line_Input:
                    config.set_method(method)
                    self.suppress_preface = True
                    # Assemble Input words, truncated to 250 chars as per Ada spec
                    assembled_args = " ".join([arg.strip() for arg in self.args[arguments_start:]])
                    input_line = assembled_args[:250]
                    self.processor.process_input(configuration=configuration, command_line=input_line)

        except Exception as e:
            # Ada: exception when others => PUT_LINE("WORDS_MAIN terminated...");
            self.preface.put_line(f"\nWORDS_MAIN terminated on an exception: {e}")
            traceback.print_exc()
            sys.exit(1)
        
        sys.exit(0)

# --- Public API / Entry Point ---

async def main():
    """Execution entry point for the standalone WORDS application."""
    initialize_logging()
    service = WordsMainService(sys.argv)
    logger.parse("HELLO")
    
    # Default to USER_VERSION as per original procedure spec
    await service.run(ConfigurationType.User_Version)

def tracefunc(frame, event, arg, indent=[0]):
    if event == "call":
        indent[0] += 2
        print("-" * indent[0] + "> call function", frame.f_code.co_name)
    elif event == "return":
          print("<" + "-" * indent[0], "exit function", frame.f_code.co_name)
          indent[0] -= 2
    return tracefunc

if __name__ == "__main__":
#    sys.setprofile(tracefunc)
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        # Graceful exit for interactive users
        sys.exit(0)
