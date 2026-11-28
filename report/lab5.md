# Lab 5: Variables
Name: Korey
Language: Olympus

## What the program does

This lab adds variables and blocks to Olympus.

In Olympus you make a variable with the keyword forge, like
forge power = 100; and you change it with =, like power = 50;
You can use the variable's name anywhere an expression goes.

A block is a group of statements inside { and }. Variables made
inside a block only exist inside that block.

## Grammar

I added these rules to the Lab 4 grammar:

```
program     → declaration* EOF ;
declaration → varDecl | statement ;
varDecl     → "forge" IDENTIFIER ( "=" expression )? ";" ;
statement   → printStmt | exprStmt | block ;
block       → "{" declaration* "}" ;

expression  → assignment ;
assignment  → IDENTIFIER "=" assignment | equality ;
```

I also added IDENTIFIER to primary so a variable name can be used
as a value.

## What I changed

I added Variable and Assign to src/expr.py, and Var and Block to
src/stmt.py. I made a new file, src/environment.py, that stores the
variables. Each environment has a dictionary of names and values,
and a link to the environment around it. The parser now handles
forge, assignment, and blocks, and the interpreter runs them.

I moved OlympusRuntimeError to its own file, src/olympus_error.py,
because the interpreter and the environment both need it.

I also fixed main.py so the prompt keeps the same interpreter the
whole time. Before, a variable made on one line would be gone on
the next line.

## Design choices

Using a variable before it is declared: this is a runtime error.
The program prints Undefined variable with the name and line, and
stops. Assigning to a variable that was never declared is the same
error.

Missing initializer: forge x; is allowed. The variable starts as
void, which means it has no value yet. You can give it a value
later with x = 5;

Redeclaration: making the same variable twice in the same scope is
an error. The program says "Sorry, that variable already exists."
I picked this because making a variable twice is probably a
mistake. Making a variable with the same name inside a block is
still allowed. It just hides the outer one until the block ends.

## How to run

Run these from the main Olympus folder.

To run a file: python3 src/main.py test/lab5/variables.olympus

To run every Lab 5 test: python3 test/lab5/test_variables.py

## Variables demo

File: test/lab5/variables.olympus

```
// Declaration and access
forge power = 100;
proclaim power;

// Assignment
power = power + 50;
proclaim power;

// Missing initializer
forge empty;
proclaim empty;
empty = "now set";
proclaim empty;

// Assignment is an expression
forge x;
forge y;
x = y = 7;
proclaim x;
proclaim y;
proclaim x = 3;

// Assigning to an outer variable from inside a block
forge count = 1;
{
  count = count + 1;
}
proclaim count;
```

Output:

```
100
150
void
now set
7
7
3
2
```

empty prints void because it had no starting value. x = y = 7 sets
y to 7 first and then x. proclaim x = 3 prints 3 because an
assignment gives back the value it stored. The block changes count
because count was made outside the block, so it changes the outer
variable instead of making a new one.

## Textbook scope test

File: test/lab5/scope.olympus (the textbook code, with forge for var
and proclaim for print)

Output:

```
inner a
outer b
global c
outer a
outer b
global c
global a
global b
global c
```

In the inner block, a is the inner a because that block made its own
a. b is not in the inner block, so it looks one level out and finds
outer b. c is only in the global scope, so it finds global c.

When the inner block ends, its a goes away, so the outer block
prints outer a, outer b, global c.

When the outer block ends, its a and b go away too, so the last
three lines print all the global values.

This shows the program looks for a name in the closest block first
and then moves outward.

## Shadowing demo

File: test/lab5/shadowing.olympus

```
forge a = "outside";
{
  forge a = "inside";
  proclaim a;
}
proclaim a;
```

Output:

```
inside
outside
```

This is not a redeclaration error because the second a is in a
different scope.

## Errors

Every error file is in test/lab5. Syntax errors are found before the
program runs, so nothing prints. Runtime errors stop the program
where they happen, so lines before the error still print.

### Unmatched braces

File: error_unclosed_brace.olympus

```
{
  forge a = 1;
  proclaim a;
```

Output:

```
[line 4] Error at end: Expected '}' after block.
```

File: error_extra_brace.olympus

```
forge a = 1;
}
proclaim a;
```

Output:

```
[line 2] Error at '}': Unmatched '}'.
```

### Invalid assignment target

File: error_assign_target.olympus

```
forge a = 1;
forge b = 2;
1 = 2;
a + b = 3;
(a) = 4;
```

Output:

```
[line 3] Error at '=': Invalid assignment target.
[line 4] Error at '=': Invalid assignment target.
[line 5] Error at '=': Invalid assignment target.
```

Only a plain variable name can go on the left side of =. (a) is
not allowed either because it is a grouping, not a variable.

### Bad declarations

File: error_declaration.olympus

```
forge = 5;
forge 1 = 2;
forge a = 1
proclaim a;
```

Output:

```
[line 1] Error at '=': Expected variable name after 'forge'.
[line 2] Error at '1': Expected variable name after 'forge'.
[line 4] Error at 'proclaim': Expected ';' after variable declaration.
```

### Undefined variable

File: error_undefined.olympus

```
proclaim "before";
proclaim missing;
proclaim "after";
```

Output:

```
before
Runtime error: [line 2] Undefined variable 'missing'.
```

File: error_assign_undefined.olympus

```
ghost = 5;
```

Output:

```
Runtime error: [line 1] Undefined variable 'ghost'.
```

### Using a variable outside its block

File: error_out_of_scope.olympus

```
{
  forge inner = "only in the block";
  proclaim inner;
}
proclaim inner;
```

Output:

```
only in the block
Runtime error: [line 5] Undefined variable 'inner'.
```

### Redeclaration

File: error_redeclaration.olympus

```
forge a = 1;
proclaim a;
forge a = 2;
proclaim a;
```

Output:

```
1
Runtime error: [line 3] Sorry, that variable already exists.
```

All the tests gave the output I expected. The tests from Labs 1 to 4
still run too.

## Limitations

There are no if statements, loops, or functions yet, so fate and
cycle still don't do anything. Redeclaration is only caught while
the program is running, not before.

## AI help

I used Claude to help write the variable and block code, the
environment, and the test. I picked the design
choices. The AI code is marked with start and end AI code comments.
