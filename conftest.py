import os
import shlex
import sys
import sysconfig
import pytest
import logging

from pathlib import Path

def pytest_addoption(parser):
    parser.addoption( "--runslow", action="store_true", default=False, help="run slow tests")
    parser.addoption("--run-optional", action="store_true", default=False, help="Run optional tests")
    parser.addoption("--run-failed", action="store_true", default=False, help="Run failed tests")
    parser.addoption(
        "--words-cmd",
        action="store",
        default=None,
        help="Command/executable to run for words CLI tests (or set WORDS_EXECUTABLE)",
    )


def pytest_collection_modifyitems(config, items):
    # run_optional will run both optional and failed.
    # run_failed with only run failed.
    opt_option = config.getoption("--run-optional")
    fail_option = config.getoption("--run-failed")
        
    skip_optional = pytest.mark.skip(reason="need --run-optional option to run")
    for item in items:
        # Checks if 'optional' is a marker on the test OR on the specific parameter item
        if any(marker.name == "optional" for marker in item.iter_markers()):
            if not opt_option  :
                item.add_marker(skip_optional)
        if any(marker.name == "failed" for marker in item.iter_markers()):
            if not fail_option  and not opt_option :
                item.add_marker(skip_optional)


from whitakers_package.dictionary_package import PronounEntry
from whitakers_package.inflections_package import (
    AgeType,
	DecnRecord,
	CaseType,
    FrequencyType,
	GenderType,
	NumberType,
    EndingRecord,
    InflectionRecord,
    StemType,
    StemTypeIOService,
	QualityRecord,
	PartOfSpeechType,
    TenseType,
    MoodType,
    VoiceType,
    VerbKindType,
    VerbRecord,
    NounKindType,
    PronounKindType,
)
from whitakers_package.dictionary_package import (
        VerbEntry
)
from whitakers_package.dictionary_package.latin_utils_dictionary_package_translation_record_io import TranslationRecord
from whitakers_package.dictionary_package.latin_utils_dictionary_package_noun_entry_io import NounEntry

from whitakers_package.inflections_package.latin_utils_inflections_package_noun_record_io import NounRecord
from whitakers_package.inflections_package.latin_utils_inflections_package_pronoun_record_io import PronounRecord
from whitakers_package.inflections_package.latin_utils_inflections_package_tense_voice_mood_record_io import TenseVoiceMoodRecord
from whitakers_package.dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import DictionaryEntry,DictionaryEntryIOService
from whitakers_package.dictionary_package.latin_utils_dictionary_package_part_entry_io import PartEntry
from whitakers_package.support_utils.support_utils_word_support_package import DictionaryStem

from whitakers_package.support_utils.initialize_logging import initialize_logging


def pytest_configure(config):
    # Get the root logger or a specific app logger
    initialize_logging()
    root_logger = logging.getLogger()
    #root_logger.setLevel(logging.DEBUG3)
    
    # Prevent adding duplicate handlers if re-run
    if not root_logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s [%(levelname)s] %(name)s: %(message)s')
        handler.setFormatter(formatter)
        root_logger.addHandler(handler)

# N     1 6 LOC S C  2 2 es        X D  --  By rule  G&L 29 R 2, unlikely WAW
# quality Record
# Noun Recod 1,6 decl  Case Loc Number : S. Gender ?C?
# key segment 2
# Ending 2 es 
# X frequency
# D age


# --- FIXTURES ---
@pytest.fixture
def sample_noun():
    """
    This fixture creates the test object. Pytest will automatically 
    inject this object into any test function that requests it by name.
    """
    decn = DecnRecord(which=1,var=6)
    noun_entry = NounRecord(decl=decn,of_case=CaseType.Loc,number=NumberType.S,gender=GenderType.C)
    return (noun_entry)

# --- FIXTURES ---
@pytest.fixture
def sample_stem():
    """
    This fixture creates the test object. Pytest will automatically
    inject this object into any test function that requests it by name.
    """
    ret,c =  StemTypeIOService.get_from_string("012345678901234567");
    return (ret)


