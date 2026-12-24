# biosamples-mcp

Labs often describe samples in free text. This tool turns one sentence into a structured sample record, **asks for what is missing**, and searches the public EMBL-EBI BioSamples archive. An AI assistant can use it through MCP (Model Context Protocol).

[![A notebook, a recogniser and a labelled sample tube in 3D](docs/bild.jpg)](https://anas9-8.github.io/biosamples/)

**[Try it in your browser](https://anas9-8.github.io/biosamples/)** (German and English, nothing to install)

![Flow from input to output](docs/ablauf.svg)

## The problem

A public sample archive is only useful when every record has the same fields. People write "liver biopsy from a patient in London" instead. An AI assistant that fills the gaps by guessing makes it worse. This tool only fills in what it can read, and asks for the rest.

## Run it on your computer

You need Python 3.11 or newer.

```bash
git clone https://github.com/Anas9-8/biosamples-mcp.git
cd biosamples-mcp
pip install -r requirements.txt
uvicorn src.server:app          # API with documentation at http://localhost:8000/docs
```

Optional web page, in a second terminal: `pip install -r requirements-ui.txt`, then `streamlit run ui/app.py`. With Docker: `cp .env.example .env`, then `docker compose up --build`.

To use it in Claude Desktop, copy `examples/claude_desktop_config.json` into its settings and correct the folder.

## The five tools

| Tool | What it does |
|---|---|
| `search_biosamples` | keyword search |
| `fetch_biosample` | shows one record by its number |
| `natural_search_biosamples` | turns a sentence into search filters |
| `smart_submit_biosample` | reads a sentence, asks for missing details, shows a preview |
| `submit_biosample` | sends a complete record, **switched off** unless `BIOSAMPLES_ALLOW_SUBMIT=yes` |

Tests: `pytest`. The search and fetch tests read from the real archive and need the internet. No test sends anything.

## Limitations

- The recogniser uses short English word lists for three organisms, not an AI model. Anything else is asked.
- It knows no spelling mistakes and no negation: "no diabetes" is read as diabetes.
- Searching needs the internet and depends on the archive being reachable.
- BioSamples is public and permanent. Please never send test records. Early development of this project did that, which is why sending is now switched off and needs a confirmed preview.

This is an independent project and not affiliated with EMBL-EBI. This project was built with the help of AI tools. Simple explanation in German: [ERKLAERUNG.md](ERKLAERUNG.md).
