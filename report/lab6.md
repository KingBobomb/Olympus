# Lab 6: Control Flow
Name: Korey
Language: Olympus

## What the program does

This lab adds control flow to Olympus: if statements, while loops,
for loops, and the logical operators and and or.

I kept the Greek theme for the keywords:

```
fate       if
otherwise  else
cycle      while
labor      for   (like the labors of Heracles)
allied     and
either     or
```

fate, otherwise, and cycle were already keywords from Lab 1. I
added labor, allied, and either in this lab.

## Grammar

I added these rules to the Lab 5 grammar:

```
statement  → printStmt | exprStmt | block
           | ifStmt | whileStmt | forStmt ;
ifStmt     → "fate" "(" expression ")" statement
             ( "otherwise" statement )? ;
whileStmt  → "cycle" "(" expression ")" statement ;
forStmt    → "labor" "(" ( varDecl | exprStmt | ";" )
             expression? ";" expression? ")" statement ;

assignment → IDENTIFIER "=" assignment | logic_or ;
logic_or   → logic_and ( "either" logic_and )* ;
logic_and  → equality ( "allied" equality )* ;
```

allied binds tighter than either, the same way * binds tighter
than +.

## What I changed

I added If and While to src/stmt.py and Logical to src/expr.py. The
parser has new methods for fate, cycle, labor, allied, and either.
The interpreter runs If and While and handles Logical. The scanner
knows the three new keywords. The AST printer can print allied and
either.

There is no For class. A labor loop is turned into a While loop
while parsing. That is explained in another section.

## What counts as true

A condition is false if it is false, void, 0, or an empty string.
Everything else is true. 

## How to run

Run these from the main Olympus folder.

To run one file: python3 src/main.py test/lab6/for.olympus

To run every Lab 6 test: python3 test/lab6/test_control_flow.py

## fate and cycle examples

File: test/lab6/if_while.olympus

```
// fate (if) with otherwise (else)
forge power = 100;
fate (power > 50) proclaim "strong";
otherwise proclaim "weak";

fate (power < 50) {
  proclaim "this does not print";
} otherwise {
  proclaim "otherwise ran";
}

// fate without otherwise
fate (power == 100) proclaim "100";

// cycle (while)
forge count = 3;
cycle (count > 0) {
  proclaim count;
  count = count - 1;
}
proclaim "liftoff";
```

Output:

```
strong
otherwise ran
exactly 100
3
2
1
liftoff
```

## Variable declaration of fate

I made this a syntax error. If the body of a fate, otherwise, cycle,
or labor is a forge without braces, the parser stops with an error
that says to put it inside { }.

I chose this because a variable made that way would be useless.
Without braces it is not clear what scope the variable belongs to,
and nothing could use it after the fate ends. If you want a
variable in the body, put the body in a block.

File: test/lab6/error_declaration_body.olympus

```
// Without braces this is a syntax error
fate (true) forge hero = "Perseus";
cycle (false) forge x = 1;
```

Output:

```
[line 2] Error at 'forge': A variable declaration can't be the body of 'fate'. Put it inside { }.
[line 3] Error at 'forge': A variable declaration can't be the body of 'cycle'. Put it inside { }.
```

With braces it works.

File: test/lab6/declaration_body.olympus

```
// With braces this works
fate (true) {
  forge hero = "Perseus";
  proclaim hero;
}
```

Output:

```
Perseus
```

## dangling else

When there are two fates and one otherwise, it is not clear which
fate the otherwise goes with. In Olympus the otherwise always goes
with the closest fate before it.

This happens because of how the parser works. After it reads the
inner fate's body, it checks right away if the next token is
otherwise. The inner fate grabs it before the outer fate gets a
chance to.

File: test/lab6/dangling_else.olympus

```
// The otherwise belongs to the closest fate
fate (true) fate (false) proclaim "inner fate"; otherwise proclaim "inner otherwise";

fate (false) fate (true) proclaim "inner fate"; otherwise proclaim "inner otherwise";
proclaim "done";
```

Output:

```
inner otherwise
done
```

In the first line the outer fate is true and the inner one is false,
so the otherwise runs. That proves it belongs to the inner fate.

In the second line the outer fate is false. If the otherwise
belonged to the outer fate it would print "inner otherwise", but
nothing prints. So it belongs to the inner fate, which is skipped
along with everything else.

A stray otherwise with no fate before it is also an error.

File: test/lab6/error_otherwise.olympus

```
proclaim "start";
otherwise proclaim 1;
fate (true) proclaim 2; otherwise proclaim 3; otherwise proclaim 4;
```

Output:

```
[line 2] Error at 'otherwise': Found 'otherwise' without a 'fate' before it.
[line 3] Error at 'otherwise': Found 'otherwise' without a 'fate' before it.
```

## Parenthesis errors for fate and cycle

File: test/lab6/error_if_parens.olympus

```
fate true) proclaim 1;
fate (true proclaim 2;
cycle false) proclaim 3;
cycle (false proclaim 4;
```

Output:

```
[line 1] Error at 'true': Expected '(' after 'fate'.
[line 2] Error at 'proclaim': Expected ')' after fate condition.
[line 3] Error at 'false': Expected '(' after 'cycle'.
[line 4] Error at 'proclaim': Expected ')' after cycle condition.
```

