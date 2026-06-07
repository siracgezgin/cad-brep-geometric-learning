"""
Smart Python indentation reconstructor.

All indented lines have been collapsed to exactly 1 space.
We need to reconstruct proper 4-space indentation by tracking
Python's block structure (def, class, if, for, while, with, try, etc.)
"""

import re
import ast
import sys

# Keywords that open a new block (next line should be indented deeper)
BLOCK_OPENERS = {
    'def ', 'async def ', 'class ',
    'if ', 'elif ', 'else:', 'else: ',
    'for ', 'async for ',
    'while ',
    'with ', 'async with ',
    'try:', 'try: ',
    'except:', 'except ', 'except:',
    'finally:', 'finally: ',
    'match ', 'case ',
}

# Keywords that are at the same level as the block they close/reopen
DEDENT_SAME_LEVEL = {'elif ', 'else:', 'else: ', 'except:', 'except ', 'finally:', 'finally: '}


def is_block_opener(stripped_line):
    """Check if a line opens a new block."""
    # Decorators don't open blocks themselves
    if stripped_line.startswith('@'):
        return False
    # Check for block-opening keywords
    for kw in BLOCK_OPENERS:
        if stripped_line.startswith(kw) or stripped_line == kw.rstrip():
            if stripped_line.rstrip().endswith(':'):
                return True
    # Lambda, comprehensions etc. don't count
    return False


def is_dedent_same(stripped_line):
    """Check if line should be at same level as the previous block opener (elif/else/except/finally)."""
    for kw in DEDENT_SAME_LEVEL:
        if stripped_line.startswith(kw) or stripped_line == kw.rstrip():
            return True
    return False


def is_decorator(stripped_line):
    """Check if line is a decorator."""
    return stripped_line.startswith('@')


def is_top_level_construct(stripped_line):
    """Check if the line looks like a top-level construct in the original code."""
    # Lines starting with these are typically at module level when they appear with 0 indent
    top_patterns = [
        'import ', 'from ', 'class ', 'def ', 'async def ',
        '#', '"""', "'''", 'if __name__',
    ]
    for p in top_patterns:
        if stripped_line.startswith(p):
            return True
    # Variable assignments at top level (UPPER_CASE = ...)
    if re.match(r'^[A-Z_][A-Z_0-9]*\s*=', stripped_line):
        return True
    # app = ..., model = ..., etc at top level
    if re.match(r'^[a-z_][a-z_0-9]*\s*=', stripped_line):
        return True
    return False


