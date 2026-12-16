# ASCII box diagram

View, Edit and Check ASCII-based diagram

```asciibox
+---------------------------------------------------------+
| asciibox architecture overview                          |
|                                                         |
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

## CONTEXT

In Avionic software, all artefacts (code, documents, tests...) shall:
- be usable for the next 30 years
- be reviewed either
  - as they final form (ex: review the ELF, not the .c), or 
  - as they source form if transformation is formally proven (ex: compcert)

To comply, asciibox is a format that:
- use plain text as storage (which also make it diff/merge friendly)
- use no transformation : the data you see/edit/review is the final form
- comes with a WYSIWYG editor much easier to use than a regular text editor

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

## IDE (VSCODE) USAGE

* add a "Edit diagram" lens above every closed ```` ```asciibox ```` fence in `.md` file which opens and keep synchronized the diagram between the graphic editor and the text editor.
* **Custom editor** for `*.asciibox` (default) and `*.txt` (opt-in: "Reopen Editor With... > AsciiBox Editor"). The whole file is the diagram.
