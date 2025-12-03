import re

def parse_selection(selection_str, max_val):
    """
    Parses a complex selection string (e.g., '1,3,5-7,all') into a sorted list of unique integers.

    Args:
        selection_str (str): The user's input string.
        max_val (int): The maximum valid number in the selection (inclusive).

    Returns:
        list: A sorted list of unique integer selections.
    """
    if not selection_str:
        return []

    if 'all' in selection_str:
        return list(range(1, max_val + 1))

    selected_nums = set()
    parts = re.split(r'[\s,]+', selection_str)

    for part in parts:
        if not part:
            continue
        
        if '-' in part:
            try:
                start, end = map(int, part.split('-'))
                if start > end:
                    start, end = end, start
                for num in range(start, end + 1):
                    if 1 <= num <= max_val:
                        selected_nums.add(num)
            except ValueError:
                continue  # Ignore malformed ranges
        else:
            try:
                num = int(part)
                if 1 <= num <= max_val:
                    selected_nums.add(num)
            except ValueError:
                continue # Ignore non-numeric parts

    return sorted(list(selected_nums))