def reconstruct_indentation(lines):
    """
    Reconstruct proper 4-space indentation from collapsed 1-space code.
    
    Strategy:
    - Lines with 0 leading spaces are top-level (module-level)
    - Lines with 1 leading space are "indented" (but we don't know how deep)
    - We track a stack of indent levels and use Python syntax rules
    """
    result = []
    indent_level = 0  # Current indent level (in units, multiply by 4 for spaces)
    indent_stack = []  # Stack of (indent_level, block_type) 
    prev_was_block_opener = False
    prev_was_decorator = False
    in_multiline_string = False
    multiline_quote = None
    paren_depth = 0
    bracket_depth = 0
    brace_depth = 0
    continuation_indent = None
    
    i = 0
    while i < len(lines):
        raw_line = lines[i]
        stripped = raw_line.strip()
        
        # Handle completely empty lines
        if not stripped:
            result.append('')
            prev_was_block_opener = False
            i += 1
            continue
        
        # Determine if this line was originally indented (has leading space)
        orig_indent = len(raw_line) - len(raw_line.lstrip())
        is_indented = (orig_indent >= 1) and stripped != ''
        
        # Check for multiline strings
        triple_double = stripped.count('"""')
        triple_single = stripped.count("'''")
        
        if in_multiline_string:
            # We're inside a multiline string - keep at current indent + 0
            result.append('    ' * indent_level + stripped)
            # Check if this line closes the multiline string
            if multiline_quote == '"""' and triple_double % 2 == 1:
                in_multiline_string = False
                multiline_quote = None
            elif multiline_quote == "'''" and triple_single % 2 == 1:
                in_multiline_string = False
                multiline_quote = None
            i += 1
            continue
        
        # Track parentheses/brackets for continuation lines
        for ch in stripped:
            if ch == '(' and not in_multiline_string:
                paren_depth += 1
            elif ch == ')' and not in_multiline_string:
                paren_depth -= 1
            elif ch == '[' and not in_multiline_string:
                bracket_depth += 1
            elif ch == ']' and not in_multiline_string:
                bracket_depth -= 1
            elif ch == '{' and not in_multiline_string:
                brace_depth += 1
            elif ch == '}' and not in_multiline_string:
                brace_depth -= 1
        
        # Determine if we're in a continuation (inside parens/brackets/braces)
        in_continuation = paren_depth > 0 or bracket_depth > 0 or brace_depth > 0
        
        # TOP-LEVEL LINE (0 indent in original)
        if not is_indented:
            indent_level = 0
            indent_stack = []
            prev_was_block_opener = is_block_opener(stripped)
            prev_was_decorator = is_decorator(stripped)
            
            if prev_was_block_opener or prev_was_decorator:
                indent_stack.append(0)
            
            result.append(stripped)
            
            # Check for multiline string opening
            if (triple_double % 2 == 1 and not stripped.endswith('"""')) or \
               (stripped.count('"""') == 1 and '"""' in stripped):
                # Only if it doesn't close on same line
                after_first = stripped.split('"""', 1)[1] if '"""' in stripped else ''
                if '"""' not in after_first:
                    in_multiline_string = True
                    multiline_quote = '"""'
            if (triple_single % 2 == 1 and not stripped.endswith("'''")):
                after_first = stripped.split("'''", 1)[1] if "'''" in stripped else ''
                if "'''" not in after_first:
                    in_multiline_string = True
                    multiline_quote = "'''"
            
            if in_continuation:
                continuation_indent = 1  # Will be at level 1 for top-level continuations
            else:
                continuation_indent = None
            
            i += 1
            continue
        
        # INDENTED LINE (1+ space in original = was indented at some level)
        
        # Handle continuation lines inside parentheses
        if continuation_indent is not None and in_continuation:
            result.append('    ' * continuation_indent + stripped)
            i += 1
            continue
        elif continuation_indent is not None and not in_continuation:
            # Continuation just ended
            continuation_indent = None
        
        # This line was indented. Decide what level it should be at.
        
        if prev_was_block_opener:
            # Previous line opened a block - increase indent
            indent_level += 1
            prev_was_block_opener = False
        
        # Check if this is a dedent-same keyword (elif, else, except, finally)
        if is_dedent_same(stripped):
            # Go back to the level of the matching if/try/for/while
            if indent_level > 1:
                indent_level -= 1
            elif indent_level == 1:
                # Stay at 1 for top-level if/else patterns
                pass
        
        # Check if this is a return/break/continue/pass/raise after which indent might decrease
        # (but the decrease happens on the NEXT line, not this one)
        
        # Handle 'return' at end of function that should dedent
        
        result.append('    ' * indent_level + stripped)
        
        # Update state for next line
        prev_was_block_opener = is_block_opener(stripped)
        prev_was_decorator = is_decorator(stripped)
        
        if in_continuation:
            continuation_indent = indent_level + 1
        
        # Check for multiline string opening
        if (triple_double % 2 == 1):
            after_first = stripped.split('"""', 1)[1] if '"""' in stripped else ''
            if '"""' not in after_first:
                in_multiline_string = True
                multiline_quote = '"""'
        if (triple_single % 2 == 1):
            after_first = stripped.split("'''", 1)[1] if "'''" in stripped else ''
            if "'''" not in after_first:
                in_multiline_string = True
                multiline_quote = "'''"
        
        i += 1
    
    return result


