import json, sys
sys.path.insert(0, "../gen"); from perso import P
A = {n: a for n, m, a, s in P}; S = {n: s for n, m, a, s in P}
Q = []
def q(theme, question, choix, bonne, explication, source):
    PREF = {"Qui a dit ?": "citation", "Quel sophisme ?": "sophisme", "Logique": "logique", "Qui ai-je très bien connu ?": "personnage"}
    Q.append(dict(id=f"{PREF[theme]}-{len([x for x in Q if x['theme']==theme])+1:02d}", theme=theme, question=question,
                  choix=choix, bonne=bonne, explication=explication, source=source))

T = "Qui a dit ?"
q(T, "« Lupus est homo homini » : l'homme est un loup pour l'homme. Qui l'a écrit le premier ?",
  ["Thomas Hobbes", "Plaute", "Machiavel", "Sénèque"], 1,
  "Plaute l'écrit dans une comédie, à la charnière des IIIe et IIe siècles av. J.-C. Hobbes ne fait que la reprendre en 1642, dans l'épître dédicatoire du De Cive.",
  "Plaute, Asinaria, v. 495 ; Hobbes, De Cive, épître dédicatoire")
q(T, "« Le cœur a ses raisons que la raison ne connaît point. » Qui l'a écrit ?",
  ["Montaigne", "La Rochefoucauld", "Blaise Pascal", "Jean-Jacques Rousseau"], 2,
  "Fragment des Pensées, publiées après la mort de Pascal (1670).",
  "Pascal, Pensées, fragment 277 (éd. Brunschvicg), 423 (éd. Lafuma)")
q(T, "Dans quel ouvrage la formule « je pense, donc je suis » paraît-elle pour la première fois ?",
  ["Méditations métaphysiques", "Discours de la méthode", "Principes de la philosophie", "Règles pour la direction de l'esprit"], 1,
  "En français, dans la quatrième partie du Discours (1637). Les Méditations disent « je suis, j'existe », sans « donc » ; le latin « ego cogito, ergo sum » vient avec les Principes (1644).",
  "Descartes, Discours de la méthode, IV ; Principia philosophiae, I, 7")
q(T, "Dans quel livre Nietzsche écrit-il pour la première fois « Dieu est mort » ?",
  ["Ainsi parlait Zarathoustra", "Le Gai Savoir", "Par-delà bien et mal", "L'Antéchrist"], 1,
  "Le Gai Savoir (1882), aphorismes 108 et 125, celui de l'insensé à la lanterne. Zarathoustra ne paraît qu'en 1883.",
  "Nietzsche, Le Gai Savoir, § 108 et § 125")
q(T, "« La religion est l'opium du peuple. » Dans quel texte de Marx ?",
  ["Le Capital", "Le Manifeste du parti communiste", "Critique de la philosophie du droit de Hegel", "L'Idéologie allemande"], 2,
  "Introduction de la Contribution à la critique de la philosophie du droit de Hegel, publiée en 1844 dans les Annales franco-allemandes. La phrase précédente est moins citée : « la religion est le soupir de la créature opprimée ».",
  "Marx, Contribution à la critique de la philosophie du droit de Hegel, Introduction, 1844")
q(T, "« Il faut imaginer Sisyphe heureux. » Qui conclut ainsi son essai ?",
  ["Jean-Paul Sartre", "Albert Camus", "Emil Cioran", "Søren Kierkegaard"], 1,
  "Dernière phrase du Mythe de Sisyphe (1942).",
  "Camus, Le Mythe de Sisyphe, Gallimard, 1942")
q(T, "« On ne naît pas femme : on le devient. » Qui l'a écrit ?",
  ["Simone Weil", "Judith Butler", "Simone de Beauvoir", "Virginia Woolf"], 2,
  "Première phrase du second tome du Deuxième Sexe (1949).",
  "Beauvoir, Le Deuxième Sexe, t. II, Gallimard, 1949")
q(T, "« Sur ce dont on ne peut parler, il faut garder le silence. » Qui clôt ainsi son livre ?",
  ["Martin Heidegger", "Ludwig Wittgenstein", "Bertrand Russell", "Rudolf Carnap"], 1,
  "Septième et dernière proposition du Tractatus logico-philosophicus (1921).",
  "Wittgenstein, Tractatus logico-philosophicus, prop. 7")
