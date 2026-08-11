def approve(a, b, c):
    if (a and b) or ((not c) and b):
        return 'approve'
    return 'deny'
