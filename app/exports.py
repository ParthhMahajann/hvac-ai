"""CSV values remain inert when opened in spreadsheet software."""
def safe_cell(value):
    if isinstance(value,str) and value.lstrip().startswith(('=','+','-','@','\t','\r','\n')):
        return "'"+value
    return value

def safe_row(row):
    return {key:safe_cell(value) for key,value in row.items()}
