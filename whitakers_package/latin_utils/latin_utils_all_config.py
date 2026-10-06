from importlib import resources
from .support_utils_developer_parameters import DeveloperParametersService
from .support_utils_word_parameters import WordParametersService
from .latin_utils_config import ConfigRecord

config = ConfigRecord()
# Accessing the base dictionary file within the package
dict_path = str(resources.files("whitakers_package").joinpath("data"))
# Accessing the base dictionary file within the package
PACKAGE_DICTIONARY_PATH = dict_path
USER_DICTIONARY_PATH = dict_path
dev_params = DeveloperParametersService();
word_params = WordParametersService();