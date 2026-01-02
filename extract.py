
import pypdf
import re
import sys
import csv

def normalize_text(text):
    """Kicseréli a nem törhető szóközöket normál szóközökre."""
    return text.replace('\xa0', ' ')

def extract_table(pdf_path):
    try:
        reader = pypdf.PdfReader(pdf_path)
    except Exception as e:
        print(f"Hiba a PDF olvasása közben: {e}", file=sys.stderr)
        return

    full_text = ""
    table_started = False
    
    for page in reader.pages:
        text = page.extract_text()
        if not text:
            continue
        
        # Normalizálja a whitespace karaktereket
        text = normalize_text(text)
        
        # A táblázat kezdőpontja bármelyik oldalon lehet
        marker = "1. melléklet az 1595/2025. (XII. 31.) Korm. határozathoz"
        if not table_started and marker in text:
            table_started = True
            # A marker előtti szöveget ne dolgozzuk fel ugyanazon az oldalon
            text = text.split(marker, 1)[1]

        if table_started:
            full_text += text + "\n"

    writer = csv.writer(sys.stdout)
    writer.writerow(["Sorszám", "Önkormányzat", "Támogatás összege", "Támogatás célja"])    
    support_purpose = "a) alapinfrastruktúra fenntartása, illetve fejlesztése b) közszolgáltatások nyújtása c) településüzemeltetés"

    # Regex - keressük a sorokat, amelyek számmal kezdődnek, jelezve egy potenciális táblázatsort.
    is_table_row = re.compile(r"^\s*\d+\s+[A-ZÁÉÍÓÖŐÚÜŰ]")
    lines = full_text.split('\n')

    for line in lines:
        line = line.strip()
        if is_table_row.match(line):
            parts = line.split()
            if len(parts) >= 2:
                index = parts[0]
                
                # Megkeressük, hol ér véget az önkormányzat neve és hol kezdődik az összeg
                # az első teljesen numerikus rész keresésével jobbról.
                first_numeric_idx = -1
                for i in range(1, len(parts)):
                    if parts[i].isdigit() and (i + 1 == len(parts) or parts[i+1].isdigit()):
                        first_numeric_idx = i
                        break
                
                if first_numeric_idx != -1:
                    municipality = " ".join(parts[1:first_numeric_idx])
                    amount = "".join(parts[first_numeric_idx:])
                    
                    if index.isdigit() and municipality and amount.isdigit():
                        writer.writerow([index, municipality, amount, support_purpose])

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"Használat: python {sys.argv[0]} <pdf_path>", file=sys.stderr)
        sys.exit(1)
    extract_table(sys.argv[1])
