# audioop.py - Compatibility file
def rms(*args): return 0
def add(*args): return 0  
def mul(*args): return 0
def reverse(*args): return 0
def lin2lin(*args): return 0
def __getattr__(name): return lambda *args: 0