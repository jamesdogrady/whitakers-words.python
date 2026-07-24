import asyncio
import sys
from typing import List, NoReturn

# --- Dependencies (Imported from previously migrated modules) ---
from ..support_utils import   ExecutionMethod
from ..latin_utils.latin_utils_config import ConfigurationType
from ..support_utils import WordParametersService
from ..support_utils import DeveloperParametersService
from ..latin_utils import PrefaceService
from .banner import BannerService
from .process_input import ProcessInputService
from ..words_engine import WordsEngineParse
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import DictionaryEntryIOService
#from ..words_engine import ListPackageService, WordService 
from ..words_engine.words_engine_list_package import ListPackageService, WordAnalysis
from ..words_engine.words_engine_word_package import WordPackageService
from ..words_engine import dev_params
from ..words_engine import word_params
from ..words_engine import InitializationService

# --- Custom Exceptions ---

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
            arguments_start = 0
            method = None
            input_line = ""

            if arg_count == 0:
                # Simple WORDS execution
                method = ExecutionMethod.INTERACTIVE
                self.suppress_preface = False
                InitializationService.initialize_engine()
                self.processor.process_input(configuration=configuration)

            else:
                self.suppress_preface = True
                InitializationService.initialize_engine()

                if arg_count == 1:
                    input_name = self.args[0].strip()
                    try:
                        # Try to open as file (The Ada NAME_ERROR kludge)
                        with open(input_name, 'r') as in_file:
                            method = ExecutionMethod.COMMAND_LINE_FILES
                            sys.stdin = in_file  # Redirect input
                            self.processor.process_input(configuration=configuration)
                            sys.stdin = sys.__stdin__ # Restore
                    except FileNotFoundError:
                        # Triggers on INPUT - Raised NAME_ERROR therefore it's a word
                        method = ExecutionMethod.COMMAND_LINE_INPUT

                elif arg_count == 2:
                    input_name = self.args[0].strip()
                    output_name = self.args[1].strip()

                    if input_name.startswith(self.CHANGE_LANGUAGE_CHARACTER):
                        if len(input_name) > 1:
                            self.word_params.change_language(input_name[1])
                            arguments_start = 1
                            method = ExecutionMethod.COMMAND_LINE_INPUT
                    else:
                        try:
                            # Try to open files (The Ada NAME_ERROR kludge)
                            in_file = open(input_name, 'r')
                            out_file = open(output_name, 'w')
                            
                            method = ExecutionMethod.COMMAND_LINE_FILES
                            sys.stdin = in_file
                            sys.stdout = out_file

                            self.suppress_preface = True
                            self.word_params.output_screen_size = sys.maxsize

                            self.processor.process_input(configuration=configuration)

                            # Clean up
                            sys.stdin = sys.__stdin__
                            sys.stdout = sys.__stdout__
                            in_file.close()
                            out_file.close()

                        except FileNotFoundError:
                            method = ExecutionMethod.COMMAND_LINE_FILES
                            # Clean up partial opens if needed
                            if 'in_file' in locals() and not in_file.closed: in_file.close()

                elif arg_count == 3:
                    arg1 = self.args[0].strip()
                    if arg1.startswith(self.CHANGE_LANGUAGE_CHARACTER):
                        if len(arg1) > 1:
                            self.word_params.change_language(arg1[1])
                            arguments_start = 1
                            method = ExecutionMethod.COMMAND_LINE_INPUT
                    else:
                        method = ExecutionMethod.COMMAND_LINE_INPUT
                else:
                    # More than three arguments
                    method = ExecutionMethod.COMMAND_LINE_INPUT

                # Process words in command line if we fell back to this method
                if method == ExecutionMethod.COMMAND_LINE_INPUT:
                    self.suppress_preface = True
                    # Assemble Input words, truncated to 250 chars as per Ada spec
                    assembled_args = " ".join([arg.strip() for arg in self.args[arguments_start:]])
                    input_line = assembled_args[:250]
                    self.processor.process_input(configuration=configuration, command_line=input_line)

        except Exception as e:
            # Ada: exception when others => PUT_LINE("WORDS_MAIN terminated...");
            self.preface.put_line(f"\nWORDS_MAIN terminated on an exception: {e}")
            sys.exit(1)
        
        sys.exit(0)

# --- Public API / Entry Point ---

async def main():
    """Execution entry point for the standalone WORDS application."""
    service = WordsMainService(sys.argv)
    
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
