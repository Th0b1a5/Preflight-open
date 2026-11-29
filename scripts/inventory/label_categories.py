import json
import openai # Works with standard OpenAI, DeepSeek, or local Ollama (http://localhost:11434/v1)

# Configure your provider (OpenAI, Groq, or local Ollama)
client = openai.OpenAI(
    api_key="xxx",  # Lokální servery klíč často ignorují, ale SDK ho vyžaduje
    base_url="https://api.deepseek.com"  # Zde zadejte adresu vašeho custom serveru
)
categories = [
  "Příslušenství k Mobilům a Tabletům",
  "Spotřební materiál k periferiím",
  "Hry pro herní konzole",
  "Ostatní příslušenství k serverům",
  "Kabely a redukce (kromě LAN)",
  "Spotřební materiál a příslušenství",
  "Notebooky a Ultrabooky",
  "Záložní zdroje, EPS a příslušenství",
  "Strukturovaná kabeláž",
  "Příslušenství k fotoaparátům",
  "Monitory",
  "Switche",
  "Nositelná elektronika",
  "Pevné disky",
  "Příslušenství k notebookům a ultrabookům",
  "Příslušenství k aktivním síťovým prvkům",
  "Wi-Fi aktivní prvky",
  "Myši",
  "Paměti RAM",
  "Elektronika pro domácnost",
  "Tašky pro notebooky a ultrabooky",
  "Sluchátka",
  "Chladiče",
  "Pevné disky k serverům",
  "Hračky",
  "Datové rozvaděče",
  "Počítačové skříně",
  "Základní desky",
  "Kamery",
  "Příslušenství k rozvaděčům",
  "PC sestavy",
  "Herní příslušenství",
  "USB Flash Disky",
  "Příslušenství k tiskárnám",
  "Zdroje",
  "Paměťové karty",
  "Klávesnice",
  "Tisková média",
  "Grafický",
  "Multifunkce",
  "IO karty/zařízení, huby a čtečky",
  "Příslušenství k projektorům",
  "Mobilní telefony",
  "Světla a svítilny",
  "Příslušenství ke kamerám",
  "Komunikace",
  "Příslušenství k televizím",
  "Zálohovací",
  "Zálohovací systémy",
  "Wi-Fi příslušenství",
  "Digitální fotoaparáty",
  "Komerční panely",
  "Tiskárny",
  "Tiskárny čárových kódů a etiket",
  "Projektory",
  "Příslušenství k monitorům",
  "Nálepky a RFID",
  "Příslušenství k multifunkcím",
  "Kancelářský",
  "Baterie",
  "Optická kabeláž",
  "Grafické karty",
  "Ruční čtečky kódů",
  "All-in-One",
  "Datové terminály",
  "Multikoptéry",
  "Reproduktory",
  "Kalkulátory",
  "Děrovačky a sešívačky",
  "Tablety",
  "TTR pásky",
  "IP telefonie",
  "Skartovače",
  "Dokovací stanice",
  "Příslušenství k Rackovým skříním",
  "OS - serverové",
  "Zabezpečení",
  "Podložky pod myš",
  "Sety klávesnice + myš",
  "Příslušenství k zálohovacím systémům",
  "Servery",
  "Chytré osvětlení",
  "RAM k serverům",
  "Příslušenství ke skříním",
  "Robotické vysavače",
  "CPU k serverům",
  "RouterBOARD",
  "Plánovací tabule a nástěnky",
  "Ruční nářadí",
  "Digitální kamery",
  "Elektrocentrály",
  "SFP Moduly",
  "Ergonomie",
  "Příslušenství k PC",
  "Laminovací fólie a kapsy",
  "Procesory",
  "Skenery",
  "PDU, ATS, KVM switche",
  "Televize",
  "Bezdrátové reproduktory",
  "Média",
  "Dotykové monitory",
  "Příslušenství pro pevné disky",
  "Mikrofony",
  "Řadiče RAID / non-RAID",
  "Meteostanice a teploměry",
  "WEB kamery",
  "Budíky a hodiny",
  "Síťové karty pro servery",
  "Routery a firewally",
  "Síťové karty",
  "Pokladní tiskárny",
  "Řezačky papíru",
  "Fixní čtečky kódů",
  "Detektory",
  "Příslušenství k Navigacím",
  "Spotřební materiál k 3D tiskárnám",
  "Kuchyňské náčiní",
  "Média Utrium",
  "Náhradní hlavice",
  "Světelné zdroje",
  "Příslušenství k el. nářadí",
  "Příslušenství ke skenerům",
  "Pokladní zásuvky",
  "Optické mechaniky",
  "Příslušenství k hudebním přehrávačům",
  "Vzdálená správa",
  "Dalekohledy",
  "Stolní telefony",
  "Elektrické zubní kartáčky",
  "Konvertory",
  "Ostatní",
  "Identifikace",
  "Zálohovací mechaniky",
  "OS - desktopové",
  "Tyčové vysavače",
  "Wi-Fi antény",
  "Kávovary a presovače",
  "Výrobky pro hraní a zábavu",
  "Nabíječky autobaterií",
  "Navigace",
  "Příslušenství k VoIP telefonům",
  "Virtualizace",
  "Čtečky/Zapisovačky karet a čipů",
  "Elektronické čtečky",
  "Audio systémy",
  "Laminátory",
  "Příslušenství k PDU, ATS, KVM switchům",
  "Příslušenství ke grilům a udírnám",
  "Rozšířená záruka pro HP Poly",
  "Virtuální realita",
  "Digitální fotorámečky",
  "Příslušenství ke kávovarům",
  "Vysílačky",
  "Rychlovarné konvice",
  "Topinkovače a sendvičovače",
  "Pokladny",
  "Ostatní spotřební elektronika",
  "Péče o pleť",
  "Přepěťové ochrany",
  "Cyklodoplňky",
  "Zvukové karty",
  "Modemy",
  "Počítačky mincí/bankovek",
  "Fritézy",
  "Herní konzole",
  "Měřící přístroje",
  "Hotelové televize",
  "Příslušenství k řadičům",
  "Video přehrávače a rekordéry",
  "Zákaznické displeje",
  "Péče o tělo",
  "Elektrické grily",
  "Průmyslové vysavače",
  "Příprava nápojů",
  "Alkohotestery",
  "Elektrická topidla",
  "Příjem digitálního vysílání",
  "Světla",
  "TV tunery, Střihové karty",
  "Zdraví",
  "3D tiskárny",
  "ADSL, xDSL",
  "Klimatizace a ventilátory",
  "Ledničky",
  "Ruční vysavače",
  "Ostatní elektrické nářadí",
  "Sety nářadí",
  "Škola a volný čas",
  "Grilování a party",
  "Kompresory a Svářečky",
  "Kuchyňské váhy",
  "Příslušenství k záložním zdrojům",
  "Vysavače",
  "Úklid",
  "Autorádia",
  "Garáž",
  "Klasické vysavače",
  "Láhve a kelímky",
  "Mlýnky na kávu",
  "Napájení",
  "Ostatní originální přísl. k NTB",
  "Pračky",
  "Příslušenství k zálohovacím mechanikám",
  "Příslušenství ke kopírkám",
  "Vysokotlaké čističe",
  "Batohy",
  "Brašny a pouzdra",
  "Faxy",
  "Grafické tablety",
  "Interaktivní tabule",
  "Mlýnky a kráječe",
  "Napěnovače mléka",
  "Péče o dítě",
  "Příslušenství - originál Apple",
  "Topení",
  "Čerpadla a vodárny"
]