## labor (for) examples

File: test/lab6/for.olympus

```
// Count from 0 to 4
labor (forge i = 0; i < 5; i = i + 1) {
  proclaim i;
}

// Add up 1 to 10
forge total = 0;
labor (forge n = 1; n <= 10; n = n + 1) total = total + n;
proclaim total;

// First 8 Fibonacci numbers
forge a = 0;
forge temp;
labor (forge b = 1; a < 20; b = temp + b) {
  proclaim a;
  temp = a;
  a = b;
}

// Leaving out the first and last parts
forge k = 3;
labor (; k > 0;) {
  proclaim k;
  k = k - 1;
}
```

Screenshot of running it:

![labor loop output](lab6_for_screenshot.png)

The output is 0 to 4, then 55 (the sum of 1 to 10), then the
Fibonacci numbers 0 1 1 2 3 5 8 13, then 3 2 1.

The loop variable only exists inside the loop.

File: test/lab6/error_for_scope.olympus

```
labor (forge i = 0; i < 2; i = i + 1) proclaim i;
proclaim i;
```

Screenshot of running it:

![labor scope output](lab6_for_scope_screenshot.png)

It prints 0 and 1, then Undefined variable 'i' on line 2, because i
went away when the loop ended.

## Desugaring

Desugaring means taking a new piece of syntax and rewriting it using
things the language already has. The for loop is "syntactic sugar"
because it doesn't let you do anything new. It is just a shorter way
to write a while loop.

When the parser reads a labor loop For example:

```
labor (forge i = 0; i < 3; i = i + 1) proclaim i;
```

turns into:

```
{
  forge i = 0;
  cycle (i < 3) {
    proclaim i;
    i = i + 1;
  }
}
```

My parsing code for labor:

```python
    def for_statement(self):
        self.consume(TokenType.LEFT_PAREN, "Expected '(' after 'labor'.")

        if self.match(TokenType.SEMICOLON):
            initializer = None
        elif self.match(TokenType.FORGE):
            initializer = self.var_declaration()
        else:
            initializer = self.expression_statement()

        condition = None
        if not self.check(TokenType.SEMICOLON):
            condition = self.expression()
        self.consume(
            TokenType.SEMICOLON, "Expected ';' after labor condition."
        )

        increment = None
        if not self.check(TokenType.RIGHT_PAREN):
            increment = self.expression()
        self.consume(
            TokenType.RIGHT_PAREN, "Expected ')' after labor clauses."
        )

        body = self.body_statement("labor")

        if increment is not None:
            body = Block([body, Expression(increment)])

        if condition is None:
            condition = Literal(True)
        body = While(condition, body)

        if initializer is not None:
            body = Block([initializer, body])

        return body
```

First it reads the three parts inside the parentheses. Any of them
can be left out. Then it builds the loop from the inside out:

1. If there is an increment, it makes a block with the body and then
   the increment, so the increment runs after the body every time.
2. If there is no condition, it uses true, so the loop runs forever.
3. It wraps that in a While with the condition.
4. If there is an initializer, it puts it and the While in an outer
   block. That block is why i only exists inside the loop.

## Parenthesis errors 

File: test/lab6/error_for_parens.olympus

```
labor forge i = 0; i < 3; i = i + 1) proclaim i;
labor (forge i = 0; i < 3; i = i + 1 proclaim i;
labor (forge i = 0; i < 3) proclaim i;
```

Output:

```
[line 1] Error at 'forge': Expected '(' after 'labor'.
[line 1] Error at ')': Expected ';' after expression.
[line 2] Error at 'proclaim': Expected ')' after labor clauses.
[line 3] Error at ')': Expected ';' after labor condition.
```

Line 1 has two errors but only one real mistake. After the first
error the parser skips to the next semicolon and starts again from
i < 3; which is fine. Then it reads i = i + 1) and complains about
the ). This is a side effect of panic recovery. It can't know
it is still inside a broken labor, so it sometimes reports one extra
error after a real one.

## allied and either

File: test/lab6/logical.olympus

```
forge age = 25;
forge hero = true;

// allied (and) and either (or) together
fate (age > 18 allied hero either age > 65) proclaim "can join the quest";

// They return one of their values
proclaim void either "Zeus";
proclaim "Hera" allied "Athena";
proclaim false allied "never checked";

// Short circuit: the right side is skipped
forge called = false;
false allied (called = true);
proclaim called;
true either (called = true);
proclaim called;
```

Output:

```
can join the quest
Zeus
Athena
false
false
false
```

The first fate uses both. allied goes first, so it means
(age > 18 allied hero) either age > 65. That is true.

either gives back the left side if it is true, otherwise the right
side. allied gives back the left side if it is false, otherwise the
right side. That's why void either "Zeus" prints Zeus.

They also short circuit. If allied already knows the answer is
false, or either already knows it is true, the right side never
runs. That's why called stays false.

## Limitations

There is no break or continue. A labor loop with no condition runs
forever.

## AI help

I used Claude to help write the control flow code, and the test. I picked the keyword names and design choices. The AI
code is marked with start and end AI code comments.
