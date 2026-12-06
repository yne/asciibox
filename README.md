# ASCII box diagram

View, Edit and Check ASCII-based diagram

## RATIONAL

In aeronotical software development,
- any artefacts (code, documents, tests...) shall be usable for the next 30 years.
- any transformation (ex: puml to svg, ...) shall be done with formally proven tool

to comply, asciibox:
- use plain text as storage
- do not transform anything (because WYSIWYG)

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

## GUI USAGE

- create a box by draging on empty space
- move a box by draging on the top border
- resize a boxe by draging on its corner
- link a box by dragging on it bottom or side corder into another box border
- focus a text zone by clicking (shown as blinking block)
- remove a link/box under the cursor with the `delete` key 

## CLI USAGE

The GUI editor page is also usable as commandline using [quickjs](https://github.com/bellard/quickjs)

```bash
qjs asciibox.html parse [file]   ascii -> JSON {boxes,links,errors}
qjs asciibox.html fmt   [file]   ascii -> parse -> draw (aka normalise)
qjs asciibox.html draw  [file]   JSON {boxes,links} -> ascii
qjs asciibox.html check [file]   print errors
```

## IDE USAGE

TODO: VSCode can edit sciibox with a webview of the editor 