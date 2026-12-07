import time
import re
import requests
import xml.etree.ElementTree as ET
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox, simpledialog
import threading

BLAST_URL = "https://blast.ncbi.nlm.nih.gov/Blast.cgi"
EUTILS_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
HEADERS = {"User-Agent": "PythonBlastClient/1.0 (+https://example.org/contact)"}  # polite UA


def read_sequence_input():
    """Ask user for a sequence or a path to a FASTA file. Returns a sequence string."""
    inp = input("Enter DNA sequence OR path to a FASTA file (leave blank to cancel): ").strip()
    if not inp:
        raise SystemExit("No sequence provided. Exiting.")

    p = Path(inp)
    if p.exists():
        # attempt to read fasta: ignore header lines starting with '>'
        txt = p.read_text()
        seq = "".join(line.strip() for line in txt.splitlines() if not line.startswith(">"))
        if not seq:
            raise ValueError("FASTA file contains no sequence.")
        return seq
    else:
        # assume raw sequence was entered
        seq = "".join(inp.split())  # remove whitespace/newlines
        if not re.fullmatch(r"[ACGTUacgtuNn\-]+", seq):
            # still allow ambiguous bases but warn
            print("Warning: sequence contains characters outside A/C/G/T/U/N/-; proceeding anyway.")
        return seq


def submit_blast_query(sequence: str):
    params = {
        "CMD": "Put",
        "PROGRAM": "blastn",
        "DATABASE": "nt",                 # or refseq_genomic if you prefer
        "QUERY": sequence,
        "ENTREZ_QUERY": "txid9606[ORGN]",  # HUMAN ONLY
        "HITLIST_SIZE": "20",             # TOP 20
        "FORMAT_TYPE": "XML"
    }
    r = requests.post(BLAST_URL, data=params, headers=HEADERS, timeout=30)
    r.raise_for_status()
    text = r.text

    # Try multiple RID extraction strategies
    rid = None
    # format: RID = XXXX
    m = re.search(r"RID\s*=\s*([A-Z0-9]+)", text)
    if m:
        rid = m.group(1).strip()
    else:
        # sometimes returned as <RID> in XML/text
        m2 = re.search(r"<RID>([A-Z0-9]+)</RID>", text)
        if m2:
            rid = m2.group(1).strip()

    if not rid:
        raise Exception("Could not parse RID from BLAST submission:\n" + text[:1000])

    print(f"BLAST submitted. RID: {rid}")
    return rid


def poll_blast_result(rid: str, delay: int = 70, timeout_minutes: int = 20):
    """Poll NCBI until results are truly ready. Checks occur every 70 seconds."""
    deadline = time.time() + timeout_minutes * 60
    print("Polling BLAST status...")

    while True:
        if time.time() > deadline:
            raise TimeoutError(f"Polling timed out after {timeout_minutes} minutes.")

        # First check the status
        params = {"CMD": "Get", "RID": rid, "FORMAT_OBJECT": "SearchInfo"}
        r = requests.get(BLAST_URL, params=params, headers=HEADERS, timeout=30)
        text = r.text

        # Parse status
        m = re.search(r"Status\s*=\s*([A-Za-z]+)", text)

        if m is None:
            raise ValueError(
                "NCBI returned a response without a BLAST status:\n"
                + text[:300]
            )

        status = m.group(1).upper()
        print(f"Status: {status}")

        if status == "FAILED":
            raise Exception("BLAST job FAILED on NCBI side.")
        if status == "UNKNOWN":
            raise Exception("BLAST job UNKNOWN / expired RID.")
        
        # If status says READY, try actually downloading the XML results
        if status == "READY":
            print("Server reports READY — verifying that results are actually available...")

            fmt, data = fetch_results_any_format(rid)
            if fmt in ("xml", "text"):
                return data

            print("READY was false—results not generated yet. Continuing polling...")

        if status == "WAITING":
            print(f"Still running... next check in {delay} seconds.\n")
        time.sleep(delay)

def fetch_results_any_format(rid):
    """Fetch BLAST results in XML if possible; fallback to text if XML is not returned."""
    # Try XML first
    xml_params = {"CMD": "Get", "RID": rid, "FORMAT_TYPE": "XML"}
    xml = requests.get(BLAST_URL, params=xml_params, headers=HEADERS, timeout=60).text

    if "<BlastOutput>" in xml:
        print("Received valid XML.")
        return "xml", xml

    print("XML not returned — falling back to plain text format.")

    # Fallback: ask for text output
    txt_params = {"CMD": "Get", "RID": rid, "FORMAT_TYPE": "Text"}
    txt = requests.get(BLAST_URL, params=txt_params, headers=HEADERS, timeout=60).text

    return "text", txt

def parse_hits_from_xml(xml_text: str):
    root = ET.fromstring(xml_text)
    hits = root.findall(".//Hit")
    parsed = []
    for i, hit in enumerate(hits, start=1):
        parsed.append({
            "number": i,
            "hit_id": hit.findtext("Hit_id"),
            "description": hit.findtext("Hit_def"),
            "accession": hit.findtext("Hit_accession")
        })
    return parsed