def chunk_list(data: list, size: int):
    """Yield successive n-sized chunks from data."""
    for i in range(0, len(data), size):
        yield data[i:i + size]

# 200 categories split into chunks of 20 -> 10 small, rock-solid requests
CHUNK_SIZE = 10
enriched_results = {}

for idx, batch in enumerate(chunk_list(categories, CHUNK_SIZE)):
    print(f"Processing batch {idx + 1}/{(len(categories) // CHUNK_SIZE) + 1}...")
    
    prompt = f"""
    For each Czech e-commerce category below, generate an exhaustive, single flat comma-separated string of search keywords designed for vector embeddings.

    INJECT ALL OF THE FOLLOWING:
    1. Common Czech synonyms, slang, colloquial names, and short abbreviations (e.g., Notebooky -> ntb, notas, lapik; Základní desky -> mobo, deska; Mobilní telefony -> mobil, fotomobil).
    2. Major flagship model series and iconic product lines in this category (e.g., Galaxy S, Galaxy A, Galaxy Z, iPhone, Pro Max, Ultra, MacBook Air/Pro, ThinkPad, Legion, ROG, RTX, Ryzen, iPad).
    3. Leading brand names associated with the category.
    4. Common English terms and tech buzzwords used by Czech shoppers (e.g., smartphone, gaming laptop, smartwatch).
    5. Exact structural nouns defining what the item physically IS:
    - For complete devices: include terms like "celý přístroj, zažízení, telefon, notebook".
    - For accessories/parts: include terms like "příslušenství, kryt, obal, tvrzené sklo, fólie, náhradní díl, pouzdro".

    CRITICAL RULES:
    - DO NOT include any labels, prefixes, or headers (e.g., NEVER write "Slang:", "Top značky:", "Série:").
    - DO NOT use semicolons, line breaks, or bullet points.
    - The output string MUST be only raw keywords separated by commas.
    - Be exhaustive — including specific series names (like Galaxy S or ThinkPad) is essential to prevent search collisions.

    Return ONLY a valid JSON object mapping: category name -> enriched keyword string.

    Categories:
    {json.dumps(batch, ensure_ascii=False)}

    Format example:
    {{
    "Mobilní telefony": "mobilní telefony, mobil, chytrý telefon, smartphone, fotomobil, Apple iPhone, iPhone Pro, iPhone Pro Max, Samsung Galaxy, Galaxy S, Galaxy S24, Galaxy S25, S25 Ultra, Galaxy Z Fold, Galaxy Z Flip, Xiaomi, Redmi, Poco, Google Pixel, OnePlus, 5G mobil, android mobil, iOS telefon, celý telefon",
    "Příslušenství k Mobilům a Tabletům": "příslušenství pro mobily, obal na mobil, kryt na telefon, ochranné tvrzené sklo, sklíčko, fólie na displej, pouzdro, knížkové pouzdro, MagSafe nabíječka, datový kabel, USB-C kabel, držák do auta, Spigen, PanzerGlass, Epico, Fixed, 3mk, doplňky k telefonu"
    }}
    """
    
    try:
        print("Sending to LLM")
        response = client.chat.completions.create(
            # Make sure this matches the exact model name loaded in your vLLM instance
            model="deepseek-flash", 
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1, 
            # Forces vLLM to output valid JSON
            response_format={"type": "json_object"} 
        )
        print("Recived")
        print(response.choices[0].message.content)
        batch_data = json.loads(response.choices[0].message.content)
        enriched_results.update(batch_data)
        
    except json.JSONDecodeError:
        print(f"Failed to parse JSON for batch {idx + 1}. Skipping.")
    except Exception as e:
        print(f"API error on batch {idx + 1}: {e}")

# 3. SAVE IT TO DISK
with open("methods/embedding/inventory/inventory/enriched_categories.json", "w", encoding="utf-8") as f:
    json.dump(enriched_results, f, ensure_ascii=False, indent=4)

print(f"Done! Successfully enriched {len(enriched_results)} categories.")