q(T, "« Connais-toi toi-même » : d'où vient la formule ?",
  ["De Socrate", "Du temple d'Apollon à Delphes", "De Thalès de Milet", "De Pythagore"], 1,
  "C'est une inscription du temple de Delphes, que Socrate commente sans en être l'auteur. Les Anciens l'attribuaient à l'un des Sept Sages, sans accord sur lequel.",
  "Platon, Charmide, 164d-165a ; Pausanias, Description de la Grèce, X, 24, 1")
q(T, "« La propriété, c'est le vol ! » Qui l'a écrit ?",
  ["Karl Marx", "Pierre-Joseph Proudhon", "Mikhaïl Bakounine", "Jean-Jacques Rousseau"], 1,
  "Réponse donnée dès le premier chapitre de Qu'est-ce que la propriété ? (1840).",
  "Proudhon, Qu'est-ce que la propriété ?, 1840, chap. I")
q(T, "« Ce qui est rationnel est effectif, et ce qui est effectif est rationnel. » Qui l'a écrit ?",
  ["Emmanuel Kant", "Baruch Spinoza", "G. W. F. Hegel", "G. W. Leibniz"], 2,
  "Préface des Principes de la philosophie du droit (1820). Formule souvent mal lue : « effectif » (wirklich) ne désigne pas tout ce qui existe, comme Hegel le précise lui-même.",
  "Hegel, Principes de la philosophie du droit, préface ; Encyclopédie, § 6")
q(T, "« L'enfer, c'est les autres » : dans quelle œuvre de Sartre ?",
  ["La Nausée", "L'Être et le Néant", "Huis clos", "Les Mouches"], 2,
  "Réplique de Garcin à la scène 5 de Huis clos (1944). Sartre a précisé plus tard qu'elle ne signifie pas que nos rapports aux autres soient toujours empoisonnés.",
  "Sartre, Huis clos, scène 5 ; préface de l'enregistrement de 1965")

T = "Quel sophisme ?"
def soph(arg, choix, bonne, expl, src="Douglas Walton, Informal Logic: A Pragmatic Approach, 2e éd., Cambridge UP, 2008"):
    q(T, f"Quel sophisme ? « {arg} »", choix, bonne, expl, src)
soph("Tu défends l'écologie mais tu prends l'avion : ton argument ne vaut rien.",
     ["Homme de paille", "Tu quoque", "Pente glissante", "Faux dilemme"], 1,
     "On récuse l'argument par l'incohérence de celui qui le porte : sa conduite ne dit rien de la validité de la thèse.")
soph("Si l'on autorise le cannabis thérapeutique, ce sera bientôt l'héroïne en vente libre.",
     ["Pente glissante", "Post hoc", "Généralisation hâtive", "Ad populum"], 0,
     "On postule, sans la démontrer, une chaîne de conséquences inévitables jusqu'au pire.")
soph("Soit tu soutiens entièrement ce gouvernement, soit tu fais le jeu des extrêmes.",
     ["Pétition de principe", "Faux dilemme", "Tu quoque", "Argument d'autorité"], 1,
     "On réduit à deux options un éventail qui en compte d'autres.")
soph("Tu veux réduire le budget militaire ? Tu veux donc laisser le pays sans défense.",
     ["Homme de paille", "Pente glissante", "Ad hominem", "Faux dilemme"], 0,
     "On réfute une version caricaturée de la thèse adverse, non la thèse elle-même.")
soph("Depuis l'installation de l'antenne, les cas de grippe ont augmenté : c'est l'antenne.",
     ["Généralisation hâtive", "Post hoc ergo propter hoc", "Faux dilemme", "Appel à la nature"], 1,
     "La succession dans le temps est prise pour une causalité.")
soph("Des millions de gens y croient : ça ne peut pas être faux.",
     ["Ad populum", "Argument d'autorité", "Pétition de principe", "Tu quoque"], 0,
     "Le nombre de ceux qui adhèrent à une thèse ne prouve pas sa vérité.")
soph("Ce témoin est fiable, car il est honnête ; et il est honnête, puisqu'il nous l'a affirmé.",
     ["Homme de paille", "Pétition de principe", "Post hoc", "Ad populum"], 1,
     "La conclusion est déjà supposée dans les prémisses : le raisonnement tourne en rond.",
     "Aristote, Premiers Analytiques, II, 16 ; Walton, Informal Logic, 2008")
soph("J'ai croisé deux Lyonnais désagréables : les Lyonnais sont désagréables.",
     ["Généralisation hâtive", "Pente glissante", "Faux dilemme", "Tu quoque"], 0,
     "On conclut à une loi générale à partir d'un échantillon minuscule et non représentatif.")
