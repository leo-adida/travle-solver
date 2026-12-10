"""Small desktop overlay shell for the Travle route solver."""

import tkinter as tk
from tkinter import ttk
import json
from pathlib import Path
import re
import unicodedata
from collections import deque

DATA_DIR = Path(__file__).parent / 'data'

with (DATA_DIR / 'country_aliases.json').open(encoding="utf-8") as f, (DATA_DIR / 'country_borders.json').open(encoding="utf-8") as g:
    COUNTRIES = json.load(f)
    RAW_BORDERS = json.load(g)
    CODE_TO_COUNTRY = RAW_BORDERS['countries']
    ADJACENTS = RAW_BORDERS['adjacency']

class TravleOverlay:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Travle Helper")
        self.root.geometry("320x285")
        self.root.minsize(300, 260)
        self.root.resizable(False, False)
        self.root.attributes("-topmost", True)

        self.keep_visible = tk.BooleanVar(value=True)
        self.start_country = tk.StringVar()
        self.end_country = tk.StringVar()

        frame = ttk.Frame(root, padding=12)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(0, weight=1)

        header = ttk.Frame(frame)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        header.columnconfigure(0, weight=1)
        ttk.Label(header, text="Travle Helper", font=("Segoe UI", 12, "bold")).grid(
            row=0, column=0, sticky="w"
        )
        ttk.Checkbutton(
            header,
            text="Keep visible",
            variable=self.keep_visible,
            command=self._toggle_topmost,
        ).grid(row=0, column=1, sticky="e")

        ttk.Label(frame, text="Start country").grid(row=1, column=0, sticky="w")
        start_entry = ttk.Entry(frame, textvariable=self.start_country)
        start_entry.grid(row=2, column=0, sticky="ew", pady=(3, 8))

        ttk.Label(frame, text="End country").grid(row=3, column=0, sticky="w")
        end_entry = ttk.Entry(frame, textvariable=self.end_country)
        end_entry.grid(row=4, column=0, sticky="ew", pady=(3, 9))

        ttk.Button(frame, text="Find route", command=self._find_route).grid(
            row=5, column=0, sticky="ew"
        )

        ttk.Label(frame, text="Route output").grid(
            row=6, column=0, sticky="w", pady=(10, 3)
        )
        output_frame = ttk.Frame(frame)
        output_frame.grid(row=7, column=0, sticky="nsew")
        output_frame.columnconfigure(0, weight=1)
        output_frame.rowconfigure(0, weight=1)
        self.output = tk.Text(output_frame, height=4, wrap="word", state="disabled")
        self.output.grid(row=0, column=0, sticky="nsew")
        output_scrollbar = ttk.Scrollbar(
            output_frame, orient="vertical", command=self.output.yview
        )
        output_scrollbar.grid(row=0, column=1, sticky="ns")
        self.output.configure(yscrollcommand=output_scrollbar.set)

        start_entry.focus_set()

    def _toggle_topmost(self) -> None:
        self.root.attributes("-topmost", self.keep_visible.get())

    def _find_route(self) -> None:
        start = self.start_country.get().strip()
        end = self.end_country.get().strip()
        if not start or not end:
            message = "Enter a start and end country."
        else:
            try:
                route = _findPathWrapper(start, end)
                if route is None:
                    message = f"No route found from {start} to {end}."
                else:
                    message = " → ".join(route)
                    message += f"\n\n{len(route)} countries · {len(route) - 1} border crossings"
            except ValueError as error:
                message = str(error)
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", message)
        self.output.configure(state="disabled")

def _normalize_country_name(value):
    value = unicodedata.normalize("NFKD", value)
    value = "".join(char for char in value if not unicodedata.combining(char))
    value = value.lower().replace("&", " and ")
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return " ".join(value.split())

def _convertToCountryCode(country_input):
    normalized_input = _normalize_country_name(country_input)
    for country in COUNTRIES:

        candidates = [country["iso3"], country["iso2"], country["name"], country["m49"], *country["aliases"]]

        if normalized_input in {_normalize_country_name(candidate) for candidate in candidates}:
            return country["iso3"]
        
    return None

def find_shortest_path(adjacency, start, end):
    """Returns the shortest path between two countries as ISO3 codes. None if not possible."""
    if start not in adjacency or end not in adjacency:
        return None

    if start == end:
        return [start]

    queue = deque([start])
    previous = {start: None} #marks visited countries
    while queue:
        country = queue.popleft()

        for neighbor in adjacency[country]:
            if neighbor in previous: continue

            previous[neighbor] = country

            if neighbor == end:
                path = []
                current = end
                while current is not None:
                    path.append(current)
                    current = previous[current]
                return list(reversed(path))
            queue.append(neighbor)
    return None
    
def _findPathWrapper(start, end):
    startCode = _convertToCountryCode(start)
    endCode = _convertToCountryCode(end)
    if startCode is None:
        raise ValueError(f"Unknown start country: {start}")
    if endCode is None:
        raise ValueError(f"Unknown end country: {end}")
    if startCode not in ADJACENTS:
        raise ValueError(f"{start} is not covered by the border data.")
    if endCode not in ADJACENTS:
        raise ValueError(f"{end} is not covered by the border data.")
    rawPath = find_shortest_path(ADJACENTS, startCode, endCode)
    if rawPath is None:
        return None
    return [CODE_TO_COUNTRY[code] for code in rawPath]
    

def main() -> None:
    root = tk.Tk()
    TravleOverlay(root)
    root.mainloop()


if __name__ == "__main__":
    main()
