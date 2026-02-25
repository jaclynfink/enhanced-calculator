import os
import pytest

@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    for k in ["CALC_HISTORY_FILE","CALC_AUTOSAVE","CALC_STRATEGY"]:
        monkeypatch.delenv(k, raising=False)
