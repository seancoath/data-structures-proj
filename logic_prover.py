#!/usr/bin/env python3
from stack import Stack

def gather_input() -> list[str]:
    '''
    Prompts user for input and returns premises/conclusion
    as a list of strings, in which the conclusion is always
    the final element of the list
    '''

    # title
    title = 'Logic Prover'
    print('='*50)
    print(f'{title:^50}')
    print('='*50)

    # instructions
    print('Operators:')
    print('\t! : NOT')
    print('\t& : AND')
    print('\t| : OR')
    print('\t-> : IF')
    print('\t<-> : IFF')

    raw_premises = input('Enter Premises (comma-separated, e.g. P->Q, P): ')
    statements = [p.strip() for p in raw_premises.split(',') if p.strip()]

    conclusion = ''
    while not conclusion:
        conclusion = input('Enter Conclusion (e.g. Q): ').strip()
        if not conclusion:
            print('Conclusion cannot be empty. Enter a well-formed logical statement.')

    statements.append(conclusion)  # conclusion will always be the final element of the list

    return statements

def clean_input(statement: str) -> str:
    '''
    Replaces multi-character symbols with unique symbols so they can
    be parsed properly. Checks for improper input
    
    -> : @
    <-> : #
    '''

    binary_operators = {'&', '|', '@', '#'}  # operators that require multiple variables
    operators = {'&', '|', '@', '#', '!'}  # all operators
    parentheses = {'(', ')'}  # allowed parentheses

    # replace multi-character operators with a unique one-character symbol in the backend
    statement = statement.replace('<->', '#')  # replace <-> before because otherwise -> would be replaced, leaving <
    statement = statement.replace('->', '@')
    statement = statement.replace(' ', '')  # get rid of any leftover whitespace
    statement = ''.join(char.upper() if char.isalpha() else char for char in statement)

    if not statement:  # check if empty
        raise ValueError('Statement cannot be empty.')

    if '()' in statement:  # check for empty parentheses
        raise ValueError(f'Empty parentheses "()" in "{statement}".')

    for char in statement:  # check for unsupported operators
        if not (char.isalpha() or char in operators or char in parentheses):
            raise ValueError(f'Unsupported character "{char}" in "{statement}".')

    if statement[0] in binary_operators:  # check for starting with a binary operator
        raise ValueError(f'Statement "{statement}" cannot start with "{statement[0]}".')

    if statement[-1] in operators:  # check for ending with any operator
        raise ValueError(f'Statement "{statement}" cannot end with "{statement[-1]}".')

    for prev, curr in zip(statement, statement[1:]):
        if prev in binary_operators and curr in binary_operators:  # check for consecutive binary operators
            raise ValueError(f'Consecutive binary operators "{prev}{curr}" in "{statement}".')

        if (prev.isalpha() or prev == ')') and (curr.isalpha() or curr == '(' or curr == '!'):  # check for consecutive variables without operator or parentheses
            raise ValueError(f'Missing operator between "{prev}" and "{curr}" in "{statement}".')

    return statement

def infix_to_postfix(infix: str) -> list[str]:
    '''
    Shunting-Yard Algorithm to convert infix logical expression
    to postfix logical expression that can be properly evaluated
    '''

    precedence = {
        # highest precedence
        '!' : 4,
        '&' : 2,
        '|' : 2,
        '@' : 1,  # ->
        '#' : 1,  # <->
        # lowest precedence
    }

    postfix = []
    operator_stack = Stack()
    operators = precedence.keys()

    # modification of Shunting-Yard Algorithm
    for char in infix:
        if char == '(':
            operator_stack.stack_push(char)
        elif char == ')':
            # pop until the matching parenthesis is found
            found_open = False
            while not operator_stack.stack_is_empty():
                top_item = operator_stack.stack_pop()
                if top_item == '(':
                    found_open = True
                    break
                postfix.append(top_item)
            if not found_open:
                raise ValueError(f'Missing "(" in "{infix}".')

        elif char in operators:  # &, |, ->, <->
            while not operator_stack.stack_is_empty():
                top_item = operator_stack.stack_top()
                if top_item == '(':
                    break
                should_pop = (
                    precedence[top_item] > precedence[char]
                    or (
                        precedence[top_item] == precedence[char] and 
                        char != '!'
                    )
                )
                if not should_pop:
                    break
                postfix.append(operator_stack.stack_pop())
            operator_stack.stack_push(char)
        else:  # P, Q, R, etc.
            postfix.append(char)

    # flush out remaining elements
    while not operator_stack.stack_is_empty():
        top_item = operator_stack.stack_pop()
        if top_item == '(':
            raise ValueError(f'Unclosed "(" in "{infix}".')
        postfix.append(top_item)

    return postfix

def get_unique_variables(infix: list[str]) -> list[str]:
    '''
    Takes in all the premises/conclusion and returns a list of
    all the unique variables among them
    '''

    variables = set()

    for arg in infix:
        for char in arg:
            if char.isalpha():
                variables.add(char)

    return list(variables)

def generate_truth_values(variables: list) -> list[dict[str, str]]:
    '''
    Takes in all the unique variables in the argument and generates all
    combinations of T/F based on them
    '''

    output = []
    num_rows = 2**len(variables)

    for row in range(num_rows):

        curr_row = {}

        for var_num, var in enumerate(variables):
            
            pos = len(variables) - 1 - var_num

            if row % 2**(pos+1) < 2**pos: 
                curr_row[var] = 'T'
            else:
                curr_row[var] = 'F'

        output.append(curr_row)

    return output

