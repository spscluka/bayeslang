# BayesLang - Specifikacija jezika i primeri programa

Autor: Luka Spasić (RN 44/2024)

Predmet: Programski prevodioci

## 1. Osnovni koncept i struktura programa

BayesLang je domenski specifičan, statički tipiziran i interpretirani programski jezik namenjen opisu diskretnih i kontinualnih probabilističkih modela i izračunavanju verovatnoća.

- Izvorni fajlovi imaju ekstenziju `.bayes`.
- Jednolinijski komentari počinju sa `//` i preskaču se tokom leksičke analize.
- Program se sastoji od nula ili više pomoćnih funkcija (`fn`) i jednog glavnog bloka `model` koji opisuje probabilistički eksperiment.
- Sam program opisuje isključivo probabilistički model, bez eksplicitnog navođenja broja simulacija u kodu. Strategija izvršavanja (Monte Karlo simulacija sa zadatim brojem uzoraka N ili egzaktna enumeracija ishoda) bira se prilikom pokretanja interpretera.
- Egzaktna enumeracija je primenljiva samo na programe sa diskretnim i konačnim prostorom ishoda (bez `uniform(a, b)` i bez petlje `while`); ostali programi se izvršavaju isključivo Monte Karlo strategijom (vidi pravilo 8 u odeljku 5).

## 2. Tipovi podataka, promenljive i izrazi

- Osnovni tipovi: `int` (celi brojevi), `float` (realni brojevi) i `bool` (`true`, `false`).
- Nizovi fiksne veličine: `tip[N] ime;` (npr. `bool[365] zauzet;`). Elementi niza se podrazumevano inicijalizuju na `0`, `0.0` ili `false`.
- Deklaracija promenljivih: skalarne promenljive zahtevaju inicijalnu vrednost prilikom deklaracije (npr. `int x = 0;`).
- Aritmetički operatori: `+`, `-`, `*`, `/`, `%`. Operator `%` je definisan samo nad tipom `int`. U mešovitim aritmetičkim izrazima sa `int` i `float`, operand tipa `int` se implicitno proširuje u `float`. Operator `/` nad dva `int` operanda vrši celobrojno deljenje. Vrednost tipa `int` može se dodeliti promenljivoj tipa `float` (implicitno proširenje), ali obrnuto nije dozvoljeno.
- Relacioni operatori: `==`, `!=`, `<`, `<=`, `>`, `>=` (vraćaju `bool`).
- Logički operatori: `&&`, `||`, `!` (rade nad tipom `bool` i vraćaju `bool`).

## 3. Kontrola toka i opsezi vidljivosti

- Svaki blok `{ ... }` (`fn`, `model`, `if`, `else`, `while`, `for`) otvara novi leksički opseg vidljivosti (scope).
- Grananje: `if (uslov) { ... } else if (uslov) { ... } else { ... }`. Vitičaste zagrade su obavezne radi izbegavanja sintaksne dvosmislenosti.
- Petlja `while (uslov) { ... }`.
- Petlja `for i in pocetak..kraj { ... }`: promenljiva `i` je tipa `int`, vidljiva je isključivo unutar tela petlje i uzima vrednosti iz poluotvorenog intervala [pocetak, kraj), tj. od `pocetak` do `kraj - 1`.

## 4. Probabilističke konstrukcije

- `flip(p)` → `bool`: Bernulijev ogled; vraća `true` sa verovatnoćom `p`, odnosno `false` sa verovatnoćom `1 - p`.
- `rand_int(a, b)` → `int`: vraća uniformno izabran ceo broj iz zatvorenog intervala [a, b].
- `uniform(a, b)` → `float`: vraća kontinualnu uniformnu slučajnu vrednost iz intervala [a, b].
- `observe(uslov);`: vrši uslovljavanje modela; ukoliko je uslov `false`, trenutna realizacija (ili grana u enumeraciji) se odbacuje.
- `query(dogadjaj);`: izračunava verovatnoću da je `bool` izraz `dogadjaj` tačan, P(dogadjaj), uslovljeno svim prethodnim `observe` naredbama.
- `expect(izraz);`: izračunava očekivanu vrednost numeričkog izraza, E[izraz].

## 5. Semantička pravila

Pre izvršavanja, semantički analizator proverava sledeća pravila nad apstraktnim sintaksnim stablom:

1. Svaka promenljiva i funkcija mora biti deklarisana pre upotrebe i vidljiva u aktivnom opsegu.
2. Tipovi u deklaracijama, dodelama, izrazima i pozivima funkcija moraju biti kompatibilni.
3. Uslovi u naredbama `if`, `while` i `observe`, kao i argument naredbe `query`, moraju biti tipa `bool`.
4. Argument naredbe `expect` mora biti tipa `int` ili `float`.
5. Veličina niza u deklaraciji mora biti pozitivan ceo broj, a indeks pri pristupu elementu niza mora biti tipa `int`.
6. Ako je argument poziva `flip(p)` konstanta, proverava se da važi 0.0 ≤ p ≤ 1.0 (za dinamičke izraze provera se vrši u toku izvršavanja).
7. Svaka putanja izvršavanja u funkciji `fn` mora se završavati naredbom `return` odgovarajućeg tipa. Naredbe `query` i `expect` dozvoljene su isključivo unutar `model` bloka.
8. Ako se program izvršava strategijom enumeracije, semantički analizator proverava da ne koristi `uniform(a, b)` i da ne sadrži petlju `while`; u suprotnom prijavljuje grešku, a program se može izvršiti samo Monte Karlo strategijom.

## 6. Formalna LL(1) gramatika

Zapis:

- `{ X }` znači nula ili više ponavljanja, a `[ X ]` opcioni deo.
- `IDENT`, `INT_LITERAL`, `FLOAT_LITERAL` i `EOF` su tokeni koje daje leksička analiza.
- Razmaci i jednolinijski komentari (`// ...`) se preskaču tokom leksičke analize.

```
program       = { functionDecl } modelDecl EOF ;
functionDecl  = "fn" IDENT "(" [ parameter { "," parameter } ] ")"
                "->" baseType block ;
parameter     = baseType IDENT ;
modelDecl     = "model" IDENT block ;

baseType      = "int" | "float" | "bool" ;

statement     = declaration
              | identStmt
              | observeStmt
              | queryStmt
              | expectStmt
              | returnStmt
              | ifStmt
              | whileStmt
              | forStmt
              | block ;

declaration   = baseType ( "[" INT_LITERAL "]" IDENT ";"
                         | IDENT "=" expression ";" ) ;
identStmt     = IDENT ( "=" expression
                      | "[" expression "]" "=" expression
                      | "(" [ argList ] ")" ) ";" ;

observeStmt   = "observe" "(" expression ")" ";" ;
queryStmt     = "query" "(" expression ")" ";" ;
expectStmt    = "expect" "(" expression ")" ";" ;
returnStmt    = "return" expression ";" ;

ifStmt        = "if" "(" expression ")" block [ "else" ( ifStmt | block ) ] ;
whileStmt     = "while" "(" expression ")" block ;
forStmt       = "for" IDENT "in" expression ".." expression block ;
block         = "{" { statement } "}" ;

expression    = logicOr ;
logicOr       = logicAnd { "||" logicAnd } ;
logicAnd      = equality { "&&" equality } ;
equality      = comparison { ("==" | "!=") comparison } ;
comparison    = term { ("<" | "<=" | ">" | ">=") term } ;
term          = factor { ("+" | "-") factor } ;
factor        = unary { ("*" | "/" | "%") unary } ;
unary         = ("-" | "!") unary | primary ;

primary       = INT_LITERAL
              | FLOAT_LITERAL
              | "true"
              | "false"
              | IDENT [ "(" [ argList ] ")" | "[" expression "]" ]
              | "(" expression ")" ;

argList       = expression { "," expression } ;
```

## 7. Primeri ispravnih programa (10 primera)

Za svaki primer navedeni su očekivani rezultat i strategije izvršavanja na koje se primer može primeniti. Isti primeri nalaze se u folderu `examples/` repozitorijuma.

### Primer 1: Tri bacanja poštenog novčića

Verovatnoća da padnu bar 2 glave. Očekivano: 0.5. Strategije: Monte Karlo i egzaktna enumeracija.

```
model TriNovcica {
    int glave = 0;
    for i in 0..3 {
        if (flip(0.5)) {
            glave = glave + 1;
        }
    }
    query(glave >= 2);
}
```

### Primer 2: Zbir dve kockice

Verovatnoća da je zbir bar 9. Očekivano: 10/36 ≈ 0.2778. Strategije: Monte Karlo i egzaktna enumeracija.

```
model DveKockice {
    int k1 = rand_int(1, 6);
    int k2 = rand_int(1, 6);
    int zbir = k1 + k2;
    query(zbir >= 9);
}
```

### Primer 3: Problem dvoje dece

Uslovna verovatnoća. Očekivano: 1/3 ≈ 0.3333. Strategije: Monte Karlo i egzaktna enumeracija.