def fix_file_iterative(filepath):
    """
    Fix indentation using iterative refinement.
    
    Strategy: Start with the basic reconstruction, then iteratively
    try to fix remaining issues by adjusting indent levels.
    """
    with open(filepath, 'r') as f:
        original_lines = f.readlines()
    
    lines = [l.rstrip('\n') for l in original_lines]
    
    # First pass: basic reconstruction
    fixed = reconstruct_indentation(lines)
    
    # Validate
    code = '\n'.join(fixed)
    try:
        ast.parse(code)
        return fixed, True
    except SyntaxError:
        pass
    
    # If basic reconstruction failed, use a more sophisticated approach
    fixed = smart_reconstruct(lines)
    code = '\n'.join(fixed)
    try:
        ast.parse(code)
        return fixed, True
    except SyntaxError as e:
        return fixed, False


def smart_reconstruct(lines):
    """
    More sophisticated reconstruction that handles nested blocks properly.
    
    Uses a state machine tracking the block depth based on Python keywords.
    """
    result = []
    depth = 0
    depth_stack = []  # Stack to track block depths
    prev_opened_block = False
    in_paren = 0  # Parenthesis nesting depth
    in_bracket = 0
    in_brace = 0
    in_multiline = False
    ml_char = None
    
    for i, raw_line in enumerate(lines):
        stripped = raw_line.strip()
        orig_spaces = len(raw_line) - len(raw_line.lstrip())
        
        # Empty line
        if not stripped:
            result.append('')
            continue
        
        # Handle multiline strings
        if in_multiline:
            result.append('    ' * depth + stripped)
            count = stripped.count(ml_char)
            if count % 2 == 1:
                in_multiline = False
                ml_char = None
            continue
        
        # Top-level line (0 spaces in original)
        if orig_spaces == 0:
            depth = 0
            depth_stack = []
            prev_opened_block = is_block_opener(stripped)
            if prev_opened_block:
                depth_stack.append(('block', 0))
            result.append(stripped)
        else:
            # Indented line
            if prev_opened_block:
                depth += 1
                prev_opened_block = False
            
            # Handle elif/else/except/finally - they dedent one level
            if is_dedent_same(stripped):
                if depth > 1:
                    depth -= 1
            
            result.append('    ' * depth + stripped)
            prev_opened_block = is_block_opener(stripped)
        
        # Track parens (simplified - ignore strings)
        for ch in stripped:
            if ch == '(':
                in_paren += 1
            elif ch == ')':
                in_paren = max(0, in_paren - 1)
            elif ch == '[':
                in_bracket += 1
            elif ch == ']':
                in_bracket = max(0, in_bracket - 1)
            elif ch == '{':
                in_brace += 1
            elif ch == '}':
                in_brace = max(0, in_brace - 1)
        
        # Track multiline strings
        for ml in ['"""', "'''"]:
            count = stripped.count(ml)
            if count % 2 == 1:
                in_multiline = True
                ml_char = ml
                break
    
    return result


def advanced_fix(filepath):
    """
    The most robust approach: try multiple reconstruction strategies
    and pick the first one that parses.
    """
    with open(filepath, 'r') as f:
        lines = [l.rstrip('\n') for l in f.readlines()]
    
    # Strategy 1: Smart reconstruct
    fixed = smart_reconstruct(lines)
    code = '\n'.join(fixed)
    try:
        ast.parse(code)
        return fixed
    except SyntaxError:
        pass
    
    # Strategy 2: More careful block tracking
    fixed = careful_reconstruct(lines)
    code = '\n'.join(fixed)
    try:
        ast.parse(code)
        return fixed
    except SyntaxError:
        pass
    
    return None


