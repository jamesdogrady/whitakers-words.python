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

import logging
import os

# Define the custom level
PARSE_LEVEL_NUM = 15
DEBUG2_LEVEL_NUM = 9
DEBUG3_LEVEL_NUM = 8
DEBUG4_LEVEL_NUM = 7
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
# PARSE:  selections made during parsing
# DEBUG:  all choices considered during PARSING
# DEBUG2  function entries and returns (not everything)

# Optional: Add a helper to quickly configure basic settings
def initialize_logging():
    debug_env = os.getenv("WORDS_DEBUG","");
    print("ENV is",debug_env)
    level=logging.WARNING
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