```
model DvojeDece {
    bool prvo_decak = flip(0.5);
    bool drugo_decak = flip(0.5);
    observe(prvo_decak || drugo_decak);
    query(prvo_decak && drugo_decak);
}
```

### Primer 4: Bajesov medicinski test

Lažno pozitivni rezultati. Očekivano: ≈ 0.1610. Strategije: Monte Karlo i egzaktna enumeracija.

```
model MedicinskiTest {
    bool bolestan = flip(0.01);
    bool pozitivan = false;

    if (bolestan) {
        pozitivan = flip(0.95);
    } else {
        pozitivan = flip(0.05);
    }

    observe(pozitivan);
    query(bolestan);
}
```

### Primer 5: Monty Hall problem

Strategija promene vrata. Očekivano: 2/3 ≈ 0.6667. Strategije: Monte Karlo i egzaktna enumeracija.

```
model MontyHall {
    int nagrada = rand_int(1, 3);
    int prvi_izbor = rand_int(1, 3);
    int voditelj_otvara = 0;

    if (prvi_izbor == nagrada) {
        int drugi = (prvi_izbor % 3) + 1;
        int treci = ((prvi_izbor + 1) % 3) + 1;
        if (flip(0.5)) {
            voditelj_otvara = drugi;
        } else {
            voditelj_otvara = treci;
        }
    } else {
        voditelj_otvara = 6 - nagrada - prvi_izbor;
    }

    int novi_izbor = 6 - prvi_izbor - voditelj_otvara;
    query(novi_izbor == nagrada);
}
```

### Primer 6: Izvlačenje iz urne bez vraćanja

4 crvene i 6 plavih kuglica, obe izvučene su crvene. Očekivano: 2/15 ≈ 0.1333. Strategije: Monte Karlo i egzaktna enumeracija.

```
model UrnaBezVracanja {
    int crvene = 4;
    int ukupno = 10;

    bool prva_crvena = flip((crvene * 1.0) / ukupno);
    if (prva_crvena) {
        crvene = crvene - 1;
    }
    ukupno = ukupno - 1;

    bool druga_crvena = flip((crvene * 1.0) / ukupno);
    query(prva_crvena && druga_crvena);
}
```

### Primer 7: Bajesova mreža: kiša, prskalica i mokra trava

Verovatnoća kiše ako je trava mokra. Očekivano: ≈ 0.3577. Strategije: Monte Karlo i egzaktna enumeracija.

```
model BajesovaMreza {
    bool kisa = flip(0.2);
    bool prskalica = false;

    if (kisa) {
        prskalica = flip(0.01);
    } else {
        prskalica = flip(0.4);
    }

    bool mokra_trava = false;
    if (kisa && prskalica) {
        mokra_trava = flip(0.99);
    } else if (kisa && !prskalica) {
        mokra_trava = flip(0.8);
    } else if (!kisa && prskalica) {
        mokra_trava = flip(0.9);
    }

    observe(mokra_trava);
    query(kisa);
}
```

### Primer 8: Geometrijska raspodela

Očekivani broj bacanja do prve glave. Očekivano: 2.0. Strategije: samo Monte Karlo (petlja `while` bez gornje granice daje beskonačno mnogo ishoda).

```
model GeometrijskaRaspodela {
    int bacanja = 1;
    while (!flip(0.5)) {
        bacanja = bacanja + 1;
    }
    expect(bacanja);
}
```

### Primer 9: Problem rođendana za 23 osobe

Očekivano: ≈ 0.5073. Strategije: Monte Karlo (enumeracija je teorijski moguća, ali nepraktična: 365²³ ishoda).

```
model ProblemRodjendana {
    bool[365] zauzet;
    for d in 0..365 {
        zauzet[d] = false;
    }

    bool sudar = false;
    for osoba in 0..23 {
        int dan = rand_int(0, 364);
        if (zauzet[dan]) {
            sudar = true;
        }
        zauzet[dan] = true;
    }

    query(sudar);
}
```

### Primer 10: Kontinualna Monte Karlo simulacija sa funkcijom

Tačka u jediničnom krugu. Očekivano: π/4 ≈ 0.7854. Strategije: samo Monte Karlo (kontinualna raspodela `uniform(a, b)`).

```
fn u_krugu(float x, float y) -> bool {
    return (x * x + y * y) <= 1.0;
}

model JedinicniKrug {
    float x = uniform(0.0, 1.0);
    float y = uniform(0.0, 1.0);
    query(u_krugu(x, y));
}
```

