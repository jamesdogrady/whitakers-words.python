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
        self.word_params.set_args(args);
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
            # 1. Initialization Phase
            # Ada: INITIALIZE_WORD_PARAMETERS(METHOD, COMMAND_LINE);
            print("HEre in initilaize")
            InitializationService.initialize_engine();
            #self.word_params.initialize()
            
            # Ada: INITIALIZE_DEVELOPER_PARAMETERS;
            #self.dev_params.initialize_developer_parameters()

            # 2. Input Processing Phase
            # Ada: PROCESS_INPUT(CONFIGURATION, COMMAND_LINE);
            self.processor.process_input(
                configuration=configuration,
                command_line=self.word_params.command_line_string
            )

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

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        # Graceful exit for interactive users
        sys.exit(0)