def careful_reconstruct(lines):
    """
    Most careful reconstruction - tracks indentation changes line by line.
    
    Key insight: When we see a 0-indent line, we're at module level.
    When we see a 1-indent line after a block opener, we go one level deeper.
    When we see a 1-indent line that is a dedenter (else/elif/except/finally),
    we go back to the previous block level.
    
    The tricky part: distinguishing between different depths that all show as 1 space.
    We handle this by tracking the block nesting structure.
    """
    result = []
    depth = 0
    block_stack = []  # Stack of depths when blocks were opened
    prev_opened_block = False
    in_paren = 0
    in_bracket = 0
    in_brace = 0
    in_triple = False
    triple_char = None
    
    for idx, raw_line in enumerate(lines):
        stripped = raw_line.strip()
        orig_spaces = len(raw_line) - len(raw_line.lstrip())
        
        if not stripped:
            result.append('')
            continue
        
        # Handle multiline strings
        if in_triple:
            result.append('    ' * depth + stripped)
            cnt = stripped.count(triple_char)
            if cnt % 2 == 1:
                in_triple = False
            continue
        
        # Inside parens/brackets/braces - continuation line
        if in_paren > 0 or in_bracket > 0 or in_brace > 0:
            if orig_spaces > 0:
                result.append('    ' * (depth + 1) + stripped)
            else:
                result.append('    ' * depth + stripped)
            # Update paren tracking
            _update_parens(stripped)
            in_paren += stripped.count('(') - stripped.count(')')
            in_bracket += stripped.count('[') - stripped.count(']')
            in_brace += stripped.count('{') - stripped.count('}')
            in_paren = max(0, in_paren)
            in_bracket = max(0, in_bracket)
            in_brace = max(0, in_brace)
            continue
        
        if orig_spaces == 0:
            # Top-level line
            depth = 0
            block_stack = []
            result.append(stripped)
            prev_opened_block = is_block_opener(stripped)
            if prev_opened_block:
                block_stack.append(0)
        else:
            # Indented line
            if prev_opened_block:
                depth += 1
                prev_opened_block = False
            
            # Check for same-level keywords
            if is_dedent_same(stripped):
                # Go back one level, then the block will re-indent
                if depth > 1:
                    depth -= 1
                # If depth is 1, we might need to stay for top-level if/else
            
            result.append('    ' * depth + stripped)
            
            prev_opened_block = is_block_opener(stripped)
            if prev_opened_block:
                block_stack.append(depth)
        
        # Track parens
        in_paren += stripped.count('(') - stripped.count(')')
        in_bracket += stripped.count('[') - stripped.count(']')
        in_brace += stripped.count('{') - stripped.count('}')
        in_paren = max(0, in_paren)
        in_bracket = max(0, in_bracket)
        in_brace = max(0, in_brace)
        
        # Track multiline strings (simplified)
        for tc in ['"""', "'''"]:
            cnt = stripped.count(tc)
            if cnt % 2 == 1:
                in_triple = True
                triple_char = tc
                break
    
    return result


def _update_parens(s):
    pass  # placeholder


def fix_all_broken():
    """Fix all broken files and report results."""
    broken_files = [
        'api.py',
        'examples/basic_usage.py',
        'pages/10_Maliyet_Merkezi.py',
        'pages/1_Veritabani.py',
        'pages/2_Toplu_Analiz.py',
        'pages/4_3D_Goruntule.py',
        'pages/5_Karsilastirma.py',
        'pages/7_Rapor.py',
        'pages/8_Endustriyel_Analiz.py',
        'pages/9_Unsur_Gorsellestirme.py',
        'scripts/build_faiss_index.py',
        'scripts/categorize_fgen2.py',
        'scripts/check_quality.py',
        'scripts/train.py',
        'scripts/train_fgen2.py',
        'scripts/train_fgen2_v2.py',
        'scripts/train_uvnet.py',
    ]
    
    results = {'ok': [], 'fail': []}
    
    for fpath in broken_files:
        fixed = advanced_fix(fpath)
        if fixed is not None:
            with open(fpath, 'w') as f:
                f.write('\n'.join(fixed) + '\n')
            results['ok'].append(fpath)
            print(f'  OK: {fpath}')
        else:
            results['fail'].append(fpath)
            print(f'  FAIL: {fpath}')
    
    print(f"\nFixed: {len(results['ok'])}, Failed: {len(results['fail'])}")
    if results['fail']:
        print("Failed files:", results['fail'])
    return results


if __name__ == '__main__':
    fix_all_broken()