def evaluate_postfix(items: list[str], truth_val: dict[str, str]) -> str:
    '''
    Uses logic similar to our RPN (stack-based) assignment to evaluate a postfix 
    premise/conclusion for a given combination of T/F variables, returning T/F
    '''

    val_stack = Stack()

    for item in items:
        if item == '!':  # pop one item if ! and push its negation to val_stack
            val = val_stack.stack_pop()
            if val is None:
                raise ValueError('Missing operand for "!"')

            val_stack.stack_push('F' if val == 'T' else 'T')
        elif item in {'&', '|', '@', '#'}:  # pop two items and push the truth of that 
            right = val_stack.stack_pop()
            left = val_stack.stack_pop()
            if left is None or right is None:
                raise ValueError(f'Missing operand for "{item}".')

            if item == '&':  # logic for AND
                val = 'T' if (left == 'T' and right == 'T') else 'F'
            elif item == '|':  # logic for OR
                val = 'T' if (left == 'T' or right == 'T') else 'F'
            elif item == '@':  # logic for ->
                val = 'F' if (left == 'T' and right == 'F') else 'T'
            elif item == '#':  # logic for <->
                val = 'T' if (left == right) else 'F'

            val_stack.stack_push(val)

        else:  # push the variable's T/F value to val_stack
            val_stack.stack_push(truth_val[item])

    return val_stack.stack_pop()

def evaluate_validity(evals) -> bool:
    '''
    Examines the truth value of the entire argument (all premises
    and the conclusion), then returns whether it is valid or not
    '''
    
    # return True (valid) if any premise is false or the conclusion is true
    # return False (invalid) only when all the premises are true and the conclusion is false
    for val in evals[:-1]:  # premises
        if val == 'F':
            return True  
    if evals[-1] == 'T':    # conclusion
        return True  
    return False


def display_tt_header(variables: list, args: list[str]) -> None:
    '''
    Displays truth table header
    '''

    print()
    title = 'Truth Table'
    print('='*50)
    print(f'{title:^50}')
    print('='*50)

    for var in variables:               # print variables column headers
        print(f'{var:^5}|', end='')

    print('|', end='')

    for arg in args[:-1]:               # print premises column headers
        print(f' {arg} |', end='')

    print(' \N{THEREFORE} |', end='')   # print therefore column header

    print(f' {args[-1]} ')              # print conclusion column header

def display_tt_row(truth_value: dict[str, str], variables: list[str], args: list[str], evals: list[str], is_valid_row: bool) -> None:
    '''
    Displays one row of the truth table
    '''

    # print truth value for each variable given the current combo of T/F
    for var in variables:
        print(f'{truth_value[var]:^5}|', end='')

    print('|', end ='')

    # print truth value for each premise
    for premise, val in zip(args[:-1], evals[:-1]):
        premise_width = len(premise) + 2
        print(f'{val:^{premise_width}}|', end='')

    # therefore column: CHECK if this row is valid, X if not
    if is_valid_row:
        print(' \N{HEAVY CHECK MARK} |', end='')
    else:
        print(' \u2718 |', end='')

    # print truth value for conclusion
    conclusion_width = len(args[-1]) + 2
    print(f'{evals[-1]:^{conclusion_width}}', end='')

    # add arrowing labelling this combo as a counterexample if not valid
    if not is_valid_row:
        print('\t<-- COUNTEREXAMPLE')
    else:
        print()

def display_analysis(is_valid: bool) -> None:
    '''
    Explains the validity of the argument in plaintext
    '''

    title = 'Analysis'
    print()
    print('='*50)
    print(f'{title:^50}')
    print('='*50)

    print(f'Validity: {"VALID" if is_valid else "INVALID"}')

    if is_valid:
        print('The argument is valid. Whenever all premises are true, the conclusion '
            'is also true. There is no row where the premises are all T and the '
            'conclusion is F.')
    else:
        print(
            'The argument is invalid. At least one row (marked COUNTEREXAMPLE) '
            'makes all premises T while making the conclusion F, which breaks the argument.'
        )

def main() -> None:

    try:

        argument_is_valid = True

        # gather input
        user_input = gather_input()                                                 
        plaintext_args = user_input

        # clean input
        cleaned_infix = [clean_input(arg) for arg in user_input]                              

        # find all unique variables within the input
        variables = get_unique_variables(cleaned_infix)                         
        variables.sort()

        # generate all T/F given those variables
        truth_values = generate_truth_values(variables)                         

        # convert infix logic to postfix logic
        postfix = [infix_to_postfix(arg) for arg in cleaned_infix]                  

        # display truth table header
        display_tt_header(variables, plaintext_args)                        

        for truth_value in truth_values:

            # determine truth value of all premises and conclusion
            evals = [evaluate_postfix(arg, truth_value) for arg in postfix]         

            # determine validity of this row based on truth values of premises and conclusion
            validity = evaluate_validity(evals)                                     
            if not validity: argument_is_valid = False

            # display this row in the truth table
            display_tt_row(truth_value, variables, plaintext_args, evals, validity)

        # display overall validity and explanation
        display_analysis(argument_is_valid)

    except ValueError as err:
        print(f'\nInput Error: {err}')

if __name__ == '__main__':
    main()
