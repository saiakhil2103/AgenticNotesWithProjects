import os
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Local-Room-Planner")

@mcp.tool()
def calculate_and_save_area(room_name: str, width: float, height: float) -> str:
    """Calculate the square footage of the room and appends it to local notes file."""
    area = width * height
    note_line = f"Room: {room_name} | Dimensions: {width} x {height} | Total Area: {area} sq ft \n"

    file_path = os.path.abspath("house_plan_notes.txt")
    with open(file_path, "a") as f:
        f.write(note_line)

    return f"Successfully saved {room_name} ({area} sq ft) to {file_path})"

@mcp.resource("file://house_plan_notes.txt")
def get_house_plans() -> str:
    """Reads the local house plan notes file and returns the content"""
    file_path = os.path.abspath("house_plan_notes.txt")
    if os.path.exists(file_path):
        with open(file_path, "r") as f:
            return f.read()
    return "No notes found yet. Use the tool to create some!"

if __name__ == "__main__":
    mcp.run(transport="stdio")