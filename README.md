# coreano-widget

Sorgente di vocaboli coreani per un widget KWGT su Android. Il widget legge
**solo** `widget.txt`, tramite l'URL raw:

```
https://raw.githubusercontent.com/sam951/coreano-widget/main/widget.txt
```

Le liste di partenza stanno in `liste/`; `widget.txt` è il risultato
pubblicato, generato da una o più liste.

## Formato

Una parola per riga, cinque campi separati da `;`:

```
coreano;lettura;significato;frase;traduzione
```

Esempio:

```
물;mul;Acqua;물 좀 주세요.;Mi dia un po' d'acqua, per favore.
```

Lettura: romanizzazione riveduta (RR) basata sulla pronuncia, senza marcare la tensificazione (읽다 → ikda, 좋다 → jota, 먹다 → meokda).

Regole (fatte rispettare da `scripts/valida.py` su `liste/*.txt` e `widget.txt`):

- UTF-8 senza BOM, fine riga LF;
- una parola per riga, niente righe vuote né commenti;
- esattamente 5 campi, nessuno vuoto;
- vietati `;` dentro i campi e i caratteri `|` `$` `#` `[` `]`;
- il campo coreano deve contenere almeno un carattere Hangul;
- nessun campo coreano ripetuto nello stesso file.

## Aggiungere una lista

1. Crea `liste/<nome>.txt` (es. `liste/a1-cibo.txt`) nel formato sopra.
2. Controlla:

   ```
   python scripts/valida.py
   ```

   Gli errori escono come `file:riga: motivo`; exit code 1 se ce ne sono.

## Pubblicare

Scegli le liste da mettere nel widget, nell'ordine voluto:

```
python scripts/pubblica.py a1-base a1-cibo
```

Lo script concatena le liste in `widget.txt`, scartando le parole il cui campo
coreano è già comparso (vince la prima occorrenza). Se una lista non è valida,
`widget.txt` non viene toccato. Poi fai commit e push: il widget vede la nuova
versione appena GitHub aggiorna il raw (può servire qualche minuto di cache).

Su ogni push e pull request la GitHub Action `valida` esegue `valida.py`.

Richiede Python 3.9+ e nessuna dipendenza esterna.
