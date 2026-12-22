# Languages · Hub Corsi (GitHub Pages)

## Struttura ad albero
```text
languages/
├── index.html                           # Hub principale: scegli la lingua
├── russian/
│   └── a1-taina-karavana/
│       ├── index.html                   # Player unico Moduli 1–3 (espandibile fino a 20)
│       ├── pdf/                         # Inserisci modulo_1_russo_a1.pdf, modulo_2_russo_a1.pdf, modulo_3_russo_a1.pdf
│       └── audio/
│           ├── m1/                      # (Opzionale) MP3 s01.mp3, c01.mp3, d01.mp3...
│           ├── m2/
│           └── m3/
├── greek/
│   └── a2-akropolis/                    # Pronto per il tuo corso di greco
└── arabic/                              # Pronto per il futuro corso di arabo
```

## Come pubblicarlo su GitHub Pages
1. Crea un repository pubblico chiamato `languages`.
2. Scompatta questo ZIP e carica nella root del repository: `index.html`, `README.md` e le cartelle `russian/`, `greek/`, `arabic/`.
3. Metti i 3 PDF generati in `russian/a1-taina-karavana/pdf/`.
4. Vai su **Settings → Pages → Build and deployment**:
   - Source: `Deploy from a branch`
   - Branch: `main` / `/ (root)`
   - Premi **Save**.
5. Avrai il link permanente `https://<tuo-username>.github.io/languages/`.
