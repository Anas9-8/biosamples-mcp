<a href="https://anas9-8.github.io/biosamples/"><img src="docs/bild.jpg" width="100%" alt="A sample store in the evening: notebook, label printer, freezer box and a screen with recognised details"></a>

<h1 align="center">biosamples-mcp: samples nobody has to guess about</h1>

<p align="center">Turns one sentence about a sample into a complete record and <b>asks for what is missing</b>. An AI assistant can use it too.</p>

<p align="center"><a href="https://anas9-8.github.io/biosamples/"><img src="docs/demo.svg" height="48" alt="Try it live in the browser"></a></p>

> [!IMPORTANT]
> **This is a working program, not only a 3D animation.**
> **[▶ Try it yourself](https://anas9-8.github.io/biosamples/#eigene)** – describe a sample in one sentence and see the record and what is still missing. No sign-up.
> The 3D room above the tool explains how the process works.

<p align="center"><code>Python</code> <code>MCP</code> <code>REST API</code> <code>JSON</code> <code>pytest</code> <code>BPMN 2.0</code> <code>GitHub Actions</code></p>

> [!TIP]
> **50 of 50.** That many blood samples related to diabetes, looked at in the public archive, state neither the country nor the date. Later nobody can add it. Write a sentence of your own in the demo and see what it asks you.

<table><tr><td width="33%" valign="top"><b>The problem</b><br><br>A sample without place and date cannot be used again safely. Yet in public archives this is common, because nobody asked while the researcher still knew.</td><td width="33%" valign="top"><b>The tool</b><br><br>reads a sentence in English or German, checks it against a list of required details and asks one question for every gap. It never guesses.</td><td width="33%" valign="top"><b>The result</b><br><br>A record in the format of the BioSamples archive of EMBL-EBI. A person checks it and submits it there. This tool cannot send anything.</td></tr></table>

## How it works

![BPMN plan of the project](docs/prozess.svg)

The AI assistant may talk, but the fixed rules decide whether something is missing, and a person answers. The plan is a real BPMN 2.0 file: [docs/prozess.bpmn](docs/prozess.bpmn). It opens, for example, at [bpmn.io](https://demo.bpmn.io/).

## The gap in the archive

Asked with this tool on 2026-12-24:

| Question to the archive | Looked at | Fits | Country or date missing | Does not fit |
|---|---|---|---|---|
| Human blood samples collected in Europe after 2020 related to diabetes | 50 | 0 | 50 | 0 |
| Mouse liver samples after 2015 | 60 | 0 | 60 | 0 |
| Human lung cancer tissue from Germany | 60 | 0 | 39 | 21 |

EMBL-EBI published a [project idea for Google Summer of Code 2026](https://www.ebi.ac.uk/about/events/events/public-event/2025/2026-google-summer-of-code/) about exactly this.

## Three tools for an AI assistant

MCP (Model Context Protocol) is an open way to give an assistant tools. This server offers three:

| Tool | What it does |
|---|---|
| `describe_sample` | reads a sentence, returns questions or the finished record. Every detail keeps the words it came from |
| `search_biosamples` | searches the archive with a sentence and says which records do not state place or time |
| `fetch_biosample` | reads one public sample and lists what its description lacks |

## Files and folders

```text
src/parser.py         finds the details in a sentence
src/words.json        the words it knows
src/record.py         checks, asks, builds the record
src/checklists.json   which details are required
src/archive.py        reads from the archive, at most three requests per second
src/mcp_server.py     the three tools for an assistant
tests/                use prepared answers and need no internet
```

## Run it

<details>
<summary><b>In the terminal (Python 3.11 or newer)</b></summary>

```bash
git clone https://github.com/Anas9-8/biosamples-mcp.git
cd biosamples-mcp
pip install -r requirements.txt
python -m src "Human blood sample from Heidelberg"
```

</details>

<details>
<summary><b>With an AI assistant such as Claude Desktop</b></summary>

Add this to the settings of the assistant and correct the folder:

```json
{"mcpServers": {"biosamples": {"command": "python", "args": ["-m", "src.mcp_server"], "cwd": "C:/path/to/biosamples-mcp"}}}
```

</details>

<details>
<summary><b>Tests</b></summary>

```bash
pytest
```

The browser version answers 26 shared test sentences exactly like the Python code.

</details>

## Limits

- It uses short word lists, not an AI model: 3 organisms, 16 materials, 14 entries for diseases, 17 countries. Anything else is asked. It does not correct spelling mistakes.
- Place and time are compared only for the first 60 records of an answer.
- The two checklists are my own short examples, not official ones of the archive.
- Early in development, test records were sent to the public archive by mistake. That is why this version cannot send at all.
- An independent project, not affiliated with EMBL-EBI.

Built with the help of AI tools. Simple explanation in German, with interview questions: [ERKLAERUNG.md](ERKLAERUNG.md).
