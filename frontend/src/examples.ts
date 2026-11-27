export interface Example {
    id: string;
    label: string;
    source: string;
}

export const examples: Example[] = [
    {
        id: "leq",
        label: "Order (leq)",
        source:
            "<chr_constraint> leq(str, str)\n\n" +
            "reflexivity @ leq(X, X) <=> true ;;\n" +
            "antisymmetry @ leq(X, Y), leq(Y, X) <=> X %= Y ;;\n" +
            "idempotence @ leq(X, Y) \\ leq(X, Y) <=> true ;;\n" +
            "transitivity @ leq(X, Y), leq(Y, Z) ==> leq(X, Z) ;;\n",
    },
    {
        id: "neq",
        label: "Inequality (neq)",
        source:
            "<chr_constraint> neq(int, int)\n\n" +
            "neq(X, X) <=> false ;;\n" +
            "neq(X, Y) <=> ground(X), ground(Y), X != Y | true ;;\n",
    },
    {
        id: "gcd",
        label: "GCD",
        source:
            "<chr_constraint> gcd(int), res(int)\n\n" +
            "gcd(0) <=> true ;;\n" +
            "gcd(N) \\ gcd(M) <=> N <= M | gcd(M - N) ;;\n" +
            "gcd(N) \\ res(M) <=> M %= N ;;\n",
    },
    {
        id: "piggy-bank",
        label: "Piggy bank",
        source:
            "<chr_constraint> piggy_bank(int)\n\n" +
            "sum @ piggy_bank(I), piggy_bank(J) <=> piggy_bank(I + J) ;;\n",
    },
    {
        id: "primes",
        label: "Primes",
        source:
            "<chr_constraint> candidate(int), prime(int)\n\n" +
            "candidate(N) <=> N > 1 | candidate(N - 1), prime(N) ;;\n" +
            "prime(Y) \\ prime(X) <=> (X % Y) == 0 | true ;;\n",
    },
    {
        id: "colorpalette-simple",
        label: "Color palette (simple)",
        source:
            "<chr_constraint> red(), blue(), yellow(), purple(), orange(), green()\n\n" +
            "purple @ red(), blue() <=> purple() ;;\n" +
            "orange @ red(), yellow() <=> orange() ;;\n" +
            "green @ blue(), yellow() <=> green() ;;\n",
    },
    {
        id: "colorpalette-factorized",
        label: "Color palette (factorized)",
        source:
            "<chr_constraint> color(str)\n\n" +
            'color("red"), color("blue") <=> color("purple") ;;\n' +
            'color("red"), color("yellow") <=> color("orange") ;;\n' +
            'color("blue"), color("yellow") <=> color("green") ;;\n' +
            'color("brown") \\ color(_) <=> true ;;\n' +
            "color(X) \\ color(Y) <=> X == Y | true ;;\n",
    },
];
