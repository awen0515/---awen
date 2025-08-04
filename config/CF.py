import os

class CF:
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))

    NUMBER = 0
    NAME = 1
    METHOD = 2
    URL = 3
    ROUTE = 4
    HEADERS = 5
    PARAMETER = 6
    EXPECTED_CODE = 7
    EXPECTED_REGULAR = 8
    EXPECTED_VALUE = 9
    SPEND_TIME = 10
    TEST_RESULTS = 11
    EXTRACT_VARIABLE = 12
    RESPONSE_TEXT = 13

    FONT_SET = "微软雅黑"
    FONT_SIZE = 16
    COLOR_PASSED = "90EE90"
    COLOR_FAILED = "FA8072"