@pytest.fixture
def sample_ending():
    """
    This fixture creates the test object. Pytest will automatically
    inject this object into any test function that requests it by name.
    """
    ending_type = EndingRecord(size=2,suf="es");
    return (ending_type)

@pytest.fixture
def sample_quality_record(sample_noun) :
   pofs = PartOfSpeechType.N
   quality_record = QualityRecord(Pofs=pofs,noun=sample_noun)
   return quality_record

@pytest.fixture
def sample_inflection_record(sample_quality_record,sample_ending) :
    inflection_record = InflectionRecord(qual=sample_quality_record,key=1,ending=sample_ending,age=AgeType.B,freq=FrequencyType.C);
    return inflection_record

#    V     5 0 IMPF  ACTIVE  IND  3 S   
@pytest.fixture
def sample_verb_record() :
    decn = DecnRecord(which=5,var=0)
    tense_voice_mood = TenseVoiceMoodRecord(tense=TenseType.Impf,voice=VoiceType.Active,mood=MoodType.Ind);
    verb_record = VerbRecord(con=decn,
                             tense_voice_mood = tense_voice_mood,
                             person=3,
                             number = NumberType.S
    )
    return verb_record

@pytest.fixture
def sample_verb_entry() :
    decn = DecnRecord(which=5,var=0)
    verb_entry = VerbEntry(con=decn,kind=VerbKindType.Gen)
    return verb_entry

@pytest.fixture
def sample_pronoun_entry():
    decn = DecnRecord(which=1,var=6)
    pronoun_entry = PronounEntry(declension=decn, kind=PronounKindType.Pers)
    return pronoun_entry

@pytest.fixture
def sample_noun_entry():
    decn = DecnRecord(which=1,var=6)
    noun_entry = NounEntry(declension=decn, gender=GenderType.C, kind=NounKindType.M)
    return noun_entry

@pytest.fixture
def sample_pronoun_record():
    """
    This fixture creates the test object. Pytest will automatically 
    inject this object into any test function that requests it by name.
    """
    decn = DecnRecord(which=1,var=6)
    pronoun_entry = PronounRecord(decl=decn,of_case=CaseType.Loc,number=NumberType.S,gender=GenderType.C)
    return (pronoun_entry)

@pytest.fixture
def sample_translation_record():
    return TranslationRecord(freq=FrequencyType.A);

@pytest.fixture
def sample_part_entry(sample_verb_entry):
    return PartEntry(Pofs=PartOfSpeechType.V,v=sample_verb_entry);

@pytest.fixture
def sample_dictionary_entry(sample_translation_record,sample_part_entry,sample_stem) :
    stems = [ sample_stem,sample_stem,sample_stem,sample_stem]
    return DictionaryEntry(stems=stems,part=sample_part_entry,tran=sample_translation_record,mean="Test Entry")

@pytest.fixture
def sample_dict_stem(sample_stem,sample_part_entry) :
    return DictionaryStem(stem=sample_stem,part=sample_part_entry,key=0,mnpc=0);

@pytest.fixture(scope="session")
def words_cmd(request):
    """
    Returns the base command list for invoking the 'words' CLI.
    Resolution order:
      1. --words-cmd pytest CLI option
      2. WORDS_EXECUTABLE environment variable
      3. Installed 'words' console script in the active Python environment
      4. Fallback: [sys.executable, "-m", "whitakers_package.commands.words_main"]
    """
    override = request.config.getoption("--words-cmd") or os.environ.get("WORDS_EXECUTABLE")
    if override:
        return shlex.split(override)

    script_name = "words.exe" if os.name == "nt" else "words"
    scripts_dir = sysconfig.get_path("scripts")
    if scripts_dir:
        candidate = Path(scripts_dir) / script_name
        if candidate.is_file():
            return [str(candidate)]

    return [sys.executable, "-m", "whitakers_package.commands.words_main"]


@pytest.fixture
def data_dir(request):
    """
    Returns the path to a 'data' directory located in the same 
    folder as the test file that requested this fixture.
    """
    # request.path gets the pathlib.Path of the executing test file
    test_dir = request.path.parent
    return test_dir / "data"
