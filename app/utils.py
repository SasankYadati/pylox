def min_decimal(num: float):
    s = f"{num:.15g}"
    if '.' in s:
        # Strip trailing zeros and dot if needed
        s = s.rstrip('0').rstrip('.')
    return s

def get_str_for_lox_value(value):
    if isinstance(value, bool):
        return 'true' if value else 'false'
    elif isinstance(value, float):
        return min_decimal(value)
    elif value == None:
        return 'nil'
    elif isinstance(value, str):
        return value
    return f"{value}"