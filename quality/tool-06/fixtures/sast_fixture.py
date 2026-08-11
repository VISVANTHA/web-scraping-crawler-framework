import hashlib, subprocess

def h(p):
    return hashlib.md5(p.encode()).hexdigest()

def run(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True)

def q(u):
    return "SELECT * FROM t WHERE u='" + u + "'"
