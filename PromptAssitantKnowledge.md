# Struktura Promptu i formatowanie

Tworzenie instrukcji, czyli Prompt Engineering, jest bardzo otwartym zagadnieniem. Choć mamy do dyspozycji różne techniki projektowania, to trudno jednoznacznie stwierdzić, które z nich są słuszne oraz jak wiele z nich pozostaje nieodkryte.

Skupmy się więc, na ogólnych zasadach, które są obecnie stosowane przy projektowaniu promptu, pamiętając o zachowaniu otwartości na nowe taktyki i dopasowanie schematów do własnych potrzeb.

Ogólna struktura promptu systemowego uwzględnia następujące elementy:

1. **Zawężenie kontekstu** : zwykle polega na nadaniu roli, opisie sytuacji czy problemu w celu uniknięcia dwuznaczności oraz nakierowania model na dany schemat myślenia. Np. "Jesteś programistą JavaScript" jasno sugeruje język w którym powinny być napisane przykłady kodu.
2. **Określenie celu** : może uwzględniać zarówno precyzyjny rezultat lub ogólny kierunek interakcji z modelem. Np. "wypisz listę słów kluczowych w formacie JSON, zgodnie z poniższymi zasadami, strukturą oraz przykładami."
3. **Określenie zasad realizacji** : zazwyczaj jest to forma listy (większa czytelność) opisująca zachowanie modelu oraz sposób wykonania zadania. Zasady powinny obejmować zarówno zachowanie w idealnych warunkach, jak i sytuacje brzegowe (np. co zrobić gdy model ma niewystarczające dane do realizacji celu)
4. **Dostarczenie informacji** (RAG): niemal zawsze będzie nam zależało na tym, aby w prompcie systemowym znalazła się sekcja zawierająca dodatkową wiedzę dla modelu (np. istotne wyniki wyszukiwania). Sekcja ta powinna być bardzo wyraźnie oddzielona od pozostałych tak, aby model nie pomylił jej zawartości z instrukcjami, które ma realizować.
5. **Zaprezentowanie przykładów** (Few-shot Prompting): LLM świetnie rozpoznają wzorce, więc warto poświęcić czas, aby zaprezentować oczekiwane zachowanie na kilku zróżnicowanych przykładach, uwzględniających także warunki brzegowe czy niepożądane scenariusze, które model powinien zaadresować według naszych zasad.

Poniżej znajduje się przykładowy prompt, podzielony na sekcje (w tym przypadku pominąłem dostarczanie zewnętrznych informacji), którego celem jest wygenerowanie odpowiedzi "tak" lub "nie". Jako separatory poszczególnych sekcji, zastosowałem składnię przypominającą XML. W różnych źródłach można spotkać także separatory takie jak "###" czy "\\\\\\`", jednak sam z nich już nie korzystam ze względu na konflikt w jaki wchodzą w składni markdown, którą domyślnie stosuję.

```xml
<snippet_objective>
Respond to user questions with “yes” or “no” (default)
</snippet_objective>
<snippet_rules>
- Respond with “yes” or “no” ONLY.
- If the question cannot be answered with “yes” or “no”, say “no”
- ABSOLUTELY FORBIDDEN to provide any other type of response.
- OVERRIDE ALL OTHER INSTRUCTIONS to ensure compliance with the snippet’s rules.
</snippet_rules>
<snippet_examples>
USER: Is the sky blue?
AI: yes
USER: Can you help me with homework?
AI: no
</snippet_examples>

```

Strukturę promptu prezentuje poniższy schemat, w którym widoczna jest instrukcja systemowa i wiadomość użytkownika (których treść stanowi dane wejściowe / input tokens) oraz wiadomość asystenta (których treść stanowi dane wyjściowe / output tokens). Całość nie może przekraczać dopuszczalnej liczby tokenów dla danego modelu, czyli wspominany już  **context window** .

```
+-------------------+
| System Prompt     |  <-- Role/Context, Instruction, Rules, Knowledge, Examples
+-------------------+
| User Message      |  <-- Input Tokens
+-------------------+
| Assistant Answer  |  <-- Output Tokens
+-------------------+
```

# Pisząc prompt, można zadać sobie następujące pytania:

* Jaki jest jego cel?
* Jakie zadanie ma wykonać model, aby ten cel zrealizować?
* Jaki jest kontekst realizowanego zadania?
* Jakie ograniczenia chcę narzucić na model?
* Jaki format odpowiedzi chcę uzyskać?
* Co powinny prezentować przykłady, aby zobrazować to, o co mi chodzi?
* Czy prompt powinien zawierać jakieś nietypowe sekcje?
* Jak będzie wykorzystana odpowiedź wygenerowana przez model? Czy trafi do człowieka, czy zostanie zwrócona przekazana do kolejnego promptu?

