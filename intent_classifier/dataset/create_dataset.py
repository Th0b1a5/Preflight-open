import random
import pandas as pd
import json

# 1. Define the Variables (The eD systems vocabulary)
products = [
    "Servery Dell PowerEdge R430", "Notebooky OmniBook", "Mikrokontroléry ESP32", 
    "Stavebnice Prusa MK4", "Palety s kabely CAT6", "Základní desky Asus ROG", 
    "3,5palcové vrtule pro drony", "Apple MacBook Pro M3", "Lenovo ThinkPad T14", 
    "HP ZBook Fury", "monitory Dell UltraSharp", "dokovací stanice HP G5",
    "switche Cisco Catalyst", "UPS záložní zdroje APC", "tonery pro tiskárny HP",
    "herní myši Logitech G Pro", "klávesnice Keychron", "SSD disky Samsung 990 PRO",
    "grafické karty NVIDIA RTX 4090", "VR headsety Meta Quest 3", "tablety iPad Pro",
    "firewally Fortinet", "projektory Epson", "NAS úložiště Synology",
    "bezpečnostní kamery Hikvision", "tiskárny štítků Zebra", "poštovní servery Exchange",
    "přístupové body Ubiquiti", "rackové skříně 42U", "optické kabely OM4", "chytré telefony iPhone 15 Pro"
]
quantities = [
    "50", "100", "500", "tucet", "2 palety", "10", "20", "200", "půl palety", 
    "celý kamion", "3 krabice", "1 kus", "5 kusů", "1000", "plný kontejner", 
    "karton", "pár", "desetitisíce", "dvě desítky", "150", "300"
]
locations = [
    "sklad v Ostravě", "expedice", "doobjednávka", "centrální sklad", 
    "pražská pobočka", "brněnský sklad", "celní sklad", "PPL depo", 
    "externí sklad v Polsku", "překladiště", "pobočka v Bratislavě",
    "v showroomu", "na cestě od dodavatele", "v karanténě", "v reklamaci",
    "vídeňském hubu", "na pobočce v Plzni"
]
tracking_prefixes = ["RR", "CZ-", "DHL_EXP_", "PPL", "ED-", "DPD-", "GLS-", "UPS", "FEDEX-", "ZAS-", "CP-", "TNT-"]

ram = ["8GB RAM", "16GB RAM", "32GB RAM", "64GB RAM", "128GB RAM", "4GB RAM", "256GB RAM"]
display = ["13 palcovým", "14 palcovým", "15 palcovým", "16 palcovým", "17 palcovým", "24 palcovým", "27 palcovým", "32 palcovým", "49 palcovým", "11 palcovým"]
battery = ["10 hodin", "15 hodin", "20 hodin", "24 hodin", "celý den", "8 hodin", "12 hodin", "5 hodin", "dvoudenní"]
device_type = ["noťas", "notebook", "laptop", "pracovní stanici", "tablet", "PC", "počítač", "server", "ultrabook", "macbook", "herní počítač"]

