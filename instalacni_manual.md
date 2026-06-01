# Instalační manuál: Analýza sentimentu recenzí ČSFD pomocí Perceptronu

Tento manuál popisuje krok za krokem, jak připravit vývojové prostředí na operačním systému **Ubuntu 24.04** pro realizaci korespondenčního úkolu zaměřeného na web scraping a implementaci algoritmu perceptronu.

## 1. Systémové požadavky

Předpokládá se použití systému Ubuntu 24.04, který již ve výchozím stavu obsahuje Python 3. Dále bude nutné doinstalovat správce balíčků `pip` a nástroj pro tvorbu virtuálních prostředí.

Otevřete terminál a aktualizujte seznam balíčků:
```bash
sudo apt update
sudo apt upgrade -y
```

Nainstalujte potřebné systémové balíčky pro Python:
```bash
sudo apt install -y python3-pip python3-venv
```

## 2. Založení projektu a virtuálního prostředí

Je silně doporučeno používat pro každý Python projekt vlastní virtuální prostředí. Tím předejdete konfliktům verzí jednotlivých knihoven s dalšími projekty v systému.

Vytvořte složku pro váš projekt a přejděte do ní:
```bash
mkdir csfd_perceptron
cd csfd_perceptron
```

apt install python3.12-venv

Vytvořte virtuální prostředí (např. s názvem `.venv`):
```bash
python3 -m venv .venv
```

Aktivujte virtuální prostředí:
```bash
source .venv/bin/activate
```
*(Poznámka: Po aktivaci byste měli vidět `(.venv)` na začátku vašeho příkazového řádku. Pokud budete v budoucnu chtít na projektu pracovat, nezapomeňte prostředí vždy nejprve aktivovat výše uvedeným příkazem.)*

## 3. Instalace požadovaných Python knihoven

V rámci úkolu budeme potřebovat knihovny pro stahování stránek, parsování HTML a vektorizaci textu do modelu Bag of Words.

Ujistěte se, že máte aktivované virtuální prostředí, a nainstalujte tyto knihovny pomocí `pip`:
```bash
pip install requests beautifulsoup4 scikit-learn
```

**K čemu jednotlivé knihovny slouží:**
* `requests` - Zajišťuje odesílání HTTP požadavků na server ČSFD. Umožní nám mimo jiné nastavit vlastní hlavičku `User-Agent`, abychom simulovali skutečný prohlížeč.
* `beautifulsoup4` - Slouží k procházení a extrakci konkrétních prvků (odkazů, textů recenzí, hodnocení) ze staženého HTML kódu.
* `scikit-learn` - Obsahuje třídu `CountVectorizer` pro převod stažených textů recenzí na tzv. Bag of Words (čísla, která se stanou vstupy pro perceptron).

## 4. Doporučená struktura projektu

Pro přehlednost doporučujeme rozdělit kód do více souborů. V adresáři projektu (`csfd_perceptron`) si můžete připravit následující strukturu:

```bash
csfd_perceptron/
├── .venv/                  # Vaše virtuální prostředí (vygenerováno automaticky)
├── data/                   # Složka pro ukládání stažených recenzí (např. ve formátu JSON)
├── scraper.py              # Skript pro stahování dat z ČSFD a jejich uložení na disk
├── perceptron.py           # Vlastní implementace třídy Perceptron podle teorie (od nuly)
├── main.py                 # Hlavní skript (načtení lokálních dat, vektorizace, trénování)
└── instalacni_manual.md    # Tento manuál
```

Složku pro data můžete vytvořit příkazem:
```bash
mkdir data
```
A prázdné Python skripty:
```bash
touch scraper.py perceptron.py main.py
```

## 5. Ověření instalace

Pro ověření, že všechny knihovny byly správně nainstalovány, spusťte interaktivní Python konzoli:
```bash
python
```
A zkuste knihovny naimportovat:
```python
import requests
import bs4
import sklearn

print(requests.__version__)
print(bs4.__version__)
print(sklearn.__version__)
exit()
```
Pokud příkazy proběhnou bez chybových hlášení a vypíší verze knihoven, je vaše prostředí úspěšně připraveno!

## 6. Upozornění a osvědčené postupy z praxe

1. **Anti-bot ochrana ČSFD:** Při psaní kódu do `scraper.py` nezapomeňte na import vestavěné knihovny `time` a využití `time.sleep()` (např. prodleva 1-3 sekundy) mezi požadavky. V opačném případě riskujete dočasné zablokování IP adresy serveru.
2. **User-Agent hlavička:** Příklad nastavení pro knihovnu `requests`:
   ```python
   headers = {
       'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
   }
   response = requests.get(url, headers=headers)
   ```
3. **Cachování dat:** Stáhněte si recenze pouze jednou, uložte je do `data/recenze.json` a samotný perceptron vkládejte a trénujte výhradně nad těmito lokálními daty. Nezatěžujte server ČSFD při každém spuštění adaptačního algoritmu.
4. **Implementace Perceptronu:** Podle zadání smíte `scikit-learn` použít POUZE pro převod textu (`CountVectorizer`). Třídu pro Perceptron musíte napsat celou sami.
