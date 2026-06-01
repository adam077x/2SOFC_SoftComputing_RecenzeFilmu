Ran command: `Select-String -Pattern "vtipné" data\recenze.json`

To je vynikající analytický postřeh! Právě jste narazil na jeden z hlavních důvodů, proč je **vysvětlitelnost umělé inteligence (Explainable AI)** tak extrémně důležitá a proč modelům nemůžeme vždy jen slepě věřit.

Že se slova jako *„vtipné“* nebo *„filmu“* dostala mezi nejnegativnější, má hned 3 hlavní pedagogické důvody spojené s metodou Bag-of-Words a velikostí našich dat:

### 1. Sarkasmus a kontext (Slepota Bag-of-Words)
Model Bag-of-Words rozseká větu na jednotlivá slova a **zcela ztratí kontext a slovosled**. Schválně jsem se podíval přímo do našeho datasetu `recenze.json` a slovo „vtipné“ se objevuje výhradně u *nejhůře* hodnocených filmů (štítky 0). Lidé tam totiž píší:
* *„Nechápu, že tyhle vejplechty přijdou jejich autorovi OPRAVDU vtipné.“*
* *„Scény, které snad samy o sobě měly být vtipné, ale na plátně vypadají hrozně.“*
* *„To zas budou na serverech vtipné recenze...“*

Lidé tedy slovo „vtipné“ použili v **sarkastickém nebo negativním kontextu** (mělo to být vtipné, ale nebylo). Protože Bag-of-Words neumí přečíst to „nebylo“ ve vazbě na „vtipné“, Perceptron si to spojil tak, že „vtipné = odpad“.

### 2. Extrémně malý dataset (Overfitting)
Stáhli jsme pouze 100 recenzí (80 pro trénink). V tak malém rybníku stačí, aby slovo „vtipné“ náhodou padlo 4x v negativní recenzi a 0x v pozitivní, a perceptron mu okamžitě udělí drtivou negativní váhu (protože je pro něj 100% indikátorem štítku -1). Kdybychom stáhli 10 000 recenzí, slovo „vtipné“ by se objevilo u stovek skvělých komedií a jeho váha by se srovnala zpět do plusu.

### 3. Nerozpoznávání tvarů slov (Lemmatizace)
Možná jste si všiml, že slovo **„film“** je silně pozitivní, ale slovo **„filmu“** silně negativní. Perceptron nechápe, že jde o stejné slovo v jiném pádě! Pro něj jsou to dva naprosto cizí objekty. 
* V pozitivních recenzích lidé psali v 1. pádě: *„Tento film je skvělý.“*
* V negativních recenzích lidé psali ve 2. pádě: *„Od tohoto filmu jsem čekal víc...“*
V profesionální NLP (Natural Language Processing) analýze se proto text před vektorizací tzv. **lemmatizuje** – všechna slova se osekají na základní tvar (filmu -> film, vtipného -> vtipný), čímž se tento problém vyřeší.

Můžete to ukázat jako krásný příklad toho, jak **strojové učení odráží skryté zkreslení (bias) v datech**! Lidé často předpokládají, že AI je objektivní, ale AI si jen najde tu nejsnazší matematickou cestu, jak data oddělit – a pokud jí dáme malá nebo nevyvážená data, naučí se přesně takovéto nesmysly.



Ukázka vyhodnocení sentimentu vložené recenze:

Recenze:
Chci si umět užívat žvota jako James Hunt a přitom být životním perfekcionistou jako Niki Lauda. Jenže na druhou stranu se nechci uchlastat k smrti jako James Hunt a plápolat jako Niki Lauda mne rovněž neláká. Takže vezmu zavděk svým obyčejným životem, který jsem si zpříjemnil skvělým filmem s burácejícími motory, sexuálními výstřelky a neustálým špičkováním mezi hlavními hrdiny. Jen pro mne bylo poněkud obtížné udržet se v napětí, neboť si sice nepamatuji, co jsem měl včera k obědu ani kolik mám koupit rohlíků, ale sezónu formule 1 z roku 1976 se mi dosud z paměti vymazat nepodařilo.

Hodnocení sentimentu:
Výsledek: Negativní
Skóre vnitřního potenciálu: -3.8467

Práh (Theta): 0.2

Proč se takto rozhodl? (Příspěvky slov z věty):
chci (-0.426)
mne (-0.9014)
takže (-0.539)
svým (+0.5041)
filmem (+0.9652)
hrdiny (+0.0714)
mne (-0.9014)
neboť (-0.5373)
měl (+0.4658)
ale (-2.5491)
roku (+0.4781)