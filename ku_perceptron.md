Korespondenční úkol:
Vytvořte počítačový program pro realizaci adaptačního algoritmu perceptronu.


6. Rychlá analýza sentimentu
Při zpracování velkého množství krátkých textů (např. recenze na e-shopu) lze perceptron použít k rychlému roztřídění na pozitivní a negativní. Využívá se tzv. bag-of-words model, kde algoritmus jednoduše sčítá váhy příznaků (výskytů pozitivně/negativně zabarvených slov) a překlápí výstup podle prahu.


**Československá filmová databáze (ČSFD)**
Ačkoliv to není e-shop, pro analýzu sentimentu je to zlatý důl.

Lidé zde píší velmi barvité a emotivní recenze na filmy.

Hodnocení hvězdičkami (1-5) ti opět dává jasný štítek: 4-5 hvězd je pozitivní sentiment (1), 1-2 hvězdy je negativní sentiment (0).

https://www.csfd.cz/

Například vytažení 100 nejlépe hodnocených filmů a 100 nejhůře hodnocených filmů. A k nim vytažení textů jejich recenzí a zkusit natrénovat perceptron na jejich klasifikaci.

Není nutno využít všech 100 filmů pro jednu ani druhou kategorii. Může jich být i méně. Důležité je, aby z těch dat byl projev sentimentu (pozitivní/negativní).

Také je důležité, aby perceptron měl nějaké váhy. Tedy alespoň dva vstupy. Může jich být i více. A jelikož perceptron pak váhy aktualizuje, je nutno, aby se zvážilo, že váhy musí být nejdříve inicializovány, aby se tak mohlo dít. Tedy v kódu nějakým způsobem inicializujeme váhy na nějaké náhodné hodnoty a poté se algoritmus, respektive jeho princip zrealizuje.


### Metodika řešení a omezení

#### 1. Nutnost vlastní implementace algoritmu
Ačkoliv pro samotný převod textu na čísla (tzv. Bag of Words) je vhodné použít knihovnu jako je `CountVectorizer` ze `scikit-learn`, **samotný algoritmus perceptronu musí být naprogramován od nuly**. 
Cílem úkolu do předmětu Softcomputing není zavolat hotovou knihovní funkci (např. `sklearn.linear_model.Perceptron`), ale naprogramovat samotný *adaptační algoritmus* (kroky 0 až 6 podle teorie):
* Inicializace náhodných vah a biasu.
* Výpočet vnitřního potenciálu ($y\_in$).
* Aplikace prahové (aktivační) funkce.
* Aktualizace vah na základě odchylky od požadovaného výstupu.

#### 2. Proměnlivý počet vstupů (vah)
Při zpracování textu pomocí modelu Bag of Words nebude mít perceptron pouze 2 vstupy, ale tolik vstupů, kolik unikátních slov bude v trénovací sadě (mohou to být stovky až tisíce). Navržená třída perceptronu na to musí být připravena a dynamicky inicializovat odpovídající pole náhodných vah.

### Strategie získání dat z ČSFD (Web Scraping na Ubuntu 24.04)
Jelikož databáze ČSFD neposkytuje veřejné API, trénovací data musí být získána formou **web scrapingu** (stahování a parsování HTML kódu). Tento proces bude probíhat na serveru s OS Ubuntu 24.04.

* **Nástroje:** Bude použit systémový Python 3 s doinstalovanými knihovnami `requests` (pro HTTP dotazy) a `beautifulsoup4` (pro extrakci dat z HTML stromu).
* **Fáze A (Získání odkazů):** Skript stáhne zdrojový HTML kód stránek žebříčků nejlepších a nejhorších filmů (`https://www.csfd.cz/zebricky/filmy/nejlepsi/` a `https://www.csfd.cz/zebricky/filmy/nejhorsi/`) a vyextrahuje z nich odkazy na profily konkrétních filmů.
* **Fáze B (Extrakce recenzí):** Skript postupně projde vybrané profily filmů a vytáhne texty uživatelských recenzí. Textům z nejlepších filmů přiřadí štítek `1` (pozitivní sentiment) a textům z nejhorších filmů štítek `0` nebo `-1` (negativní sentiment).
* **Opatření proti blokaci (Anti-bot ochrana):** Aby se předešlo zablokování IP adresy Ubuntu serveru ochranami ČSFD (např. Cloudflare), musí skript:
  1. Odesílat hlavičku `User-Agent` simulující standardní webový prohlížeč.
  2. Vkládat mezi jednotlivé HTTP požadavky náhodnou časovou prodlevu (funkce `time.sleep()`), čímž se omezí rychlost stahování a sníží se zátěž cílového serveru.
* **Cachování dat:** Extrahovaná data (texty recenzí a jejich štítky) budou lokálně uložena do souboru (JSON nebo CSV). Perceptron se bude učit z tohoto lokálního souboru, což urychlí vývoj a zabrání zbytečnému opakovanému stahování stránek při každém spuštění adaptačního algoritmu.