def fetch_gene_info(accession: str):
    # map accession -> nucleotide UID
    esearch_params = {"db": "nucleotide", "term": accession, "retmode": "xml"}
    r = requests.get(EUTILS_URL + "esearch.fcgi", params=esearch_params, headers=HEADERS, timeout=30)
    r.raise_for_status()
    root = ET.fromstring(r.text)
    id_node = root.find(".//Id")
    if id_node is None:
        return f"No nucleotide UID found for accession {accession}"
    nuc_id = id_node.text

    # Fetch full GenBank record
    efetch_params = {"db": "nucleotide", "id": nuc_id, "rettype": "gb", "retmode": "text"}
    r2 = requests.get(EUTILS_URL + "efetch.fcgi", params=efetch_params, headers=HEADERS, timeout=60)
    r2.raise_for_status()
    text = r2.text

    # Strip ORIGIN section
    if "ORIGIN" in text:
        cleaned = text.split("ORIGIN")[0].rstrip()
        if not cleaned.endswith("//"):
            cleaned += "\n//"
        return cleaned

    return text


def run_human_gene_search(sequence: str):
    rid = submit_blast_query(sequence)
    xml_result = poll_blast_result(rid)
    hits = parse_hits_from_xml(xml_result)

    if not hits:
        print("No hits found in final BLAST output.")
        return

    print("\nTop human hits (max 20):")
    for h in hits:
        print(f"{h['number']}: {h['accession']} — {h['description']}")

    while True:
        try:
            choice = input("\nEnter hit number for detailed gene info (or 'q' to quit): ").strip()
            if choice.lower() in ("q", "quit", "exit"):
                print("Exiting.")
                return
            n = int(choice)
            if not 1 <= n <= len(hits):
                print(f"Please enter a number between 1 and {len(hits)}.")
                continue
            selected = hits[n - 1]
            print(f"\nFetching genbank for accession {selected['accession']}...\n")
            print(fetch_gene_info(selected['accession']))
            return
        except ValueError:
            print("Invalid input — please enter a number or 'q'.")


class BlastGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("NCBI Human Gene Search")
        self.geometry("900x600")

        # Input frame
        input_frame = tk.Frame(self)
        input_frame.pack(pady=10, padx=10, fill="x")

        tk.Label(input_frame, text="Enter DNA sequence or select FASTA file:").pack(anchor="w")

        self.seq_entry = tk.Entry(input_frame, width=80)
        self.seq_entry.pack(side="left", padx=(0,5), expand=True, fill="x")

        tk.Button(input_frame, text="Browse...", command=self.browse_file).pack(side="left")
        tk.Button(input_frame, text="Submit", command=self.submit_sequence).pack(side="left", padx=(5,0))

        # Output frame
        self.output_text = scrolledtext.ScrolledText(self, wrap=tk.WORD)
        self.output_text.pack(padx=10, pady=10, expand=True, fill="both")

    def browse_file(self):
        path = filedialog.askopenfilename(
            filetypes=[
                ("FASTA files", "*.fasta *.fa *.txt"),
                ("All files", "*.*"),
            ]
        )
        if not path:
            return

        try:
            lines = Path(path).read_text().splitlines()

            if sum(line.strip().startswith(">") for line in lines) > 1:
                raise ValueError("Please select a FASTA file containing one sequence.")

            sequence = "".join(
                line.strip()
                for line in lines
                if not line.strip().startswith(">")
            )
            sequence = "".join(sequence.split())

            if not sequence:
                raise ValueError("The file contains no sequence.")

        except (OSError, UnicodeError, ValueError) as e:
            messagebox.showerror("Cannot load sequence", str(e))
            return

        self.seq_entry.delete(0, tk.END)
        self.seq_entry.insert(0, sequence)

    def submit_sequence(self):
        seq = self.seq_entry.get().strip()
        if not seq:
            messagebox.showwarning("No input", "Please enter a sequence or select a FASTA file.")
            return

        # Run BLAST search in a separate thread
        thread = threading.Thread(target=self.run_search_thread, args=(seq,))
        thread.start()

    def run_search_thread(self, seq):
        try:
            # Clear previous output
            self.output_text.delete(1.0, tk.END)

            # Redirect print to GUI
            import builtins
            old_print = builtins.print

            def gui_print(msg):
                self.output_text.insert(tk.END, msg + "\n")
                self.output_text.see(tk.END)

            builtins.print = gui_print

            # Redirect input to a GUI dialog safely on the main thread
            old_input = builtins.input

            def gui_input(prompt=""):
                gui_print(prompt)
                result_container = {"value": None, "cancelled": False}

                def ask():
                    result = simpledialog.askstring("Select Hit", prompt)
                    if result is None:
                        result_container["cancelled"] = True
                    else:
                        result_container["value"] = result

                self.after(0, ask)

                # Wait for the user to respond
                while result_container["value"] is None and not result_container["cancelled"]:
                    time.sleep(0.1)

                if result_container["cancelled"]:
                    raise KeyboardInterrupt("User cancelled input")
                return result_container["value"]

            builtins.input = gui_input

            # Run the main search (your existing function)
            run_human_gene_search(seq)

        except KeyboardInterrupt:
            gui_print("Operation cancelled by user.")
        except Exception as e:
            gui_print(f"Error: {e}")
        finally:
            builtins.print = old_print
            builtins.input = old_input

if __name__ == "__main__":
    app = BlastGUI()
    app.mainloop()