soph("Un acteur célèbre l'affirme : ce régime guérit le diabète.",
     ["Ad populum", "Argument d'autorité", "Homme de paille", "Pétition de principe"], 1,
     "On invoque une autorité hors de son domaine de compétence.")

T = "Logique"
q(T, "Une batte et une balle coûtent 1,10 € ensemble. La batte coûte 1 € de plus que la balle. Combien coûte la balle ?",
  ["10 centimes", "5 centimes", "1 centime", "15 centimes"], 1,
  "Balle x, batte x + 1 : 2x + 1 = 1,10, donc x = 0,05. La réponse intuitive, 10 centimes, donnerait 1,20 €. Environ la moitié des étudiants de Harvard, du MIT et de Princeton s'y trompent.",
  "Shane Frederick, « Cognitive Reflection and Decision Making », Journal of Economic Perspectives, 19 (4), 2005")
q(T, "Des nénuphars doublent de surface chaque jour et couvrent tout le lac en 48 jours. En combien de jours en couvrent-ils la moitié ?",
  ["24 jours", "36 jours", "46 jours", "47 jours"], 3,
  "Puisque la surface double chaque jour, la moitié du lac est couverte la veille du dernier jour.",
  "Shane Frederick, Journal of Economic Perspectives, 19 (4), 2005")
q(T, "5 machines fabriquent 5 objets en 5 minutes. Combien de temps faut-il à 100 machines pour fabriquer 100 objets ?",
  ["100 minutes", "20 minutes", "5 minutes", "1 minute"], 2,
  "Chaque machine fabrique un objet en 5 minutes ; 100 machines en font donc 100 en 5 minutes.",
  "Shane Frederick, Journal of Economic Perspectives, 19 (4), 2005")
q(T, "Trois portes, un trésor. Vous en choisissez une ; l'animateur, qui sait tout, ouvre une autre porte, vide. Faut-il changer ?",
  ["Non : une chance sur deux", "Oui : deux chances sur trois", "Peu importe", "Oui : trois chances sur quatre"], 1,
  "Votre premier choix a une chance sur trois d'être bon ; l'animateur ne change rien à cela. Les deux tiers restants se reportent sur l'autre porte fermée.",
  "Steve Selvin, The American Statistician, 29 (1), 1975 ; Marilyn vos Savant, Parade, 1990")
q(T, "Une maladie touche 1 personne sur 1 000. Le test ne rate aucun malade mais donne 5 % de faux positifs. Testé positif, quelle est la probabilité d'être malade ?",
  ["95 %", "Environ 50 %", "Environ 2 %", "5 %"], 2,
  "Sur 1 000 personnes : 1 malade positif, et environ 50 bien-portants positifs. Le malade ne représente donc qu'environ 1 positif sur 51. En 1978, près de la moitié des médecins et étudiants de Harvard interrogés répondirent 95 % ; 11 sur 60 seulement trouvèrent.",
  "Casscells, Schoenberger et Graboys, New England Journal of Medicine, 299, 1978, p. 999-1001")
q(T, "Cartes : E, K, 4, 7 (lettre d'un côté, nombre de l'autre). Règle : « voyelle d'un côté ⇒ nombre pair de l'autre ». Lesquelles retourner pour la vérifier ?",
  ["E et 4", "E seulement", "E et 7", "E, 4 et 7"], 2,
  "Seules E (un nombre impair au dos la réfuterait) et 7 (une voyelle au dos la réfuterait) peuvent démentir la règle ; le 4 ne peut rien prouver. Environ 10 % des sujets seulement trouvent.",
  "Peter Wason, « Reasoning about a rule », Quarterly Journal of Experimental Psychology, 20 (3), 1968")
q(T, "Linda, 31 ans, brillante, a étudié la philosophie et milite contre les discriminations. Qu'est-ce qui est le plus probable ?",
  ["Elle est employée de banque", "Employée de banque et féministe", "Les deux sont aussi probables", "On ne peut rien dire"], 0,
  "Une conjonction ne peut être plus probable que l'un de ses termes. 85 % des sujets choisissent pourtant la seconde réponse.",
  "Tversky et Kahneman, « Extensional versus intuitive reasoning », Psychological Review, 90 (4), 1983")
