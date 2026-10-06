# global state singletons.  
import pathlib
from importlib import resources
from .words_engine_word_package import WordPackageService
from ..latin_utils import config
from ..latin_utils.latin_utils_all_config import PACKAGE_DICTIONARY_PATH, USER_DICTIONARY_PATH
# paths to dictionaries.


# Automatically finds the correct path for the current OS

# dictionary files are in the package.

word_package = WordPackageService(PACKAGE_DICTIONARY_PATH,USER_DICTIONARY_PATH)