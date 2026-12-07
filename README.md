# ASCII box diagram

View, Edit and Check ASCII-based diagram

## CONTEXT

Avionic software artefacts (code, documents, tests...) shall:
- be usable for the next 30 years
- be reviewed or be the result of a formally proven transformation of a reviewed source

to comply, asciibox:
- use plain text as datamodel which also make it diff/merge friendly
- has no datamodel transformation (WYSIWYG) so the data you review is the data you deliver
- is an helper to edit such diagram faster than with a basic text editor so no formalization is needed

## PREVIEW

```
+---------------------------------------------------------+
| asciibox architecture example                           |
|    +---------+   +--------+   +--------+                |
|    | browser |   | VSCode |   |  CLI   |                |
|    +---------+   +--------+   +--------+                |
|          |            |           |                     |
|          o----o  o----o           |                     |
|               v  v                v                     |
|            +--------+  check  +--------+                |
|            |        |<--------|        |     +-------+  |
|            | editor |  export |  lib   |---->| .txt  |  |
|            |        |-------->|        |     +-------+  |
|            +--------+         +--------+                |
+---------------------------------------------------------+
```

## FORMAT

- boxes are made of `-` and `|` for they border, and four `+` as corner.
- links are made of `-` and `|` for they path, `o` for the elbows and `v` `>` `<` `^` for they head
- boxes can be nested
- links cannot overlap boxes borders
- text shall be inside a box

## GUI EDITOR

Create/move/resize link and box with a minimalist/intuitive graphical interface

See editor welcome screen for usage

## CLI USAGE

The GUI editor page is also usable as commandline using [quickjs](https://github.com/bellard/quickjs)

```bash
qjs asciibox.html parse [FILE] # ascii -> JSON -> dump {errors,boxes,links}
qjs asciibox.html check [FILE] # ascii -> JSON -> exit {errors}
qjs asciibox.html lint  [FILE] # ascii -> JSON -> ascii
qjs asciibox.html draw  [FILE] # JSON  -> ascii
```

## IDE USAGE

TODO: VSCode can edit asciibox with a webview of the editor 