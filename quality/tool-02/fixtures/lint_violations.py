import os, sys

UNUSED = 1

def bad():
    try:
        x = 1/0
    except:
        pass
    return None
