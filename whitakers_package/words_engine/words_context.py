# global state singletons.  
from platformdirs import user_data_dir
import pathlib
from importlib import resources
from ..support_utils import DeveloperParametersService
from ..support_utils import WordParametersService
from .words_engine_word_package import WordPackageService

# paths to dictionaries.


# Automatically finds the correct path for the current OS
data_dir = pathlib.Path(user_data_dir("WhitakersWords", "Whitaker"))
data_dir.mkdir(parents=True, exist_ok=True)
USER_DICTIONARY_PATH=data_dir

# dictionary files are in the package.

# Accessing the base dictionary file within the package
dict_path = str(resources.files("whitakers_package").joinpath("data"))
PACKAGE_DICTIONARY_PATH = dict_path
dev_params = DeveloperParametersService();
word_params = WordParametersService();
word_package = WordPackageService(PACKAGE_DICTIONARY_PATH,USER_DICTIONARY_PATH)
