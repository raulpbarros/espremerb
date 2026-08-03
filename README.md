# EspremeRB

Conversor de arquivos para Markdown via **MarkItDown**, com GUI drag-and-drop e CLI.

"Espreme" documentos (PDF, DOCX, PPTX, XLSX, HTML, imagens, etc.) e devolve `.md`, reduzindo consumo de tokens ao ler docs no Claude Code.

## Estrutura

```
martkitdown/
├── input/          ← arquivos originais
├── output/         ← arquivos .md convertidos
├── espremerb.py    ← app GUI (customtkinter + drag-and-drop)
├── build.bat        ← build do .exe (PyInstaller)
├── EspremeRB.spec
├── EspremeRB.ico
├── make_icon.py
└── CLAUDE.md        ← instruções de uso via CLI/Claude Code
```

## Uso — GUI

```powershell
python espremerb.py
```

Arraste arquivo(s) pro visor. Saída vai pra `output/` (configurável).

## Uso — CLI

```powershell
markitdown input\arquivo.pdf -o output\arquivo.md
```

Todos arquivos do `input/`:

```powershell
Get-ChildItem input\* | ForEach-Object { markitdown $_.FullName -o "output\$($_.BaseName).md" }
```

## Formatos suportados

| Formato | Extensões |
|---|---|
| PDF | `.pdf` |
| Word | `.docx`, `.doc` |
| PowerPoint | `.pptx`, `.ppt` |
| Excel | `.xlsx`, `.xls` |
| HTML | `.html`, `.htm` |
| Imagens (OCR) | `.png`, `.jpg`, `.jpeg`, `.gif`, `.bmp`, `.webp` |
| ZIP | `.zip` |
| Texto | `.txt`, `.csv`, `.json`, `.xml` |

## Build do executável

```powershell
build.bat
```

Gera `dist\EspremeRB.exe` via PyInstaller.

## Requisitos

- Python 3.10+
- `markitdown`, `customtkinter`, `tkinterdnd2`
- ffmpeg (opcional, só p/ transcrição de áudio — sem ele demais formatos funcionam normal)

## Repo

https://github.com/raulpbarros/espremerb.git
