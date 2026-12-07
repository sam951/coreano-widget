# Widget KWGT "Coreano"

Widget Android (KWGT 3.82) che mostra una parola coreana con lettura, significato ed esempio,
scaricando la lista da `widget.txt` di questo repo.

## File

| Percorso | Cosa contiene |
|---|---|
| `gen.py` | **Sorgente**: genera tutto il widget. Le modifiche si fanno qui, non nei file in `dist/`. |
| `dist/Coreano.kwgt` | Preset pronto da importare (KWGT Pro). Contiene i font. |
| `dist/Coreano_clip.txt` | Stesso widget come clip da incollare nell'editor (KWGT free). |
| `dist/preset_thumb_*.jpg` | Miniature incluse nel `.kwgt`. |
| `fonts/` | Pretendard Bold/Medium/Regular (licenza SIL OFL, `OFL-Pretendard.txt`). |

## Rigenerare

```
python kwgt/gen.py
```

Solo libreria standard di Python. La lista di riserva offline incorporata nel widget è
`liste/a1-base.txt`. L'output è riproducibile: stesso input, stessi file.

## Come funziona

- **Komponent "Coreano"**: contiene variabili globali e flow, quindi funziona anche come clip.
- **Lista**: `lista` = `remoto` (scaricata da `url`) se valida, altrimenti `locale` (riserva).
- **Indice**: in modalità "giorno" vale giorno dell'anno + contatore, altrimenti solo il contatore; poi modulo numero di parole.
- **Flow**:
  - `Favanti`: tocco sulla parola → contatore +1 e risposte nascoste.
  - `Fsblocco`: in modalità sblocco avanza quando lo schermo viene sbloccato (`si(visible)`/`si(locked)`).
  - `Fscarica`: scarica `url` all'avvio, alle 6:17 e con l'icona di aggiornamento.
  - `Fgiorno`: a cambio giorno nasconde le risposte.
- **Variabili da regolare nel Komponent**: URL, modalità, colori delle pillole, colore e intensità dell'alone, font. Quelle marcate "(interno)" non vanno toccate.

## Lezioni imparate (KWGT)

- **Niente `config_fx` (ombra di livello) sul Komponent**: rompe le aree di tocco e l'ultimo
  elemento toccabile cattura i tocchi su tutto il widget. Usa `fx_shadow` sui singoli moduli.
- **Niente scala legata a una variabile globale** (`config_scale_value`): per ridimensionare usa la
  scala della radice.
- **Niente aree trasparenti sovrapposte** per i tocchi: ogni azione sta sull'elemento visibile stesso.
- **Simboli non presenti nel font** (es. ↻) vengono disegnati con font diversi in editor e home:
  usa icone SVG (FontIcon `name#<gzip+base64>`).
- **Lo stato del widget** (contatore, modalità, risposte mostrate) è salvato per ogni istanza,
  fuori dal preset; l'editor mostra i valori iniziali.
