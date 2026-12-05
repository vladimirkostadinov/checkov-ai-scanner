import os
import pickle


def run(cmd):
    os.system(cmd)


def load(data):
    return pickle.loads(data)
