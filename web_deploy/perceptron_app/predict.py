import pickle
import sys

def main():
    print("=== Perceptron: Konzolový prediktor ===")
    
    try:
        with open('data/model.pkl', 'rb') as f:
            data = pickle.load(f)
            p = data['perceptron']
            vectorizer = data['vectorizer']
            stats = data['stats']
    except FileNotFoundError:
        print("Chyba: Soubor data/model.pkl nebyl nalezen. Nejdříve spusťte main.py!")
        return
        
    print(f"Model úspěšně načten.")
    print(f"Byl natrénován na {stats['train_size']} vzorech s přesností {stats['accuracy']:.1f} %.")
    print(f"Slovník má velikost {stats['vocab_size']} slov (vstupů).")
    
    # 1. Vypsání TOP naučených slov
    print("\n--- Analýza slovníku (Vysvětlitelnost) ---")
    vocab = vectorizer.vocabulary_
    words = [""] * len(vocab)
    for word, index in vocab.items():
        words[index] = word
        
    weights = p.w
    word_weights = list(zip(words, weights))
    word_weights_sorted = sorted(word_weights, key=lambda x: x[1], reverse=True)
    
    print("\nTOP 10 Nejpozitivnějších slov:")
    for w, wt in word_weights_sorted[:10]:
        print(f"  + {w:<15} (váha: +{wt:.4f})")
        
    print("\nTOP 10 Nejnegativnějších slov:")
    for w, wt in word_weights_sorted[-10:]:
        print(f"  - {w:<15} (váha: {wt:.4f})")
        
    print("\n" + "="*40 + "\n")
    
    # 2. Interaktivní konzolová smyčka
    print("Nyní můžete zadávat libovolné věty k analýze.")
    print("Pro ukončení napište 'konec' nebo 'exit' a stiskněte Enter.\n")
    
    analyzer = vectorizer.build_analyzer()
    
    while True:
        try:
            text = input("Zadejte recenzi: ").strip()
        except EOFError:
            break
            
        if text.lower() in ['konec', 'exit', 'quit']:
            break
            
        if not text:
            continue
            
        # Vektorizace a predikce
        x_custom = vectorizer.transform([text])
        x_vec = x_custom.toarray()[0]
        pred = p.predict(x_vec)
        
        # Jaká slova hrála roli?
        tokens = analyzer(text)
        y_in = p.b
        found_words = []
        for token in tokens:
            if token in vectorizer.vocabulary_:
                idx = vectorizer.vocabulary_[token]
                weight = p.w[idx]
                y_in += weight
                found_words.append((token, weight))
                
        # Zobrazení výsledku
        if pred == 1:
            sentiment = "POZITIVNÍ"
        elif pred == -1:
            sentiment = "NEGATIVNÍ"
        else:
            sentiment = "NEUTRÁLNÍ (v necitlivém pásmu)"
            
        print(f"\n=> Výsledek: {sentiment}")
        print(f"=> Vnitřní potenciál: {y_in:.4f} (práh je {p.theta})")
        
        if found_words:
            print("=> Detekovaná důležitá slova ve větě:")
            for fw, fw_wt in found_words:
                znamenko = "+" if fw_wt > 0 else ""
                print(f"     '{fw}': {znamenko}{fw_wt:.4f}")
        else:
            print("=> Žádné ze slov ve vaší větě perceptron nezná (nejsou ve slovníku).")
            
        print("-" * 40)

if __name__ == "__main__":
    # Tento hack umožňuje zadávat české znaky ve VS Code konzoli na Windows
    sys.stdout.reconfigure(encoding='utf-8')
    main()
