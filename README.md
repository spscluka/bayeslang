# BayesLang

Domenski specifičan, statički tipiziran i interpretirani jezik za opis probabilističkih
modela i izračunavanje verovatnoća (Monty Hall, Bajesove zagonetke, simulacije...).
Projekat iz predmeta Programski prevodioci (Računarski fakultet).

**Autor:** Luka Spasić (RN 44/2024)

## Status

- [x] Specifikacija jezika i 10 primera (`docs/`, `examples/`)
- [x] Leksička analiza (`bayeslang/lexer.py`)
- [ ] Sintaksna analiza (parser, AST)
- [ ] Semantička analiza
- [ ] Interpreter: Monte Karlo simulacija
- [ ] Interpreter: egzaktna enumeracija (opciono, zavisi od izbora komparativne analize)
- [ ] Evaluacija i naučni rad

## Struktura

| Folder | Sadržaj |
|---|---|
| `docs/` | specifikacija jezika (tokeni, gramatika, semantička pravila) |
| `examples/` | primeri programa (`.bayes`) i `expected.json` sa tačnim rezultatima |
| `bayeslang/` | izvorni kod prevodioca |
| `tests/` | testovi |

## Pokretanje

Potreban je samo Python 3.9+, bez dodatnih biblioteka.

```
python -m bayeslang.lexer examples/01_tri_novcica.bayes   # ispis tokena
python -m unittest discover -s tests -v                    # testovi
```

## Korišćeni AI alati

Specifikacija jezika je inicijalno generisana pomoću Google AI Studio.