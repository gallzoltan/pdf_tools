
import pypdf
import re
import sys
import csv
import argparse

def normalize_text(text):
    """Kicseréli a nem törhető szóközöket normál szóközökre."""
    return text.replace('\xa0', ' ')

def extract_table(pdf_path, marker, support_purpose, output_stream):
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
        
        text = normalize_text(text)
        
        if not table_started and marker in text:
            table_started = True
            text = text.split(marker, 1)[1]

        if table_started:
            full_text += text + "\n"

    writer = csv.writer(output_stream)
    writer.writerow(["Sorszám", "Önkormányzat", "Támogatás összege", "Támogatás célja"])    

    is_table_row = re.compile(r"^\s*\d+\s+[A-ZÁÉÍÓÖŐÚÜŰ]")
    lines = full_text.split('\n')

    for line in lines:
        line = line.strip()
        if is_table_row.match(line):
            parts = line.split()
            if len(parts) >= 2:
                index = parts[0]
                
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
    parser = argparse.ArgumentParser(description="Táblázat kinyerése PDF-ből CSV formátumba.")
    parser.add_argument("pdf_path", help="A bemeneti PDF fájl elérési útja.")
    parser.add_argument(
        "--marker",
        default="1. melléklet az 1595/2025. (XII. 31.) Korm. határozathoz",
        help="A táblázat kezdetét jelző szövegrész."
    )
    parser.add_argument(
        "--cel",
        default="a) alapinfrastruktúra fenntartása, illetve fejlesztése b) közszolgáltatások nyújtása c) településüzemeltetés",
        help="A 'Támogatás célja' oszlopba írandó szöveg."
    )
    parser.add_argument(
        "--output",
        help="A kimeneti CSV fájl elérési útja. Ha nincs megadva, a kimenet a szabványos kimenetre íródik."
    )
    
    args = parser.parse_args()

    output_stream = sys.stdout
    if args.output:
        try:
            output_stream = open(args.output, 'w', newline='', encoding='utf-8')
        except IOError as e:
            print(f"Hiba a kimeneti fájl megnyitása közben: {e}", file=sys.stderr)
            sys.exit(1)
            
    try:
        extract_table(args.pdf_path, args.marker, args.cel, output_stream)
    finally:
        if args.output:
            output_stream.close()