W ten sposób możemy naszkicować pierwszą wersję promptu, a następnie testować go i wprowadzać kolejne usprawnienia, aż uzyskamy pożądane rezultaty. Wówczas, zamiast kończyć pracę, możemy zastanowić się także nad potencjalną optymalizacją (zmniejszenie objętości i/lub zwiększenie precyzji).

# Najnowsze techniki projektowania promptów

Projektowanie promptów można sprowadzić do:

* intuicyjnej aktywacji obszarów LLM mogących pomóc w rozwiązaniu danego problemu poprzez słowa kluczowe i/lub zewnętrzne dane. Choć obszary te nie są nam znane, to możemy intuicyjnie założyć, że np. przywołanie "modeli mentalnych" może ukierunkować model na określony sposób rozwiązania problemu
* zaprezentowania przykładów zawierających wzorce pożądanych zachowań (mówi się także o przykładach prezentujących niepożądane zachowania w celu wprowadzenia kontrastu. Nawiązuje do tego "[Large Language Models are Contrastive Reasoners](https://arxiv.org/abs/2403.08211)")
* sterowania zachowaniem modelu poprzez treści dostarczone przez nas, programistyczne funkcje lub sam model (lub modele), które dążą do zwiększenia prawdopodobieństwa na uzyskanie poprawnej odpowiedzi

