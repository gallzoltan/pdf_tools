
import pypdf
import re
import sys
import csv
import argparse

def normalize_text(text):
    """Kicseréli a nem törhető szóközöket normál szóközökre."""
    return text.replace('\xa0', ' ')

def _parse_row(line):
    """
    Feldolgoz egy sort, és visszaadja az indexet, önkormányzatot és összeget.
    Visszatérési érték: (index, municipality, amount) tuple vagy None hiba esetén.
    """
    parts = line.strip().split()
    if len(parts) < 2:
        return None

    # Az index az első elem, a végén lévő pontot eltávolítjuk.
    index = parts[0].replace('.', '')
    if not index.isdigit():
        return None

    # Visszafelé haladva megkeressük az összeg részeit.
    amount_start_index = 0
    for i in range(len(parts) - 1, 0, -1):
        if not parts[i].isdigit():
            amount_start_index = i + 1
            break
    
    # Ha nem találtunk számjegyeket a sor végén, vagy csak az index volt az, akkor a sor érvénytelen.
    if amount_start_index == 0 or amount_start_index >= len(parts):
        return None

    municipality = " ".join(parts[1:amount_start_index])
    amount = "".join(parts[amount_start_index:])

    if not municipality or not amount.isdigit():
        return None

    return index, municipality, amount

def parse_row(line, table_cols):
    """
    Feldolgoz egy sort, és visszaadja az oszlopok szerint felbontott adatokat.
    
    Args:
        line (str): A feldolgozandó sor szövege.
        table_cols (list): A táblázat oszlopainak listája. 
            Az "Index" és az "Amount" oszlopok kötelezőek.
            Példák:
            - ["Index", "Municipality", "Amount"]
            - ["Index", "Other_1", "Other_2", "Amount", "Other_3"]
            - ["Index", "Other_1", "Amount", "Other_2", "Other_3"]
    
    Returns:
        dict vagy None: Dictionary az oszlopnevekkel és értékekkel, vagy None hiba esetén.
            Pl: {"Index": "1", "Municipality": "Budapest", "Amount": "1000000"}
    """
    
    # Ellenőrizzük, hogy vannak-e kötelező oszlopok
    if "Index" not in table_cols or "Amount" not in table_cols:
        raise ValueError("A 'table_cols' paraméternek tartalmaznia kell az 'Index' és az 'Amount' oszlopokat.")
    
    parts = line.strip().split()
    if len(parts) < 2:
        return None

    # 1. Az Index feldolgozása (első elem)
    index = parts[0].replace('.', '')
    if not index.isdigit():
        return None

    # 2. Az Amount feldolgozása (visszafelé haladva keressük meg)
    amount_start_index = 0
    for i in range(len(parts) - 1, 0, -1):
        if not parts[i].isdigit():
            amount_start_index = i + 1
            break
    
    # Ha nem találtunk számjegyeket a sor végén, vagy csak az index volt az, akkor a sor érvénytelen
    if amount_start_index == 0 or amount_start_index >= len(parts):
        return None

    amount = "".join(parts[amount_start_index:])
    if not amount.isdigit():
        return None

    # 3. A középső rész feldolgozása (az Index és Amount közötti szöveg)
    middle_parts = parts[1:amount_start_index]
    if not middle_parts:
        return None
    
    # 4. Eredmény összeállítása a table_cols alapján
    result = {}
    
    # Az Index és Amount pozícióinak meghatározása a table_cols-ban
    index_pos = table_cols.index("Index")
    amount_pos = table_cols.index("Amount")
    
    # Oszlopok feltöltése
    result[table_cols[index_pos]] = index
    result[table_cols[amount_pos]] = amount
    
    # A középső oszlopok feltöltése
    # Az Index és Amount között lévő oszlopokat a középső szöveg alkotja
    middle_cols = [col for i, col in enumerate(table_cols) 
                   if i != index_pos and i != amount_pos]
    
    if len(middle_cols) == 1:
        # Ha csak egy középső oszlop van, az egész középső szöveget oda tesszük
        result[middle_cols[0]] = " ".join(middle_parts)
    else:
        # Több középső oszlop esetén az első oszlopba kerül az összes szöveg,
        # a többi üres marad (nincs elég információ a pontos felosztáshoz)
        for i, col in enumerate(middle_cols):
            if i == 0:
                result[col] = " ".join(middle_parts)
            else:
                result[col] = ""
    
    return result

def extract_table(pdf_path, marker, table_cols, output_stream):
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
    writer.writerow(table_cols)    

    is_table_row = re.compile(r"^\s*\d+\s+[A-ZÁÉÍÓÖŐÚÜŰ]")
    lines = full_text.split('\n')
    line_number = 0

    for line in lines:
        line_number += 1
        line = line.strip()
        if is_table_row.match(line):
            parsed_data = parse_row(line, table_cols)
            if parsed_data:
                row_values = [parsed_data.get(col, "") for col in table_cols]
                writer.writerow(row_values)
            else:
                print(f"Figyelmeztetés: A(z) {line_number}. sor feldolgozása sikertelen: '{line}'", file=sys.stderr)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Táblázat kinyerése PDF-ből CSV formátumba.")
    parser.add_argument("pdf_path", help="A bemeneti PDF fájl elérési útja.")
    parser.add_argument(
        "--marker",
        default="1. melléklet az 1595/2025. (XII. 31.) Korm. határozathoz",
        help="A táblázat kezdetét jelző szövegrész."
    )
    parser.add_argument(
        "--tablecols",
        default="Index,Municipality,Amount",
        help="A táblázat oszlopainak listája vesszővel elválasztva."
    )
    # parser.add_argument(
    #     "--cel",
    #     default="a) alapinfrastruktúra fenntartása, illetve fejlesztése b) közszolgáltatások nyújtása c) településüzemeltetés",
    #     help="A 'Támogatás célja' oszlopba írandó szöveg."
    # )
    parser.add_argument(
        "--output",
        help="A kimeneti CSV fájl elérési útja. Ha nincs megadva, a kimenet a szabványos kimenetre íródik."
    )
    
    args = parser.parse_args()
    table_cols = args.tablecols.split(',')

    output_stream = sys.stdout
    if args.output:
        try:
            output_stream = open(args.output, 'w', newline='', encoding='utf-8')
        except IOError as e:
            print(f"Hiba a kimeneti fájl megnyitása közben: {e}", file=sys.stderr)
            sys.exit(1)
            
    try:
        extract_table(args.pdf_path, args.marker, table_cols, output_stream)
    finally:
        if args.output:
            output_stream.close()