# 2. Define the Templates & Labels [Inventory, Shipping, Account]
templates = [
    # INVENTORY ONLY [1, 0, 0]
    {"text": "Zkontrolujte, jestli máme {qty} {prod} v {loc}.", "labels": [1, 0, 0]},
    {"text": "Jaký je aktuální stav zásob pro {prod}?", "labels": [1, 0, 0]},
    {"text": "Máme toto zařízení ve skladu: {prod}?", "labels": [1, 0, 0]},
    {"text": "Máme {prod} ve skladu v dostatečném množství, potřebuji aspoň {qty}?", "labels": [1, 0, 0]},
    {"text": "Dej mi {device_type} s {ram}, {display} displejem a výdrží baterie na {battery}.", "labels": [1, 0, 0]},
    {"text": "Potřebuji doporučit {device_type}, musí mít aspoň {ram} a {display} displej. Máte to skladem?", "labels": [1, 0, 0]},
    {"text": "Jaký {device_type} s {ram} mi doporučíte pro vývojáře? Potřebujeme jich {qty} z {loc}.", "labels": [1, 0, 0]},
    {"text": "Hledám levný {device_type} pro asistentku, stačí s {display} obrazovkou a {battery} na baterce.", "labels": [1, 0, 0]},
    {"text": "Můžete mi navrhnout {device_type} s velkou výdrží, aspoň {battery}, a {ram}? Máme zájem o {qty}.", "labels": [1, 0, 0]},
    {"text": "Máme ve skladu nějaký {device_type}, co má {ram} a vydrží {battery}?", "labels": [1, 0, 0]},
    {"text": "Je {prod} skladem v {loc}? Chci ihned objednat {qty}.", "labels": [1, 0, 0]},
    {"text": "Doporučte mi {device_type} s {display} displejem. Musí být v {loc} ihned k odběru.", "labels": [1, 0, 0]},
    {"text": "Jaké jsou dodací lhůty pro {qty} {prod} z {loc}?", "labels": [1, 0, 0]},
    {"text": "Máte nějaké doporučení na {device_type} s {ram}? Potřebuji jich {qty} pro nové oddělení logistiky.", "labels": [1, 0, 0]},
    {"text": "Zákazník shání {device_type} s {battery} výdrží a {display} panelem. Co z toho, co máte v {loc}, byste doporučili?", "labels": [1, 0, 0]},
    {"text": "Umíte mi sehnat {device_type} s {ram} v počtu {qty} do konce týdne?", "labels": [1, 0, 0]},
    {"text": "Existuje nějaký {device_type}, co má {ram}, {display} obrazovku a vydrží běžet {battery}? Kolik takových máte v {loc}?", "labels": [1, 0, 0]},
    {"text": "Máte {qty} {prod} někde v {loc}? Potřebuji do pátku vyřídit státní zakázku.", "labels": [1, 0, 0]},
    {"text": "Můžete zkontrolovat fyzické zásoby {prod}? B2B portál říká, že máme {qty}, ale pochybuji o tom.", "labels": [1, 0, 0]},
    {"text": "Jsou {prod} v souladu s RoHS? Náš firemní klient žádá o specifikace pro životní prostředí.", "labels": [1, 0, 0]},
    {"text": "Potřebujeme přesně {qty} {prod}, mohu je rezervovat v {loc} na 24 hodin?", "labels": [1, 0, 0]},
    {"text": "jaké jsou rozměry palety a celková hmotnost pro {qty} {prod}?", "labels": [1, 0, 0]},
    {"text": "Hledám {prod}, je to na doobjednávku nebo máte {qty} v {loc} připraveno k odeslání?", "labels": [1, 0, 0]},
    {"text": "Máme v nabídce nějaký špičkový {device_type} pro grafiky? Ideálně s {display} panelem a {ram}.", "labels": [1, 0, 0]},
    {"text": "Potřebuji vybavit celou učebnu, sháním {qty} ks {device_type} s {battery} výdrží, co máte v {loc} skladem?", "labels": [1, 0, 0]},
    {"text": "Máte skladem aspoň {qty} ks modelu {prod}? Potřebujeme to na projekt pro banku.", "labels": [1, 0, 0]},

    # SHIPPING ONLY [0, 1, 0]
    {"text": "Kde sakra je zásilka {track}{id}?", "labels": [0, 1, 0]},
    {"text": "Už kurýr vyzvedl {track}{id} z {loc}?", "labels": [0, 1, 0]},
    {"text": "Kdy dorazí zásilka {track}{id} z {loc}?", "labels": [0, 1, 0]},
    {"text": "Mám tu klienta, co zuří kvůli zpoždění {track}{id}.", "labels": [0, 1, 0]},
    {"text": "Proč je {track}{id} pořád v {loc}? Mělo to odejít včera.", "labels": [0, 1, 0]},
    {"text": "Je možné přesměrovat balík {track}{id} z {loc} na jinou adresu?", "labels": [0, 1, 0]},
    {"text": "Dopravce u zásilky {track}{id} uvádí, že nedoručil kvůli špatné adrese dodání.", "labels": [0, 1, 0]},
    {"text": "Potřebuji urgovat dopravu u {track}{id}, mělo to tu být už včera.", "labels": [0, 1, 0]},
    {"text": "Můžete zkontrolovat stav balíku {track}{id}? Portál nefunguje.", "labels": [0, 1, 0]},
    {"text": "Dopravce hlásí zpoždění pro {track}{id}, můžete zjistit proč?", "labels": [0, 1, 0]},
    {"text": "Sledujte prosím {track}{id} a dejte mi vědět, jakmile to opustí {loc}.", "labels": [0, 1, 0]},
    {"text": "Sledování {track}{id} uvízlo na 'zpracování v uzlu' už 3 dny. Pomoc.", "labels": [0, 1, 0]},
    {"text": "Řidič odmítl převzít paletu. Říkal, že {track}{id} nebylo v {loc} správně zabaleno.", "labels": [0, 1, 0]},
    {"text": "Kde je kamion pro {track}{id}?! Koncový klient na mě křičí do telefonu.", "labels": [0, 1, 0]},
    {"text": "Naléhavě potřebuji POD (potvrzení o doručení) s podpisem pro {track}{id}.", "labels": [0, 1, 0]},
    {"text": "Už velkoobchodní zásilka {track}{id} opustila {loc}?", "labels": [0, 1, 0]},
    {"text": "Kurýr tvrdí, že {track}{id} bylo doručeno, ale naše nakládací rampa je úplně prázdná.", "labels": [0, 1, 0]},
    {"text": "Změňte prosím doručovací adresu u {track}{id}, náklaďák tam nezacouvá.", "labels": [0, 1, 0]},

    # COMPOUND: INVENTORY + SHIPPING [1, 1, 0]
    {"text": "Pokud se {track}{id} ztratí, máme {qty} {prod} v {loc} jako náhradu?", "labels": [1, 1, 0]},
    {"text": "Pokud se {track}{id} ztratí během přepravy, máte ještě {qty} {prod} v {loc}, které můžeme okamžitě odeslat?", "labels": [1, 1, 0]},
    {"text": "Dostalo se těch {qty} {prod} skutečně do kamionu pro {track}{id}?", "labels": [1, 1, 0]},
    {"text": "Zrušte zásilku {track}{id} a vraťte {qty} {prod} zpět do zásob v {loc}.", "labels": [1, 1, 0]},
    {"text": "Kurýr poškodil paletu ({track}{id}). Jsou v {loc} k dispozici další {prod} pro náhradní odeslání?", "labels": [1, 1, 0]},
    {"text": "Pokud {track}{id} nedorazí zítra, můžete mi rychle doporučit náhradní {device_type} s {ram} a poslat {qty} z {loc}?", "labels": [1, 1, 0]},
    {"text": "Zásilka {track}{id} se zdržela. Máte {qty} {prod} na skladě pro expresní náhradu?", "labels": [1, 1, 0]},
    {"text": "Kde vázne {track}{id}? Pokud to ztratili, pošlete hned další {qty} {prod} z {loc}.", "labels": [1, 1, 0]},
    {"text": "Hledám {device_type} s {display} displejem. Pokud ho máte v {loc}, můžete to hned poslat a dát mi číslo balíku pro sledování {track}{id}?", "labels": [1, 1, 0]},
    {"text": "Zákazník zrušil objednávku {track}{id}. Prosím, vraťte to dopravcem zpět a uvolněte {qty} {prod} zpět na sklad v {loc}.", "labels": [1, 1, 0]},

    # --- [0, 0, 1] ACCOUNT / BILLING / RMA ONLY ---
    {"text": "Náš kreditní limit je vyčerpán. Můžete ho dočasně zvýšit o 50 tisíc EUR pro nadcházející čtvrtletí?", "labels": [0, 0, 1]},
    {"text": "Potřebuji obchodní fakturu v PDF za hromadnou objednávku z minulého měsíce, můj účetní se ptá.", "labels": [0, 0, 1]},
    {"text": "Prosím o zahájení RMA. Z poslední várky bylo několik kusů mrtvých po vybalení (DOA).", "labels": [0, 0, 1]},
    {"text": "Můžete ověřit, zda náš bankovní převod na podmínky NET30 už prošel vaší bankou?", "labels": [0, 0, 1]},
    {"text": "Okamžitě aktualizujte fakturační adresu pro náš firemní účet prodejce.", "labels": [0, 0, 1]},
    {"text": "Pošlete mi výpis z účtu za posledních 90 dní.", "labels": [0, 0, 1]},
    {"text": "Potřebuji stornovat fakturu na těch {qty} kusů.", "labels": [0, 0, 1]},
    {"text": "Zákazník reklamuje {qty} {prod}, jaký je proces RMA?", "labels": [0, 0, 1]},
    {"text": "Pošlete mi opravený daňový doklad k minulé objednávce pro klienta.", "labels": [0, 0, 1]},
    {"text": "Můžete nám prodloužit splatnost faktury o 14 dní?", "labels": [0, 0, 1]},
    {"text": "Chci vytvořit reklamaci na {prod}, došel mechanicky poškozený.", "labels": [0, 0, 1]},
    {"text": "Naše účetní potřebuje výpis všech faktur za {prod} z minulého měsíce.", "labels": [0, 0, 1]},
    {"text": "Kde najdu formulář pro RMA k naší poslední objednávce z {loc}?", "labels": [0, 0, 1]},
    {"text": "Jaký máme aktuální kreditní limit po zaplacení záloh za tento týden?", "labels": [0, 0, 1]},
    {"text": "Pošlete mi dobropis na ten vrácený {device_type}.", "labels": [0, 0, 1]},

    # --- [1, 0, 1] INVENTORY + ACCOUNT ---
    {"text": "Potřebuji proforma fakturu na {qty} {prod}, než budeme moci vystavit objednávku. Jsou dostupné v {loc}?", "labels": [1, 0, 1]},
    {"text": "RMA bylo schváleno. Můžete na náš účet přidělit {qty} náhradních {prod} z {loc} s nulovými náklady?", "labels": [1, 0, 1]},
    {"text": "Máme otevřený dobropis. Mohu ho použít k nákupu {qty} {prod} z {loc}?", "labels": [1, 0, 1]},
    {"text": "Udělejte mi cenovou nabídku na {qty} {prod} s uplatněnou partnerskou slevou úrovně 2. Potřebuji vědět, jestli to může {loc} splnit.", "labels": [1, 0, 1]},
    {"text": "Kolik bude stát {qty} {prod} včetně dopravy na fakturu? Máte je v {loc}?", "labels": [1, 0, 1]},
    {"text": "Prosím o vystavení zálohové faktury na {device_type} s {ram} v počtu {qty}. Jsou ještě volné v {loc}?", "labels": [1, 0, 1]},
    {"text": "Potřebuji nacenit {device_type} s {battery} výdrží. Pokud se domluvíme na splatnosti 30 dní, zarezervujete mi {qty} kusů v {loc}?", "labels": [1, 0, 1]},
    {"text": "Vytvořte mi nabídku na {qty} {prod}. Budeme to kupovat na náš velkoobchodní účet a brát to po paletách z {loc}.", "labels": [1, 0, 1]},
    {"text": "Můžete mi schválit RMA na {prod} a zároveň říct, jestli máte v {loc} ještě {qty} nových kusů?", "labels": [1, 0, 1]},
    {"text": "Stornovali jsme objednávku na straně klienta, dejte mi na účet kredit a ověřte, že těch {qty} {prod} už je zpět v {loc}.", "labels": [1, 0, 1]},

    # --- [0, 1, 1] SHIPPING + ACCOUNT ---
    {"text": "Faktura za {track}{id} obsahuje příplatek za hydraulické čelo, se kterým jsme nesouhlasili. Prosím, opravte vyúčtování.", "labels": [0, 1, 1]},
    {"text": "Můžeme dostat částečnou refundaci? {track}{id} mělo 5 dní zpoždění a stálo nás to penále za SLA.", "labels": [0, 1, 1]},
    {"text": "Potřebuji přidat sledovací číslo {track}{id} na konečnou obchodní fakturu pro celní odbavení.", "labels": [0, 1, 1]},
    {"text": "Odmítám zaplatit fakturu, dokud nebude {track}{id} skutečně doručeno a zkontrolováno klientem.", "labels": [0, 1, 1]},
    {"text": "Faktura na {track}{id} nesouhlasí s částkou, co jste původně účtovali. Kdy se to vůbec doručí?", "labels": [0, 1, 1]},
    {"text": "Dopravce zásilku {track}{id} poškodil. Máme vám fakturu normálně uhradit nebo počkat na dobropis z reklamace?", "labels": [0, 1, 1]},
    {"text": "Pokud {track}{id} už vyrazilo z {loc}, vystavte mi k tomu ostrou fakturu s dnešním datem.", "labels": [0, 1, 1]},
    {"text": "Prosím o dobropis za zpožděné doručení {track}{id}. Dopravce porušil naše dohodnuté SLA.", "labels": [0, 1, 1]},

    # --- [1, 1, 1] INVENTORY + SHIPPING + ACCOUNT ---
    {"text": "Objednávka {track}{id} je katastrofa. Pokud je ztracená, zkontrolujte, jestli má {loc} {qty} {prod} k okamžitému odeslání, a uplatněte dobropis z naší poslední RMA na její pokrytí.", "labels": [1, 1, 1]},
    {"text": "Potřebuji fakturu k {track}{id}. Pokud to ještě nebylo odesláno, zrušte to, vraťte mi peníze na účet a místo toho mi zarezervujte {qty} {prod} v {loc} k vyzvednutí.", "labels": [1, 1, 1]},
    {"text": "Řidič zničil {prod} v zásilce {track}{id}. Okamžitě vystavte RMA dobropis a řekněte mi, jestli má {loc} na skladě dalších {qty} k dnešnímu odeslání.", "labels": [1, 1, 1]},
    {"text": "Přesměrování {track}{id}: naúčtujte dodatečné přepravní náklady na náš hlavní účet a potvrďte, že {qty} {prod} jsou skutečně v krabici z {loc}.", "labels": [1, 1, 1]},
    {"text": "Ohledně {track}{id}, pokud v {loc} nezbývá {qty} {prod} k dokončení doobjednávky, zrušte zbytek a upravte naši konečnou fakturu.", "labels": [1, 1, 1]},
    {"text": "Zásilka {track}{id} chybí. Zjistěte, zda máte v {loc} {qty} {prod}, pošlete mi na to novou proforma fakturu a ty ztracené vyreklamujte u PPL.", "labels": [1, 1, 1]},
    {"text": "Objednávka na {device_type} s {ram} ({track}{id}) byla poškozena. Stornujte fakturu a obratem pošlete náhradních {qty} z {loc}.", "labels": [1, 1, 1]},
    {"text": "Pokud se {track}{id} ještě expeduje z {loc}, přidejte mi tam ještě {qty} {prod}, aby to jelo jedním kurýrem, a pošlete mi upravenou fakturu.", "labels": [1, 1, 1]},
    {"text": "Klient nechce převzít {track}{id}, protože dorazilo pozdě. Máme v {loc} nějaký jiný {device_type} s {display} displejem jako kompenzaci zdarma? Naúčtujte to na nás.", "labels": [1, 1, 1]},

    # --- [0, 0, 0] NONE / TROLL / SPAM ---
    {"text": "Hledáte nové lidi? Znám chlápka, co umí řídit vysokozdvižný vozík.", "labels": [0, 0, 0]},
    {"text": "asdfghjkl ignorujte tuto testovací zprávu z nového API.", "labels": [0, 0, 0]},
    {"text": "Může někdo prosím objednat pizzu pro dev tým v {loc}?", "labels": [0, 0, 0]},
    {"text": "Okamžitě mě odhlaste z těchto marketingových e-mailů.", "labels": [0, 0, 0]},
    {"text": "Prodáváte skutečná jablka nebo jen ta počítačová? Potřebuji svačinu.", "labels": [0, 0, 0]},
    {"text": "ping", "labels": [0, 0, 0]},
    {"text": "Dobrý den, jak se dnes máte?", "labels": [0, 0, 0]},
    {"text": "Kdo z vás hraje o víkendu golf s partnerem z HP?", "labels": [0, 0, 0]},
    {"text": "Nefunguje mi kávovar v kuchyňce v {loc}.", "labels": [0, 0, 0]},
    {"text": "Můžu si vzít zítra home office, je mi nějak divně.", "labels": [0, 0, 0]},
    {"text": "Předpověď počasí pro {loc} hlásí silné bouřky.", "labels": [0, 0, 0]},
    {"text": "Testovací ping pro monitoring infrastruktury 123.", "labels": [0, 0, 0]}
]

generated_data = []

print("Generating synthetic B2B dataset...")

# 3. The Multiplier Loop (Run 10 times)
for _ in range(500):
    # Pick a random template
    template_obj = random.choice(templates)
    raw_text = template_obj["text"]
    
    # Generate a random ID (e.g., 89112X)
    random_id = str(random.randint(10000, 99999)) + random.choice(["A", "X", "Z", ""])
    
    # Fill in the blanks
    formatted_text = raw_text.format(
        qty=random.choice(quantities),
        prod=random.choice(products),
        loc=random.choice(locations),
        track=random.choice(tracking_prefixes),
        id=random_id,
        ram=random.choice(ram),
        display=random.choice(display),
        battery=random.choice(battery),
        device_type=random.choice(device_type)
    )
    
    # Save the row
    generated_data.append({
        "text": formatted_text,
        "inventory": template_obj["labels"][0],
        "shipping": template_obj["labels"][1],
        "account": template_obj["labels"][2]
    })

# 4. Export to CSV
df = pd.DataFrame(generated_data)
df.to_json("dataset/dataset.json", indent=4, orient='records')
print(f"Success! Generated {len(df)} rows.")
