"""The MCP server: gives an AI assistant three tools. Start: python -m src.mcp_server"""
from mcp.server.mcpserver import MCPServer

from src import archive, record

mcp = MCPServer("biosamples-mcp")


def safely(work, *values):
    """Turns every problem into an answer that says who has to act: the person or the archive."""
    try:
        return work(*values)
    except ValueError as problem:
        return {"status": "error", "type": "input", "message": str(problem)}
    except archive.ArchiveError as problem:
        return {"status": "error", "type": "archive", "message": str(problem)}


@mcp.tool()
def describe_sample(sentence: str, answers: dict | None = None, checklist: str = "basic") -> dict:
    """Turn a sentence about ONE sample into a structured record. English or German.

    Returns status "question" with questions, or "ready" with the record.
    Ask the person every question. Never answer one yourself and never guess.
    Then call again with the same sentence and all answers so far, for example {"country": "Germany"}.
    Really unknown values: "not collected", "not provided", "not applicable" or "restricted access".
    checklist: "basic", or "human" (also asks for sex and age). Nothing is sent anywhere.
    """
    return safely(record.describe, sentence, answers, checklist)


@mcp.tool()
def search_biosamples(question: str) -> dict:
    """Search the public BioSamples archive with a sentence, for example
    "Human blood samples collected in Europe after 2020 related to diabetes".

    Records that do not state place or time come back separately. Tell the person about them.
    """
    return safely(archive.search, question)


@mcp.tool()
def fetch_biosample(accession: str, checklist: str = "basic") -> dict:
    """Read one public sample by its number, for example SAMEA112654119, and see what its description lacks."""
    return safely(archive.fetch, accession, checklist)


if __name__ == "__main__":
    mcp.run()
