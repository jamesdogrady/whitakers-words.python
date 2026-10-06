import logging
import os

# Define the custom level
PARSE_LEVEL_NUM = 15
DEBUG2_LEVEL_NUM = 9
DEBUG3_LEVEL_NUM = 9
DEBUG4_LEVEL_NUM = 8
logging.PARSE = PARSE_LEVEL_NUM
logging.DEBUG2=DEBUG2_LEVEL_NUM
logging.DEBUG3=DEBUG3_LEVEL_NUM
logging.DEBUG4=DEBUG4_LEVEL_NUM
logging.addLevelName(PARSE_LEVEL_NUM, "PARSE")
logging.addLevelName(DEBUG2_LEVEL_NUM, "DEBUG2")
logging.addLevelName(DEBUG3_LEVEL_NUM, "DEBUG3")
logging.addLevelName(DEBUG4_LEVEL_NUM, "DEBUG4")

# Attach the convenience method to the base Logger class
def parse(self, message, *args, **kws):
    if self.isEnabledFor(PARSE_LEVEL_NUM):
        self._log(PARSE_LEVEL_NUM, message, args, **kws)

def debug2(self, message, *args, **kws):
    if self.isEnabledFor(DEBUG2_LEVEL_NUM):
        self._log(DEBUG2_LEVEL_NUM, message, args, **kws)

def debug3(self, message, *args, **kws):
    if self.isEnabledFor(DEBUG3_LEVEL_NUM):
        self._log(DEBUG3_LEVEL_NUM, message, args, **kws)

# debugging prints become debug4
def debug4(self, message, *args, **kws):
    log_args = list(args)
    log_args.insert(0,message)
    
    if self.isEnabledFor(DEBUG4_LEVEL_NUM):
        self._log(DEBUG4_LEVEL_NUM, " ".join(map(str, log_args)), None)

logging.Logger.parse= parse
logging.Logger.debug2 = debug2
logging.Logger.debug3 = debug3
logging.Logger.debug4 = debug4

# Optional: Add a helper to quickly configure basic settings
def initialize_logging():
    debug_env = os.getenv("WORDS_DEBUG","");
    print("ENV is",debug_env)
    level=logging.INFO
    if debug_env != "" :
        if debug_env == "PARSE" :
            level = logging.PARSE
        if debug_env == "DEBUG" :
            level = logging.DEBUG
        if debug_env == "DEBUG2" :
            level = logging.DEBUG2
        if debug_env == "DEBUG3" :
            level = logging.DEBUG3
        if debug_env == "DEBUG4" :
            level = logging.DEBUG4

    logging.basicConfig(level=level,format="%(levelname)s: %(message)s")
