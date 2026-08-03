# martkitdown — Conversor de Arquivos para Markdown

Ferramenta de conversão de documentos para `.md` via **MarkItDown 0.1.6**, otimizando consumo de tokens no Claude Code.

Repo: https://github.com/raulpbarros/espremerb.git

## Estrutura

```
martkitdown/
├── input/    ← arquivos originais (PDF, DOCX, PPTX, XLSX, HTML, imagens, etc.)
├── output/   ← arquivos .md convertidos
└── CLAUDE.md
```

## Como converter

### Arquivo único
```powershell
markitdown input\arquivo.pdf -o output\arquivo.md
```

### Todos arquivos de um tipo no input/
```powershell
Get-ChildItem input\*.pdf | ForEach-Object { markitdown $_.FullName -o "output\$($_.BaseName).md" }
```

### Qualquer formato suportado
```powershell
Get-ChildItem input\* | ForEach-Object { markitdown $_.FullName -o "output\$($_.BaseName).md" }
```

## Formatos suportados

| Formato | Extensões |
|---------|-----------|
| PDF | `.pdf` |
| Word | `.docx`, `.doc` |
| PowerPoint | `.pptx`, `.ppt` |
| Excel | `.xlsx`, `.xls` |
| HTML | `.html`, `.htm` |
| Imagens | `.png`, `.jpg`, `.jpeg`, `.gif`, `.webp` (OCR) |
| Áudio | `.mp3`, `.wav` (transcrição — requer ffmpeg) |
| ZIP | `.zip` (converte conteúdo interno) |
| Texto | `.txt`, `.csv`, `.json`, `.xml` |

## Uso no Claude Code

Para que o Claude leia documentos sem custo alto de tokens:
1. Coloque o arquivo original em `input/`
2. Converta: `markitdown input\arquivo.ext -o output\arquivo.md`
3. Peça ao Claude para ler `output\arquivo.md`

## Notas

- ffmpeg ausente: conversão de áudio/vídeo não funciona, demais formatos OK
- Saída sempre UTF-8
- Imagens: OCR automático via modelo de visão se disponível
