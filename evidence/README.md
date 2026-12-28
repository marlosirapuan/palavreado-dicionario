# Evidências de significado e de uso

Arquivos derivados, usados por `build_dictionary.py` para descartar as palavras sem significado que o VERO gera. Não edite à mão: rode `extract_evidence.py`.

| Arquivo | Conteúdo | Origem |
|---|---|---|
| `definitions.tsv` | Palavras com definição e a edição que as define (`p`: português, `e`: inglês) | Wikcionário e Wiktionary, extraídos por [kaikki.org](https://kaikki.org) em 2026 |
| `forms.tsv` | Flexão e palavra de origem | Os mesmos |
| `frequency.tsv` | Palavras com 5 ou mais aparições em legendas | [FrequencyWords](https://github.com/hermitdave/FrequencyWords), de Hermit Dave, sobre o OpenSubtitles |

## Licença
Os três arquivos são adaptações reduzidas das fontes e ficam sob a [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.pt-br), a mesma licença delas. Créditos: colaboradores do Wikcionário e do Wiktionary, Hermit Dave e OpenSubtitles.
