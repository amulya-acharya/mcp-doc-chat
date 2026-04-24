from mcp.server.fastmcp import FastMCP
from pydantic import Field
from mcp.server.fastmcp.prompts import base
mcp = FastMCP("DocumentMCP", log_level="ERROR")


docs = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    "financials.docx": "These financials outline the project's budget and expenditures.",
    "outlook.pdf": "This document presents the projected future performance of the system.",
    "plan.md": "The plan outlines the steps for the project's implementation.",
    "spec.txt": "These specifications define the technical requirements for the equipment.",
}

@mcp.tool(
    name="read_doc_content",
    description="Reads the content of a document and returns it as a string."
)
def read_document(
    doc_id: str = Field(description="ID of the document to read.")
):
    if doc_id not in docs:
        raise ValueError(f"Document with ID '{doc_id}' not found.")
    return docs[doc_id]

@mcp.tool(
    name="edit_doc_content",
    description="Edits the content of a document based on the provided new content."
)
def edit_document(
    doc_id: str = Field(description="ID of the document to edit."),
    old_str: str = Field(description="The string to be replaced. Must match exactly, including whitespace."),
    new_str: str = Field(description="The new string to replace the old string.")
):
    if doc_id not in docs:
        raise ValueError(f"Document with ID '{doc_id}' not found.")
    docs[doc_id] = docs[doc_id].replace(old_str, new_str)
    
@mcp.resource(
    "docs://documents",
    mime_type="application/json"
)
def list_docs() -> list[str]:
    return list(docs.keys())

@mcp.resource(
    "docs://documents/{doc_id}",
    mime_type="text/plain"
)
def fetch_doc(doc_id: str) -> str:
    if doc_id not in docs:
        raise ValueError(f"Document with ID '{doc_id}' not found.")
    return docs[doc_id]

# TODO: Write a prompt to rewrite a doc in markdown format
@mcp.prompt(
    name="format",
    description="Rewrites a contents of the document in markdown format."
)
def format_doc(
    doc_id: str = Field(description="ID of the document to format.")
) -> list[base.Message]:
    prompt = f"""
    Your goal is to reformat a document to be written with markdown syntax.

    The id of the document you need to reformat is:
    <document_id>{doc_id}</document_id>

    Add in headers, bullet points, tables, etc as neccessary. Feel free to add in examples, diagrams, or other content that would be helpful to understand the document.
    Use the 'edit_doc_content' tool to make edits to the document. After the document is fully reformatted, use the 'read_doc_content' tool to read the content of the document and return it as the final answer.
    """
    return [base.UserMessage(prompt)]
# TODO: Write a prompt to summarize a doc


if __name__ == "__main__":
    mcp.run(transport="stdio")
