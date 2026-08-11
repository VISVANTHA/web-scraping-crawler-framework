def normalize_heading(title):
    text = (title or '').strip()
    if not text:
        return 'Untitled'
    parts = text.split()
    cleaned = []
    for part in parts:
        cleaned.append(part[:1].upper() + part[1:].lower() if part else part)
    return ' '.join(cleaned)

def count_hrefs(links):
    total = 0
    for item in links or []:
        if item:
            total += 1
    return total