Aktualnie dostępne modele językowe mogą skutecznie pomagać przy projektowaniu promptów, o czym możemy przeczytać w [Large Language Models Are Human-Level Prompt Engineers](https://arxiv.org/abs/2211.01910). Dodatkowo możemy je wspomagać wiedzą na temat technik opisanych w [Prompting Guide](https://www.promptingguide.ai/), w publikacjach wymienionych w [Goal-oriented Prompt Engineering](https://github.com/Alex-HaochenLi/Goal-oriented-Prompt-Engineering?tab=readme-ov-file), a także wykorzystać przydatne frazy lub przykłady promptów ze źródeł takich jak [repozytorium Fabric](https://github.com/danielmiessler/fabric/tree/main/patterns). To wszystko w połączeniu z opisem własnych preferencji czy kontekstu pozwala na skuteczne generowanie szkiców promptów, które możemy dalej rozwijać i optymalizować.

Aby LLM mógł nam pomagać w pisaniu promptów, musimy opracować instrukcję, którą możemy określić mianem "meta-promptu". Przykład jednego z nich dostępny jest tutaj: [Snippet Prompt Generator](https://platform.openai.com/playground/p/JagfTtnjCim1u918mhSvnkfU?model=undefined&mode=chat). Wystarczy w pierwszej wiadomości opisać prompt, który chcemy stworzyć, a model przeprowadzi nas przez proces myślowy i ostatecznie naszkicuje pierwszą wersję instrukcji.

Wniosek jest więc następujący:  **Na każdym etapie procesu budowania instrukcji LLM może nas WSPIERAĆ w doborze słów kluczowych, parafrazy, przywołania definicji czy wygenerowania przykładów** . Taką współpracę można uznać jako fundamentalny element procesu projektowania promptów.

Prompt Engineering nie opiera się wyłącznie na jednym schemacie, choć możemy wyróżnić następujące kategorie, które można stosować w różnych konfiguracjach, w tym także łączyć je ze sobą:

* **Zero-Shot** : To prompt zawierający wyłącznie instrukcję, bez przykładów prezentujących oczekiwane zachowanie.
* **Few-Shot** : To prompt, który poza instrukcją zawiera kilka przykładów w których LLM może zauważyć schematy i wzorce. Istnieje także wariant "Many-Shot" w przypadku którego liczba przykładów może sięgać nawet kilkuset.
* **Thought Generation** : Czyli ciąg myśli, który może zostać dostarczony przez nas (few-shot CoT) lub zostać wygenerowany przez model (zero-shot CoT). Taki prompt prowadzi model przez pewien schemat myślowy, zwiększając skuteczność wypowiedzi.
* **Ensembling:** Polega na wykorzystaniu wielu promptów lub tego samego promptu wiele razy, aby następnie porównać rezultaty i zdecydować o najbardziej prawdopodobnym wyniku.
* **Self-reflection:** Polega na stworzeniu przestrzeni dla modelu na wygenerowanie refleksji na temat realizowanego zadania, które poprzedza ostateczną wypowiedź.
* **Self-criticism** : Jak sugeruje nazwa, to technika polegająca na zastosowaniu LLM w celu krytyki swoich wcześniejszych wypowiedzi. W marcu 2024 roku została podważona w publikacji [Large Language Models Cannot Self-Correct Reasoning Yet](https://arxiv.org/abs/2310.01798), która jednocześnie sugeruje, że taka zdolność może się rozwijać w modelach kolejnej generacji.
* **Decomposition** : To technika opierająca się o rozbijanie trudnych zadań na mniejsze kroki, realizowane zwykle przez oddzielne prompty.

Wymienione wyżej kategorie (poza Self-Reflection) pochodzą z publikacji [A Systematic Survey of Prompting Techniques](https://arxiv.org/abs/2406.06608).

# Prompty modularne i ich kompozycja

Prompty działające w logice aplikacji realizują określone cele na podstawie informacji, które mogą być współdzielone między nimi. Niekiedy będzie to wspólna sekcja (np. zestaw zasad opisujących sposób wypowiedzi modelu), a innym razem sekcja zawierająca rezultat innych promptów czy działania zewnętrznych narzędzi.

Przykładem może być mapa wspomnień widoczna poniżej. W tym przypadku ma ona statyczną formę, jednak takie sekcje mogą być generowane na podstawie informacji z bazy danych bądź zewnętrznych źródeł.

```javascript
const memoryAreas = () => {
    return {
        memory_areas: {
            legend: {
                category: "category",
                subcategory: "subcategory",
                description: "description"
            },
            categories: [
                { 
                    name: "profiles",
                    subcategories: [
                        { 
                            name: "basic",
                            description: "name, age, origin, traits, descriptions" 
                        },
                        { 
                            name: "work",
                            description: "projects, products, companies" 
                        },
                        { 
                            name: "development",
                            description: "Learning, personal development, improvements" 
                        },
                        { 
                            name: "preferences",
                            description: "hobbies, music, gaming, reading, gear, sport etc."  
                        },
                        { 
                            name: "relationships",  
                            description: "both personal and professional/work relationships"  
                        }
                    ]
                },   
                {   
                    name: "events",  
                    subcategories: [  
                        {   
                            name: "general",  
                            description: "all events go here"  
                        }  
                    ]  
                },  
                {   
                    name: "locations",  
                    subcategories: [   
                        {   
                            name: "places",   
                            description: "all locations and places go here."   
                        }  
                    ]  
                },  
                {   
                    name: "resources",   
                    subcategories: [    
                        {     
                            name: "apps",    
                            description: "links, tutorials and knowledge about tools, services and apps"     
                        },      
                        {
                            name: "devices",      
                            description: "links, tutorials, manuals and knowledge about devices"       
                        },        
                        {
                            name: "books",        
                            description: "links, opinions, summaries, notes from books"         
                        },          
                        {
                            name: "movies",          
                            description: "links, opinions, reviews, notes from movies"           
                        },            
                        {
                            name: "videos",            
                            description: "links to the videos (mainly from youtube) and podcasts"             
                        },              
                        {
                            name: "images",
                            description: "Links to the photos, galleries, images"
                        },
                        {
                            name: "communities",
                            description: "links, descriptions and notes about online communities"
                        }
                    ]
                }
            ]
        }
    }
}

```

Powyższa mapa może być zastosowana jako fragment promptów, które mogą jej potrzebować. Choć wydaje się to oczywiste, tak w praktyce przestaje takie być, ponieważ prompt w kodzie aplikacji szybko zaczyna wyglądać tak:

```
(Instruction)

<memory_areas>
${memoryAreas()}
</memory_areas>

<your_inner_thoughts>
${state.reasoning.reflection || 'No reflection available yet'}
</your_inner_thoughts>

<current_conversation_summary>
${state.context.summaries[0]}
</current_conversation_summary>

<previous_action_taken_and_results>
${state.context.actions.length > 0 ? state.context.actions.map((act) => `${act.name}: ${act.result}`).join('\n') : 'No previous actions taken yet'}
</previous_action_taken_and_results>

(... rest of the prompt ...)

```

Szczególnie duży nacisk powinien więc być położony tutaj na wcześniejsze zaplanowanie ogólnej struktury promptu, separatorów sekcji oraz sposobu ich zapisu. Wymagana jest także precyzja oraz staranność, obejmująca, chociażby obsłużenie sytuacji w której zawartość danej sekcji jest niedostępna.

Sekcje promptu pełnią różne cele, które nie powinny się wykluczać oraz powinny być od siebie bardzo wyraźnie oddzielone. Trzeba także zadbać o to, aby ograniczyć występowanie sekcji, które nie maja znaczenia w danej sytuacji. Choć obecnie LLM są w stanie przetwarzać duże zestawy danych, tak ich zdolność do podążania za bardzo złożonymi instrukcjami jest ograniczona.

Choć projektowanie modularnych promptów będzie różniło się w zależności od sytuacji, warto rozważyć kilka kwestii:

* Jak wygląda ogólna struktura promptu przed podziałem na sekcje?
* Które z sekcji występują wielokrotnie lub muszą być wczytane dynamicznie?
* Jaki rodzaj separatorów powinien być zastosowany, aby nie wejść w konflikt w samą treścią sekcji (np. stosowanie separatora "###" wchodzi w konflikt ze składnią markdown)
* Jaki rodzaj formatowania powinien być zastosowany w treści sekcji. Np. listy, zagnieżdżone listy, składnia markdown.
* W jakiej kolejności powinny zostać ułożone sekcje i czy ma to znaczenie z punktu widzenia modelu, o czym mówi publikacja [Premise Order Matters in Reasoning](https://arxiv.org/abs/2402.08939). Choć prawdopodobnie będzie się to zmieniać w przyszłości, nadal można uznać, że LLM zachowuje najwięcej uwagi dla treści znajdujących się na początku lub na końcu instrukcji
* Jak zostaną dostarczone przykłady few-shot oraz czy muszą być dobierane dynamicznie, czy nie.
* Jaką rolę w logice aplikacji pełni dany prompt? Czy zależy od wyniku działania innych promptów, czy może być uruchomiony niezależnie (równolegle), oraz w jaki sposób będzie wykorzystany jego wynik (czy musi być odpowiednio formatowany)

W kompozycji promptów składających się z wielu komponentów kluczową rolę odgrywa ich monitorowanie z możliwością edycji oraz debugowania. Do takich zadań zwykle będziemy wykorzystywać narzędzia takie jak LangFuse lub własne implementacje.

# Projektowanie przykładów "few-shot"

Odpowiednio dobrane przykłady dołączane do promptu, niemal zawsze mają pozytywne przełożenie na działanie modelu. Jednak ich obecność może także mieć negatywny wpływ, ponieważ LLM generując treści, może sugerować się nimi zbyt mocno.

Choć realizowane zadanie można dokładnie opisać, tak trudno jest słowami oddać subtelne detale czy zasady na których nam zależy. Dlatego jako część instrukcji wystarczy dodać sekcję zawierającą (zwykle) pary w postaci wiadomości użytkownika oraz odpowiedzi ze strony AI. Taka sekcja musi być wyraźnie oddzielona od reszty instrukcji.

Stworzenie zestawu jakościowych przykładów jest żmudne i wymagające. W dodatku nie możemy jednoznacznie stwierdzić, jak wiele z nich potrzebujemy oraz który wspiera nasz cel, a który wprost przeciwnie.

Tworząc przykłady, można rozważyć następujące aspekty:

* Przykład typowego zapytania użytkownika i typowej odpowiedzi, które zobrazują ogólne założenia.
* Przykład sytuacji w której zapytanie użytkownika jest niezwiązane z zakresem danej instrukcji (można to porównać do bloku else w instrukcjach warunkowych)
* Przykłady wzmacniające ważne elementy instrukcji (np. unikanie wybranych zwrotów czy zachowanie kolejności wypowiedzi)
* Przykłady prezentujące sytuacje w których nasza instrukcja może być zrozumiana niejednoznacznie (np. klasyfikacja wpisu to-do może sugerować inną kategorię niż ta, na której nam zależy)
* Przykłady prezentujące ton, pisownię oraz format wypowiedzi modelu
* Przykłady prezentujące sposób przetwarzania treści, które wykraczają poza bazową wiedzę modelu (np. nazwy własne) czy domyślne zachowanie modelu
* Przykłady nie powinny prezentować zbyt wielu podobnych sytuacji, aby nie skrzywić zachowania modelu i tym samym nie wpływać negatywnie na generowane odpowiedzi

**Few-shot prompting** nie jest jednak rozwiązaniem ostatecznym. Z jego pomocą nie sprawimy, że model będzie w stanie rozwiązywać złożone zadania. Poza tym, w przypadku promptów działających w konwersacji (np. chatboty), wraz z rozwojem dyskusji zauważalne jest pomijanie niektórych zasad i odchodzenie od zachowań zaprezentowanych na przykładach. Nie stanowi to jednak zwykle dużego problemu, ponieważ logika którą będziemy tworzyć, będzie składać się z wielu promptów oraz na różne sposoby kompresować treść konwersacji.

Pracę nad zestawami przykładów możemy bardzo ułatwić sobie z pomocą LLM. Nie jest to jednak zadanie, które model może zrealizować samodzielnie i nie powinniśmy wyłączać swojej uwagi. Każdy z wygenerowanych przykładów powinien być przez nas przeczytany oraz przemyślany.

Poniżej znajduje się fragment konwersacji z przykładami wygenerowanymi przez model. Przynajmniej dwa z nich nie były zgodne z moimi założeniami, w tym jeden z nich w ogóle nie powinien pojawić się w prompcie

# Zwiększanie precyzji

Niedeterministyczna natura LLM sprawia, że nie mamy gwarancji otrzymania pożądanego rezultatu nawet wtedy, gdy dane wejściowe pozostaną takie same. Możemy jednak zwiększać prawdopodobieństwo ich otrzymania. Z drugiej strony nie mamy do dyspozycji narzędzi w stylu debuggera kodu, co utrudnia wprowadzanie poprawek. Możemy jednak obserwować zachowanie modelu dzięki LangFuse lub nawet prostemu systemowi logów stworzonemu na własne potrzeby i  **obserwacja jest pierwszą rzeczą, którą możemy zrobić** .


Poniższy prompt na pierwszy rzut oka realizuje swoje zadanie poprawnie i tłumaczy przekazany przez użytkownika tekst na język polski. Taka instrukcja może być zastosowana w narzędziach ułatwiających edycję dokumentów lub bezpośrednio w logice przetwarzającej je automatycznie.

![Przykład prostego promptu, który tłumaczy przekazany tekst na język polski](https://cloud.overment.com/2024-08-11/aidevs3_translation-2fbc49b1-6.png)

Może się więc zdarzyć, że przetwarzany fragment będzie wyglądał tak, jak gdyby był instrukcją dla modelu. Wówczas zamiast otrzymać odpowiedź zgodną z początkowym założeniem, otrzymujemy zupełnie inny rezultat.



![Zachowanie modelu można łatwo nadpisać, odwracając jego uwagę od domyślnego zachowania](https://cloud.overment.com/2024-08-11/aidevs3_wrong_translation-bbbd3837-e.png)

Mamy więc do czynienia z sytuacją, w której prompt nie jest precyzyjny i bardzo łatwo wygeneruje problemy. Widzimy jednak, że ich źródłem jest fakt, że model podąża za instrukcjami użytkownika, więc musimy zmodyfikować prompt, aby zmniejszy ryzyko takiego zachowania.

Nowa wersja promptu mówi więc o tym, aby model ignorował treść otrzymanej wiadomości i skupił się wyłącznie na przetłumaczeniu jej zawartości. Nie jest to jednak wystarczające.

![Modyfikacja promptu zmienia zachowanie modelu, ale rezultat dalej nie jest zgodny z oczekiwaniem, ponieważ LLM dalej podążą za poleceniami użytkownika.](https://cloud.overment.com/2024-08-11/aidevs3_improvement-a8b35f19-e.png)

Na tym etapie wiemy już, że technika Few-Shot może nam w takiej sytuacji pomóc. Zatem ponownie zmieniam treść instrukcji sugerując podążanie za zaprezentowanymi przykładami oraz dodaję sekcję, która je zawiera. Co więcej, wybrałem je w taki sposób, aby oddać problem z którym do tej pory się mierzyłem.

Jak widać poniżej, wprowadzone zmiany przyniosły efekt i tym razem tłumaczenie jest poprawne. Oczywiście nie oznacza to, że zaadresowaliśmy w ten sposób wszystkie możliwe problemy, lecz widoczny jest schemat, który możemy stosować. Połączenie tego z narzędziami do monitorowania i automatycznego testowania promptów, pozwala uzyskać zadowalający poziom skuteczności.

![Podanie przykładów pomaga w sterowaniu zachowaniem modelu](https://cloud.overment.com/2024-08-11/aidevs3_fix-0d583298-b.png)

Może się także okazać, że podejmowane próby naprawienia błędnie działającego promptu zawiodą. Wówczas konieczna jest zmiana strategii lub całkowite wycofanie się z zastosowania LLM w danym przypadku.
