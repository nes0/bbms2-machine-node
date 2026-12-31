# Reference: datasheets and third-party drawings

Somewhere to keep the documents the design is made from: datasheets, manufacturers' drawings, STEP models of
modules and connectors, dimensioned drawings of the junction box. **Nothing here is checked in except this file**
(see `.gitignore`), because most of it isn't ours to redistribute, and it can be big.

A suggested layout:

```
datasheets/     parts' datasheets (op-amp, TVS, relay, connectors)
modules/        the ready-made modules: ESP32 dev board, power supply, e-paper, RDM6300
enclosure/      the junction box and the lever connectors
```

`economic-parts.csv` is JLCPCB's basic and preferred-extended parts (no loading fee), from
[jlcpcb-economic-parts](https://lrks.github.io/jlcpcb-economic-parts/). It is updated weekly; fetch it again with

```
curl -o economic-parts.csv https://lrks.github.io/jlcpcb-economic-parts/economic-parts.csv
```

Name each file so it can be found again: the part number, then what it is
(`TLV9002-datasheet.pdf`, `Wago-221-415-drawing.pdf`).

When the design depends on something here, say where it came from where it's used: a comment in the `.scad`
file, the datasheet field of the KiCad symbol (a URL, so it works for anyone), or a note in the README.

A file that should be kept with the project after all (a drawing made for us, say) can be added with
`git add -f hardware/reference/<file>`.