q(T, "« Tous les philosophes sont mortels. Socrate est mortel. Donc Socrate est philosophe. » Ce raisonnement est-il valide ?",
  ["Valide", "Invalide, bien que la conclusion soit vraie", "Valide, car la conclusion est vraie", "Invalide : une prémisse est fausse"], 1,
  "Le moyen terme, « mortel », n'est distribué dans aucune prémisse. Le même schéma « prouverait » que mon chat est philosophe. La vérité de la conclusion ne garantit pas la validité de la forme.",
  "Aristote, Premiers Analytiques, I, 5 (deuxième figure)")
q(T, "Combien faut-il de personnes dans une pièce pour avoir plus d'une chance sur deux que deux d'entre elles partagent leur anniversaire ?",
  ["23", "57", "183", "366"], 0,
  "Avec 23 personnes, il y a 253 paires possibles : la probabilité d'au moins une coïncidence dépasse 50,7 %. Avec 57 personnes, elle dépasse 99 %.",
  "William Feller, An Introduction to Probability Theory and Its Applications, vol. 1, chap. II, 3")

T = "Qui ai-je très bien connu ?"
SUBST = {}
SUBST["Kant"] = "Il faisait sa promenade si ponctuellement que ses voisins réglaient, dit-on, leurs horloges sur son passage (légende popularisée par Heine)."
SUBST["Hegel"] = "Le jour où les troupes de Napoléon entrèrent dans Iéna, il achevait son grand livre. Il écrivit le soir même avoir vu passer l'Empereur, « cette âme du monde », à cheval."
SUBST["Platon"] = "Son nom n'était qu'un surnom, « le large », sans doute pour ses épaules de lutteur. Il s'appelait Aristoclès."
for nom, choix in [("Platon", ["Socrate", "Platon", "Aristote", "Xénophon"]),
                   ("Aristote", ["Démosthène", "Platon", "Aristote", "Socrate"]),
                   ("Pythagore", ["Empédocle", "Épicure", "Platon", "Pythagore"]),
                   ("Charlemagne", ["Clovis", "Charlemagne", "Louis XIV", "Henri IV"]),
                   ("Shakespeare", ["Molière", "Cervantès", "Shakespeare", "Racine"]),
                   ("Beethoven", ["Balzac", "Bach", "Mozart", "Beethoven"]),
                   ("Hegel", ["Goethe", "Hegel", "Fichte", "Schelling"]),
                   ("Bertrand Russell", ["Gottlob Frege", "Giuseppe Peano", "Bertrand Russell", "Kurt Gödel"]),
                   ("Kepler", ["Kepler", "Galilée", "Descartes", "Huygens"]),
                   ("Descartes", ["Pascal", "Leibniz", "Spinoza", "Descartes"]),
                   ("Benjamin Franklin", ["Thomas Jefferson", "Benjamin Franklin", "George Washington", "John Adams"]),
                   ("Mozart", ["Haydn", "Beethoven", "Mozart", "Schubert"]),
                   ("Michel-Ange", ["Michel-Ange", "Raphaël", "Léonard de Vinci", "Donatello"]),
                   ("Edison", ["Nikola Tesla", "Guglielmo Marconi", "Samuel Morse", "Edison"]),
                   ("Kant", ["Hegel", "Kant", "Fichte", "Leibniz"]),
                   ("Louis XIV", ["Louis XIV", "Henri IV", "Louis XV", "Napoléon"])]:
    anec = SUBST.get(nom, A[nom])
    assert nom.split()[-1].lower() not in anec.lower(), nom
    q(T, f"Le mage l'a très bien connu : « {anec} » De qui parle-t-il ?", choix, choix.index(nom),
      f"Le mage parlait de {nom}.", S[nom])

assert len({x["id"] for x in Q}) == len(Q), "identifiants en double"
for x in Q:
    assert len(x["question"]) <= 300, (x["id"], len(x["question"]))
    assert 2 <= len(x["choix"]) <= 10 and all(len(c) <= 55 for c in x["choix"]), (x["id"], [c for c in x["choix"] if len(c) > 55])
    assert len(set(x["choix"])) == len(x["choix"])
json.dump({"_aide": "Banque du quiz quotidien. 'bonne' = position de la bonne réponse dans 'choix', en comptant à partir de 0. Question : 300 caractères au plus ; chaque choix : 55 au plus (limites de Discord).", "questions": Q},
          open(sys.argv[1], "w"), ensure_ascii=False, indent=2)
import collections; print(len(Q), collections.Counter(x["theme"] for x in Q))
