"""Ajoute à quiz.json les banques des salons thématiques et régénère quiz-relecture.md.

Lancement : python generer_quiz_salons.py <dossier du bot>
Les questions existantes sans rubrique (celles de #général) reçoivent la rubrique « general » et
sont conservées telles quelles ; les rubriques thématiques ci-dessous sont remplacées à chaque lancement.
"""
import json
import sys
from pathlib import Path

DOSSIER = Path(sys.argv[1])
Q = []
PREFIXES = {"sciences": "sci", "economie": "eco", "societe": "soc", "arts": "art"}


def q(rubrique, theme, question, choix, bonne, explication, source):
    n = len([x for x in Q if x["rubrique"] == rubrique]) + 1
    Q.append(dict(id=f"{PREFIXES[rubrique]}-{n:02d}", rubrique=rubrique, theme=theme, question=question,
                  choix=choix, bonne=bonne, explication=explication, source=source))


# ---------------------------------------------------------------- santé-sciences
R = "sciences"
q(R, "Médecine", "En 1847, à la maternité de l'Hôpital général de Vienne, qui impose le lavage des mains au chlorure de chaux et fait chuter la mortalité par fièvre puerpérale ?",
  ["Ignác Semmelweis", "Joseph Lister", "Louis Pasteur", "Robert Koch"], 0,
  "Dans la première clinique, tenue par des médecins venant de la salle de dissection, la mortalité passe de plus de 18 % en avril 1847 à environ 2 % dès l'été. Semmelweis ne publie sa doctrine qu'en 1861 et meurt sans l'avoir fait admettre ; la théorie des germes viendra après lui.",
  "Semmelweis, Die Ätiologie, der Begriff und die Prophylaxis des Kindbettfiebers, 1861")
q(R, "Médecine", "En 1747, à bord du HMS Salisbury, un chirurgien compare six traitements du scorbut sur douze marins : c'est l'un des premiers essais cliniques comparatifs. Qui l'a conduit ?",
  ["James Lind", "Edward Jenner", "William Harvey", "John Hunter"], 0,
  "Lind répartit douze malades en six paires ; les deux marins qui reçoivent deux oranges et un citron par jour se rétablissent bien plus vite que les autres. Il publie le résultat en 1753, mais la Royal Navy n'adopte le jus de citron qu'en 1795.",
  "Lind, A Treatise of the Scurvy, Édimbourg, 1753")
q(R, "Épidémiologie", "En 1854, John Snow identifie la source d'une épidémie de choléra dans le quartier de Soho, à Londres. Laquelle ?",
  ["La pompe de Broad Street", "Les miasmes de la Tamise", "Le lait d'une laiterie", "Les égouts de Westminster"], 0,
  "Snow cartographie les décès autour de la pompe et en fait retirer la poignée ; il défend contre la théorie miasmatique l'idée d'une transmission par l'eau. Son étude des compagnies d'eau de Londres est un modèle d'« expérience naturelle ».",
  "Snow, On the Mode of Communication of Cholera, 2e éd., Londres, 1855")
q(R, "Biologie", "Quelle expérience de 1952, menée sur des bactériophages marqués au phosphore et au soufre radioactifs, établit que l'information génétique est portée par l'ADN et non par les protéines ?",
  ["Celle de Hershey et Chase", "Celle d'Avery, MacLeod et McCarty", "Celle de Griffith", "Celle de Meselson et Stahl"], 0,
  "Le phosphore (présent dans l'ADN) entre dans la bactérie, le soufre (présent dans les protéines) reste à l'extérieur. Avery l'avait montré dès 1944 sur le pneumocoque, mais sans convaincre ; Meselson et Stahl (1958) établissent la réplication semi-conservative.",
  "Hershey et Chase, Journal of General Physiology, 36, 1952, p. 39-56")
q(R, "Biologie", "Qui a obtenu, en mai 1952, le « cliché 51 », diffraction X de l'ADN décisive pour la découverte de la double hélice ?",
  ["Rosalind Franklin et Raymond Gosling", "James Watson et Francis Crick", "Maurice Wilkins", "Linus Pauling"], 0,
  "Le cliché, pris au King's College de Londres, est montré à Watson par Wilkins sans l'accord de Franklin. Il paraît dans Nature le 25 avril 1953, à la suite de l'article de Watson et Crick.",
  "Franklin et Gosling, Nature, 171, 1953, p. 740-741")
q(R, "Génétique", "Combien de paires de bases compte environ un génome humain haploïde, selon la première séquence complète (consortium T2T, 2022) ?",
  ["Environ 3,1 milliards", "Environ 300 millions", "Environ 30 milliards", "Environ 3 millions"], 0,
  "La séquence T2T-CHM13 compte 3,055 milliards de paires de bases, de télomère à télomère, comblant les 8 % restés inaccessibles après le Projet génome humain.",
  "Nurk et al., « The complete sequence of a human genome », Science, 376, 2022, p. 44-53")
q(R, "Génétique", "Combien de gènes codant des protéines le génome humain contient-il environ ?",
  ["Environ 20 000", "Environ 100 000", "Environ 5 000", "Environ 300 000"], 0,
  "On en attendait plus de 100 000 avant le séquençage. L'annotation de T2T-CHM13 en dénombre 19 969 ; la complexité tient pour une grande part à l'épissage alternatif et à la régulation.",
  "International Human Genome Sequencing Consortium, Nature, 431, 2004, p. 931-945 ; Nurk et al., Science, 376, 2022")
q(R, "Physique", "Quelle expérience de 1887, menée à Cleveland avec un interféromètre, ne détecte aucun « vent d'éther » ?",
  ["Celle de Michelson et Morley", "Celle de Fizeau", "Celle de Foucault", "Celle d'Eötvös"], 0,
  "Le résultat nul, d'abord expliqué par la contraction de FitzGerald et Lorentz, trouve son interprétation dans la relativité restreinte (1905), qui se passe de l'éther.",
  "Michelson et Morley, American Journal of Science, 34, 1887, p. 333-345")
q(R, "Physique", "Pour quels travaux Albert Einstein reçoit-il le prix Nobel de physique 1921 ?",
  ["La loi de l'effet photoélectrique", "La relativité restreinte", "La relativité générale", "Le mouvement brownien"], 0,
  "Le comité retient « ses services rendus à la physique théorique, et en particulier sa découverte de la loi de l'effet photoélectrique » (article de 1905 sur les quanta de lumière). La relativité, jugée encore controversée, n'est pas citée. Le prix est remis en 1922.",
  "Fondation Nobel, The Nobel Prize in Physics 1921 ; Pais, « Subtle is the Lord », Oxford UP, 1982")
q(R, "Métrologie", "Depuis le 20 mai 2019, la constante de Planck vaut exactement 6,626 070 15 × 10⁻³⁴ J·s. Quelle unité de base sert-elle ainsi à définir ?",
  ["Le kilogramme", "La seconde", "Le mètre", "Le kelvin"], 0,
  "La révision du SI a abandonné le prototype international en platine iridié (1889) : le kilogramme est désormais fixé par h, avec la seconde et le mètre. La seconde est définie par le césium, le mètre par la vitesse de la lumière, le kelvin par la constante de Boltzmann.",
  "BIPM, Le Système international d'unités, 9e édition, 2019")
q(R, "Chimie", "Qui publie en 1869 une classification périodique laissant des cases vides pour des éléments encore inconnus, dont il prédit les propriétés ?",
  ["Dmitri Mendeleïev", "Lothar Meyer", "Antoine Lavoisier", "John Dalton"], 0,
  "Ses « eka-aluminium » et « eka-silicium » sont identifiés au gallium (Lecoq de Boisbaudran, 1875) et au germanium (Winkler, 1886). Lothar Meyer propose un tableau voisin en 1870, sans prédictions aussi précises.",
  "Mendeleïev, Journal de la Société chimique russe, 1, 1869, p. 60-77 ; Scerri, The Periodic Table, Oxford UP, 2007")
q(R, "Chimie", "Quel chimiste synthétise l'urée en 1828 à partir du cyanate d'ammonium, coup porté au vitalisme ?",
  ["Friedrich Wöhler", "Justus von Liebig", "Marcellin Berthelot", "Jöns Jacob Berzelius"], 0,
  "Wöhler obtient un composé « organique » sans organisme vivant. L'historiographie a toutefois exagéré l'effet immédiat de l'expérience : le vitalisme décline lentement, jusqu'aux synthèses de Berthelot (années 1850-1860).",
  "Wöhler, Annalen der Physik und Chemie, 88, 1828, p. 253-256 ; Brooke, Ambix, 15, 1968, p. 84-114")
q(R, "Chimie", "Combien d'éléments le tableau périodique compte-t-il depuis que l'UICPA a nommé le nihonium, le moscovium, le tennesse et l'oganesson (2016) ?",
  ["118", "112", "126", "104"], 0,
  "La septième période est ainsi complète. L'oganesson (Z = 118), le plus lourd, n'a été observé qu'à quelques atomes.",
  "UICPA, communiqué du 28 novembre 2016 ; Pure and Applied Chemistry, 88, 2016, p. 139-153")
q(R, "Astronomie", "Qui mesure le premier la parallaxe d'une étoile, 61 Cygni, en 1838, donnant enfin la distance d'une étoile ?",
  ["Friedrich Bessel", "Tycho Brahe", "William Herschel", "Edmond Halley"], 0,
  "Environ 0,3 seconde d'arc, soit une dizaine d'années-lumière. L'absence de parallaxe observable avait été l'un des arguments de Tycho Brahe contre l'héliocentrisme.",
  "Bessel, Astronomische Nachrichten, 16, 1839, p. 65-96")
q(R, "Astronomie", "Grâce à quoi Edwin Hubble démontre-t-il, en 1925, que la « nébuleuse » d'Andromède est une galaxie extérieure à la nôtre ?",
  ["Des étoiles céphéides", "Son décalage vers le rouge", "Une mesure de parallaxe", "Une supernova"], 0,
  "La relation période-luminosité des céphéides, établie par Henrietta Leavitt (1912), lui permet d'estimer la distance. Le « Grand Débat » Shapley-Curtis (1920) est ainsi tranché.",
  "Hubble, « A spiral nebula as a stellar system, Messier 31 », Astrophysical Journal, 69, 1929, p. 103-158 ; Leavitt et Pickering, Harvard College Observatory Circular, 173, 1912")
q(R, "Astronomie", "Qu'est Sagittarius A*, imagé en 2022 par l'Event Horizon Telescope ?",
  ["Le trou noir central de la Voie lactée", "Un pulsar binaire", "Un quasar lointain", "Une étoile à neutrons"], 0,
  "Sa masse avoisine quatre millions de masses solaires ; Reinhard Genzel et Andrea Ghez avaient reçu le Nobel 2020 pour l'avoir établie par le mouvement des étoiles voisines.",
  "Event Horizon Telescope Collaboration, Astrophysical Journal Letters, 930, 2022, L12")
q(R, "Mathématiques", "Qui démontre le dernier théorème de Fermat, démonstration publiée en 1995 ?",
  ["Andrew Wiles", "Grigori Perelman", "Terence Tao", "Alexandre Grothendieck"], 0,
  "Wiles démontre une partie de la conjecture de Taniyama-Shimura ; une lacune de la version de 1993 est comblée avec Richard Taylor. Fermat avait noté l'énoncé en marge de son Diophante vers 1637.",
  "Wiles, Annals of Mathematics, 141, 1995, p. 443-551 ; Taylor et Wiles, ibid., p. 553-572")
q(R, "Mathématiques", "Qu'établit le premier théorème d'incomplétude de Gödel (1931) ?",
  ["Une arithmétique cohérente a des énoncés indécidables", "Toute fonction calculable est récursive", "L'hypothèse du continu est fausse", "Les mathématiques sont contradictoires"], 0,
  "Toute théorie cohérente, récursivement axiomatisable et contenant l'arithmétique élémentaire, comporte des énoncés ni démontrables ni réfutables. Le second théorème ajoute qu'elle ne peut démontrer sa propre cohérence.",
  "Gödel, Monatshefte für Mathematik und Physik, 38, 1931, p. 173-198")
q(R, "Mathématiques", "Lequel des sept « problèmes du millénaire » du Clay Mathematics Institute est à ce jour le seul résolu ?",
  ["La conjecture de Poincaré", "L'hypothèse de Riemann", "P contre NP", "Les équations de Navier-Stokes"], 0,
  "Grigori Perelman la démontre en 2002-2003 en prolongeant le flot de Ricci de Hamilton. Il refuse la médaille Fields (2006) puis le prix du Clay Institute (2010).",
  "Perelman, arXiv math/0211159, math/0303109, math/0307245 ; Clay Mathematics Institute, annonce du 18 mars 2010")
q(R, "Mathématiques", "Qui démontre en 1882 la transcendance de π, rendant impossible la quadrature du cercle à la règle et au compas ?",
  ["Ferdinand von Lindemann", "Charles Hermite", "Joseph Liouville", "Georg Cantor"], 0,
  "Lindemann prolonge la méthode par laquelle Hermite avait établi la transcendance de e en 1873. Liouville avait construit les premiers nombres transcendants en 1844.",
  "Lindemann, Mathematische Annalen, 20, 1882, p. 213-225")
q(R, "Médecine", "Quelle pratique Lady Mary Wortley Montagu, rentrée de Constantinople, fait-elle connaître en Angleterre en 1721, avant le vaccin de Jenner ?",
  ["La variolisation", "La vaccination", "La sérothérapie", "La quarantaine"], 0,
  "La variolisation inocule du pus variolique humain et provoque une forme le plus souvent bénigne. Jenner (1796) lui substitue la vaccine (cowpox), bien moins dangereuse ; « vaccin » vient du latin vacca.",
  "Riedel, « Edward Jenner and the history of smallpox and vaccination », Baylor University Medical Center Proceedings, 18, 2005, p. 21-25")
q(R, "Médecine", "Fleming découvre la pénicilline en 1928. Qui en fait, en 1940, un médicament utilisable ?",
  ["Howard Florey et Ernst Chain", "Émile Roux et Louis Pasteur", "Gerhard Domagk", "Selman Waksman"], 0,
  "L'équipe d'Oxford purifie la molécule et en prouve l'efficacité chez la souris infectée. Le Nobel de médecine 1945 réunit Fleming, Florey et Chain. Waksman découvre la streptomycine (1943).",
  "Chain, Florey et al., « Penicillin as a chemotherapeutic agent », The Lancet, 236, 1940, p. 226-228")
q(R, "Médecine", "Quel est le premier sulfamide antibactérien, dont Gerhard Domagk publie l'efficacité en 1935 ?",
  ["Le Prontosil", "Le Salvarsan", "La streptomycine", "L'isoniazide"], 0,
  "Le Prontosil est une prodrogue : l'Institut Pasteur (Tréfouël, Nitti, Bovet) montre la même année que son principe actif est le sulfanilamide. Le Salvarsan, arsenical contre la syphilis, est dû à Ehrlich (1910).",
  "Domagk, Deutsche Medizinische Wochenschrift, 61, 1935, p. 250-253 ; Tréfouël et al., Comptes rendus de la Société de biologie, 120, 1935, p. 756")
q(R, "Biologie", "Quelle théorie Lynn Margulis a-t-elle fait admettre sur l'origine des mitochondries et des chloroplastes ?",
  ["L'endosymbiose", "La panspermie", "L'équilibre ponctué", "Le gène égoïste"], 0,
  "Ces organites descendent de bactéries libres intégrées à une cellule hôte ; ils conservent leur propre ADN, circulaire comme celui des bactéries. L'idée avait été avancée par Mérejkovski (1905) ; son article de 1967 fut refusé par une quinzaine de revues.",
  "Sagan (Margulis), « On the origin of mitosing cells », Journal of Theoretical Biology, 14, 1967, p. 225-274")
q(R, "Biologie", "Qui présente avec Darwin, le 1er juillet 1858 devant la Linnean Society, la théorie de la sélection naturelle ?",
  ["Alfred Russel Wallace", "Jean-Baptiste Lamarck", "Thomas Huxley", "Gregor Mendel"], 0,
  "Wallace, alors dans l'archipel malais, avait envoyé à Darwin un manuscrit exposant la même théorie. Lyell et Hooker organisent une communication commune ; L'Origine des espèces paraît l'année suivante.",
  "Darwin et Wallace, Journal of the Proceedings of the Linnean Society, Zoology, 3, 1858, p. 45-62")
q(R, "Neurosciences", "Le patient « Tan », étudié par Paul Broca en 1861, avait perdu la parole. Où l'autopsie révèle-t-elle sa lésion ?",
  ["Dans la 3e circonvolution frontale gauche", "Dans le lobe occipital droit", "Dans l'hippocampe", "Dans le cervelet"], 0,
  "C'est l'aire de Broca. En 1865, Broca généralise : « nous parlons avec l'hémisphère gauche ». Wernicke décrit en 1874 une aire temporale liée à la compréhension.",
  "Broca, Bulletins de la Société anatomique de Paris, 36, 1861, p. 330-357")
q(R, "Neurosciences", "Le patient H. M. (Henry Molaison), opéré en 1953 des deux lobes temporaux médians, a perdu durablement la capacité de :",
  ["Former de nouveaux souvenirs conscients", "Reconnaître les visages", "Parler", "Percevoir la douleur"], 0,
  "Amnésie antérograde massive, alors que son intelligence et ses apprentissages moteurs (dessin en miroir) restent intacts : c'est l'origine de la distinction entre mémoire déclarative et procédurale, et du rôle de l'hippocampe.",
  "Scoville et Milner, Journal of Neurology, Neurosurgery and Psychiatry, 20, 1957, p. 11-21")
q(R, "Physique", "Quelles expériences du LHC annoncent, le 4 juillet 2012, l'observation du boson de Higgs ?",
  ["ATLAS et CMS", "ALICE et LHCb", "ATLAS et ALICE", "CMS et LHCb"], 0,
  "Les deux grands détecteurs généralistes publient séparément une particule de masse voisine de 125 GeV. Englert et Higgs reçoivent le Nobel de physique 2013 pour le mécanisme prédit en 1964.",
  "ATLAS Collaboration, Physics Letters B, 716, 2012, p. 1-29 ; CMS Collaboration, ibid., p. 30-61")
q(R, "Physique", "Que met en évidence l'expérience de Stern et Gerlach (1922), où un jet d'atomes d'argent se sépare en deux taches ?",
  ["La quantification du moment magnétique", "La charge de l'électron", "La dualité onde-corpuscule", "La vitesse de la lumière"], 0,
  "Un champ magnétique inhomogène sépare le faisceau en deux composantes discrètes, et non en une tache continue. L'interprétation par le spin de l'électron ne vient qu'en 1925 (Uhlenbeck et Goudsmit).",
  "Gerlach et Stern, Zeitschrift für Physik, 9, 1922, p. 349-352")
q(R, "Physique", "Qui mesure la charge de l'électron par l'expérience de la goutte d'huile (1909-1913) ?",
  ["Robert Millikan", "J. J. Thomson", "Ernest Rutherford", "Niels Bohr"], 0,
  "Les charges observées sont toutes des multiples entiers d'une charge élémentaire. Ses carnets montrent qu'il a écarté des mesures jugées défectueuses, point longtemps débattu par les historiens.",
  "Millikan, Physical Review, 2, 1913, p. 109-143 ; Holton, Historical Studies in the Physical Sciences, 9, 1978, p. 161-224")
q(R, "Épidémiologie", "Qui lance en 1951 la cohorte des médecins britanniques qui établit le lien entre tabac et cancer du poumon ?",
  ["Richard Doll et Austin Bradford Hill", "John Snow et William Farr", "Archibald Cochrane", "Ancel Keys"], 0,
  "Environ 40 000 médecins sont suivis ; les premiers résultats paraissent en 1954 et le suivi dure cinquante ans. Bradford Hill formule en 1965 ses critères de causalité.",
  "Doll et Hill, British Medical Journal, 1, 1954, p. 1451-1455 ; Doll et al., BMJ, 328, 2004, p. 1519")
q(R, "Médecine", "Selon Stanley Prusiner (Nobel 1997), quel est l'agent de la maladie de Creutzfeldt-Jakob et de l'encéphalopathie spongiforme bovine ?",
  ["Un prion", "Un virus lent", "Un rétrovirus", "Une bactérie intracellulaire"], 0,
  "Une protéine mal repliée qui impose sa conformation aux protéines normales, sans acide nucléique : hypothèse hétérodoxe en 1982, aujourd'hui établie.",
  "Prusiner, « Novel proteinaceous infectious particles cause scrapie », Science, 216, 1982, p. 136-144")
q(R, "Chimie", "Qui détermine par cristallographie aux rayons X la structure de la pénicilline (1945) et de la vitamine B12 (1956) ?",
  ["Dorothy Crowfoot Hodgkin", "Rosalind Franklin", "Marie Curie", "Linus Pauling"], 0,
  "Prix Nobel de chimie 1964. Elle résout aussi la structure de l'insuline en 1969, après trente-quatre ans de travail.",
  "Fondation Nobel, The Nobel Prize in Chemistry 1964 ; Hodgkin et al., Nature, 178, 1956, p. 64-66")
q(R, "Génétique", "À qui est décerné le prix Nobel de chimie 2020 pour l'outil d'édition du génome CRISPR-Cas9 ?",
  ["Emmanuelle Charpentier et Jennifer Doudna", "Feng Zhang et George Church", "Craig Venter", "Francisco Mojica"], 0,
  "Leur article de 2012 montre que Cas9, guidée par un ARN, coupe l'ADN à l'endroit voulu. Francisco Mojica avait identifié les répétitions CRISPR dans les années 1990 ; Feng Zhang les applique aux cellules humaines (2013).",
  "Jinek et al., Science, 337, 2012, p. 816-821 ; Fondation Nobel, The Nobel Prize in Chemistry 2020")

# ---------------------------------------------------------------- économie
R = "economie"
q(R, "Pensée économique", "Qui formule la loi des avantages comparatifs à partir de l'exemple du drap anglais et du vin portugais ?",
  ["David Ricardo", "Adam Smith", "John Stuart Mill", "Jean-Baptiste Say"], 0,
  "Même si le Portugal produit les deux biens à moindre coût, chacun gagne à se spécialiser là où son avantage relatif est le plus grand. Smith ne raisonnait qu'en avantages absolus.",
  "Ricardo, Des principes de l'économie politique et de l'impôt, 1817, chap. VII")
q(R, "Pensée économique", "Combien de fois l'expression « main invisible » figure-t-elle dans la Richesse des nations (1776) ?",
  ["Une seule fois", "Une dizaine de fois", "Jamais", "Plus de cinquante fois"], 0,
  "Livre IV, chap. 2, à propos du négociant qui préfère l'industrie nationale. Smith l'emploie aussi une fois dans la Théorie des sentiments moraux (1759) et une fois dans son Histoire de l'astronomie. Sa place centrale est une construction de lecteurs ultérieurs.",
  "Smith, Wealth of Nations, IV.ii.9 ; Theory of Moral Sentiments, IV.i.10 ; Rothschild, Economic Sentiments, Harvard UP, 2001, chap. 5")
q(R, "Pensée économique", "À qui attribue-t-on la « loi des débouchés », résumée plus tard par la formule « l'offre crée sa propre demande » ?",
  ["Jean-Baptiste Say", "John Maynard Keynes", "Thomas Malthus", "Simonde de Sismondi"], 0,
  "La formule n'est pas de Say : c'est Keynes qui résume ainsi sa loi, pour la réfuter, dans la Théorie générale. Malthus et Sismondi contestaient déjà, de son vivant, l'impossibilité d'une surproduction générale.",
  "Say, Traité d'économie politique, 1803 (chapitre « Des débouchés », remanié en 1814) ; Keynes, Théorie générale, 1936, chap. 2")
q(R, "Macroéconomie", "La courbe originale d'A. W. Phillips (1958) relie le taux de chômage au Royaume-Uni à :",
  ["La croissance des salaires nominaux", "L'inflation des prix", "La croissance du PIB", "Le taux d'intérêt"], 0,
  "Phillips étudie les salaires de 1861 à 1957. C'est Samuelson et Solow (1960) qui la transposent à l'inflation des prix et en font un menu de politique économique.",
  "Phillips, Economica, 25, 1958, p. 283-299 ; Samuelson et Solow, American Economic Review, 50, 1960, p. 177-194")
q(R, "Macroéconomie", "Qui oppose en 1968, avec Edmund Phelps, le « taux de chômage naturel » à l'idée d'un arbitrage durable entre inflation et chômage ?",
  ["Milton Friedman", "Robert Lucas", "Paul Samuelson", "Friedrich Hayek"], 0,
  "Une fois les anticipations ajustées, la courbe de Phillips de long terme est verticale. La stagflation des années 1970 a paru leur donner raison.",
  "Friedman, « The role of monetary policy », American Economic Review, 58, 1968, p. 1-17 ; Phelps, Economica, 34, 1967, p. 254-281")
q(R, "Macroéconomie", "Que soutient la « critique de Lucas » (1976) ?",
  ["Les paramètres estimés changent avec la politique", "La monnaie est neutre à court terme", "Les marchés financiers sont inefficients", "Le chômage est toujours volontaire"], 0,
  "Les modèles économétriques estimés sur le passé ne peuvent évaluer une politique nouvelle, car les agents modifient leurs anticipations et leurs comportements. D'où la recherche de modèles « micro-fondés ».",
  "Lucas, « Econometric policy evaluation: a critique », Carnegie-Rochester Conference Series on Public Policy, 1, 1976, p. 19-46")
q(R, "Pensée économique", "Quelle théorie résout le « paradoxe de l'eau et du diamant » posé par Adam Smith ?",
  ["L'utilité marginale", "La valeur-travail", "Le coût de production", "La rente différentielle"], 0,
  "L'eau est très utile au total, mais abondante : la dernière unité vaut peu. Le diamant, rare, a une utilité marginale élevée. La distinction entre valeur d'usage et valeur d'échange restait chez Smith sans solution satisfaisante.",
  "Smith, Wealth of Nations, I.iv.13 ; Jevons, The Theory of Political Economy, 1871")
q(R, "Pensée économique", "Quels auteurs fondent presque simultanément, entre 1871 et 1874, la « révolution marginaliste » ?",
  ["Jevons, Menger et Walras", "Smith, Ricardo et Mill", "Marshall, Pigou et Keynes", "Quesnay, Turgot et Say"], 0,
  "Trois travaux indépendants, à Manchester, Vienne et Lausanne. Gossen (1854) les avait devancés sans être lu.",
  "Jevons, The Theory of Political Economy, 1871 ; Menger, Grundsätze der Volkswirtschaftslehre, 1871 ; Walras, Éléments d'économie politique pure, 1874")
q(R, "Pensée économique", "Qui conçoit en 1758 le Tableau économique, première représentation du circuit économique ?",
  ["François Quesnay", "Turgot", "Richard Cantillon", "Le marquis de Mirabeau"], 0,
  "Médecin de Louis XV et chef de file des physiocrates, Quesnay figure la circulation entre classe productive (agriculteurs), propriétaires et classe « stérile ». Marx y voit l'une des idées les plus géniales de l'économie politique.",
  "Quesnay, Tableau économique, Versailles, 1758 ; Marx, Théories sur la plus-value, t. I, chap. 6")
q(R, "Microéconomie", "Selon le « théorème de Coase », si les coûts de transaction sont nuls, l'allocation efficace des ressources :",
  ["Ne dépend pas de l'attribution des droits", "Exige une taxe pigouvienne", "Requiert une intervention publique", "Est toujours impossible"], 0,
  "La négociation privée suffit alors à internaliser les externalités. Coase n'a jamais énoncé de « théorème » (le mot est de Stigler) ; sa thèse porte au contraire sur l'importance des coûts de transaction réels.",
  "Coase, « The problem of social cost », Journal of Law and Economics, 3, 1960, p. 1-44 ; Stigler, The Theory of Price, 1966")
q(R, "Microéconomie", "Le « marché des lemons » de George Akerlof (1970), où les voitures d'occasion défectueuses chassent les bonnes, illustre :",
  ["La sélection adverse", "L'aléa moral", "Le passager clandestin", "La tragédie des communs"], 0,
  "L'asymétrie d'information, avant la transaction, fait baisser le prix moyen et sortir les bons vendeurs, jusqu'à la disparition possible du marché. Nobel 2001 avec Spence et Stiglitz.",
  "Akerlof, Quarterly Journal of Economics, 84, 1970, p. 488-500")
q(R, "Économie institutionnelle", "Qu'a montré Elinor Ostrom, première femme lauréate du prix d'économie en mémoire d'Alfred Nobel (2009) ?",
  ["Des communautés gèrent durablement des communs", "Seule la privatisation sauve les communs", "L'État doit gérer toute ressource commune", "Les communs sont voués à disparaître"], 0,
  "Pêcheries, forêts, systèmes d'irrigation : elle identifie huit principes de conception d'institutions durables, contre l'alternative marché-État tirée de Hardin (1968).",
  "Ostrom, Governing the Commons, Cambridge UP, 1990")
q(R, "Choix social", "Sur quoi porte le théorème d'impossibilité de Kenneth Arrow (1951) ?",
  ["L'agrégation des préférences individuelles", "L'existence de l'équilibre général", "Le commerce international", "Les marchés de l'assurance"], 0,
  "Aucune règle d'agrégation de préférences ordinales (au moins trois options) ne satisfait à la fois l'unanimité, l'indépendance des options non pertinentes et l'absence de dictateur. Condorcet avait décrit un paradoxe voisin en 1785.",
  "Arrow, Social Choice and Individual Values, Wiley, 1951 ; Condorcet, Essai sur l'application de l'analyse…, 1785")
q(R, "Microéconomie", "Qui démontre en 1954 l'existence d'un équilibre général concurrentiel ?",
  ["Kenneth Arrow et Gérard Debreu", "Léon Walras et Vilfredo Pareto", "John Hicks et Paul Samuelson", "John Nash et John Harsanyi"], 0,
  "Walras avait posé le système (1874) sans pouvoir prouver l'existence d'une solution ; Arrow et Debreu y parviennent par des théorèmes de point fixe.",
  "Arrow et Debreu, Econometrica, 22, 1954, p. 265-290")
q(R, "Inégalités", "Selon l'hypothèse de Simon Kuznets (1955), au cours du développement, les inégalités de revenu tendent à :",
  ["Croître, puis décroître", "Décroître continûment", "Croître continûment", "Rester stables"], 0,
  "La « courbe en U inversé ». Kuznets la présentait lui-même comme spéculative, fondée sur peu de données ; la remontée des inégalités depuis les années 1980 l'a fragilisée.",
  "Kuznets, « Economic growth and income inequality », American Economic Review, 45, 1955, p. 1-28")
q(R, "Inégalités", "Par quelle inégalité Thomas Piketty résume-t-il la dynamique de concentration des patrimoines dans Le Capital au XXIe siècle ?",
  ["r > g", "i > π", "S > I", "Y > C"], 0,
  "Quand le rendement du capital (r) excède durablement le taux de croissance (g), les patrimoines hérités croissent plus vite que la production et les revenus.",
  "Piketty, Le Capital au XXIe siècle, Seuil, 2013")
q(R, "Histoire économique", "Quand Richard Nixon suspend-il la convertibilité du dollar en or, mettant fin au système de Bretton Woods ?",
  ["Le 15 août 1971", "Le 22 juillet 1944", "Le 19 mars 1973", "Le 8 janvier 1976"], 0,
  "La suspension est annoncée comme temporaire. Le flottement généralisé des monnaies s'impose en mars 1973 ; les accords de la Jamaïque (janvier 1976) entérinent la fin du système.",
  "Eichengreen, Globalizing Capital, 2e éd., Princeton UP, 2008, chap. 4")
q(R, "Histoire économique", "Quel plan John Maynard Keynes défend-il à Bretton Woods (1944), écarté au profit du plan White ?",
  ["Une chambre de compensation et le bancor", "Un étalon-or rénové", "Une monnaie unique européenne", "La libre flottaison des changes"], 0,
  "L'International Clearing Union aurait pénalisé aussi bien les excédents que les déficits. Le plan américain impose un dollar convertible en or au centre du système.",
  "Skidelsky, John Maynard Keynes, vol. 3, Macmillan, 2000 ; Steil, The Battle of Bretton Woods, Princeton UP, 2013")
q(R, "Histoire économique", "Au plus fort de l'hyperinflation allemande, en novembre 1923, combien de marks valait un dollar ?",
  ["Environ 4 200 milliards", "Environ 4,2 millions", "Environ 42 000", "Environ 4,2 milliards"], 0,
  "Le 20 novembre 1923, le cours est fixé à 4,2 × 10¹² marks pour un dollar, contre 4,2 en 1914. Le Rentenmark stabilise la monnaie à raison d'un pour mille milliards de marks.",
  "Holtfrerich, Die deutsche Inflation 1914-1923, De Gruyter, 1980 ; Feldman, The Great Disorder, Oxford UP, 1993")
q(R, "Histoire économique", "Quelle loi de 1933 sépare aux États-Unis banques de dépôt et banques d'investissement ?",
  ["La loi Glass-Steagall", "La loi Dodd-Frank", "Le Sherman Act", "La règle Volcker"], 0,
  "C'est le Banking Act de 1933, qui crée aussi la garantie fédérale des dépôts (FDIC). La séparation est abrogée en 1999 par la loi Gramm-Leach-Bliley.",
  "Banking Act of 1933, 48 Stat. 162 ; Gramm-Leach-Bliley Act, 1999")
q(R, "Pensée économique", "Pour Joseph Schumpeter, quel processus constitue « le fait essentiel du capitalisme » ?",
  ["La destruction créatrice", "La baisse du taux de profit", "La demande effective", "La division du travail"], 0,
  "L'innovation de l'entrepreneur détruit sans cesse les structures anciennes pour en créer de nouvelles. Schumpeter prédit pourtant, dans le même livre, la bureaucratisation et le déclin du capitalisme.",
  "Schumpeter, Capitalism, Socialism and Democracy, 1942, chap. VII")
q(R, "Macroéconomie", "De quoi dépend principalement la valeur du multiplicateur keynésien ?",
  ["La propension marginale à consommer", "Le taux d'intérêt", "La masse monétaire", "Le taux de change"], 0,
  "Dans le modèle simple, il vaut 1/(1 – c). L'idée est formulée pour l'emploi par Richard Kahn en 1931, avant d'être reprise par Keynes.",
  "Kahn, Economic Journal, 41, 1931, p. 173-198 ; Keynes, Théorie générale, 1936, chap. 10")
q(R, "Macroéconomie", "Qu'appelle-t-on une « trappe à liquidité » ?",
  ["Taux déjà au plancher, la monnaie n'agit plus", "Une inflation devenue incontrôlable", "Des banques à court de réserves", "Une monnaie qui circule trop vite"], 0,
  "Lorsque le taux d'intérêt est au voisinage de zéro, la création monétaire est thésaurisée sans relancer la dépense. Krugman relance la notion à propos du Japon des années 1990.",
  "Keynes, Théorie générale, 1936, chap. 15 ; Krugman, Brookings Papers on Economic Activity, 1998, n° 2, p. 137-205")
q(R, "Croissance", "Dans le modèle de Robert Solow (1956), d'où provient à long terme la croissance du PIB par tête ?",
  ["Du progrès technique", "De l'épargne", "De la croissance démographique", "De l'accumulation du capital"], 0,
  "Les rendements décroissants du capital conduisent à un état stationnaire ; seul un progrès technique, exogène dans le modèle, entretient la croissance. Son étude de 1957 attribue l'essentiel de la croissance américaine à ce « résidu ».",
  "Solow, Quarterly Journal of Economics, 70, 1956, p. 65-94 ; Review of Economics and Statistics, 39, 1957, p. 312-320")
q(R, "Macroéconomie", "Que décrit la « loi d'Okun » (1962) ?",
  ["Croissance et chômage varient en sens inverse", "Prix et quantités demandées varient en sens inverse", "La part des salaires est constante", "Les prix suivent la masse monétaire"], 0,
  "Okun estime qu'aux États-Unis, un point de chômage en plus correspond à environ trois points de production en moins par rapport au potentiel. Le coefficient varie selon les pays et les périodes.",
  "Okun, « Potential GNP: its measurement and significance », Proceedings of the Business and Economic Statistics Section, ASA, 1962, p. 98-104")
q(R, "Commerce international", "Le « paradoxe de Leontief » (1953) : les exportations américaines s'avèrent plus intensives en :",
  ["Travail qu'en capital", "Capital qu'en travail", "Terres qu'en capital", "Énergie qu'en travail"], 0,
  "Contre la prédiction du modèle Heckscher-Ohlin pour le pays le mieux doté en capital. Leontief l'explique par la productivité supérieure du travail américain.",
  "Leontief, Proceedings of the American Philosophical Society, 97, 1953, p. 332-349")
q(R, "Macroéconomie", "Le « triangle d'incompatibilité » de Mundell : un pays ne peut avoir à la fois des changes fixes, une politique monétaire autonome et :",
  ["La libre circulation des capitaux", "Un budget équilibré", "Le plein-emploi", "Le libre-échange des biens"], 0,
  "Il doit renoncer à l'un des trois. La zone euro a sacrifié l'autonomie monétaire ; la Chine a longtemps restreint les mouvements de capitaux.",
  "Mundell, Canadian Journal of Economics and Political Science, 29, 1963, p. 475-485 ; Obstfeld, Shambaugh et Taylor, Review of Economics and Statistics, 87, 2005, p. 423-438")
q(R, "Économie comportementale", "Qui reçoit en 2002 le prix d'économie pour la « théorie des perspectives », élaborée avec Amos Tversky, mort en 1996 ?",
  ["Daniel Kahneman", "Richard Thaler", "Herbert Simon", "Robert Shiller"], 0,
  "Les pertes pèsent plus que les gains de même montant, et les probabilités sont pondérées de façon non linéaire. Kahneman est psychologue de formation ; Thaler est récompensé en 2017.",
  "Kahneman et Tversky, « Prospect theory », Econometrica, 47, 1979, p. 263-291")
q(R, "Économétrie", "Quelle étude de David Card et Alan Krueger (1994) conteste l'effet négatif d'une hausse du salaire minimum sur l'emploi ?",
  ["Fast-foods du New Jersey et de Pennsylvanie", "Filatures de Manchester", "Mines des Appalaches", "Restaurants de Seattle"], 0,
  "Le New Jersey relève son salaire minimum en 1992, la Pennsylvanie voisine non : l'emploi ne baisse pas dans les fast-foods du premier. Méthode des doubles différences ; Card reçoit le prix 2021 pour ces « expériences naturelles ».",
  "Card et Krueger, American Economic Review, 84, 1994, p. 772-793")
q(R, "Monnaie", "Sur quoi porte le « dilemme de Triffin » (1960) ?",
  ["La monnaie de réserve internationale", "La dette publique", "Le salaire minimum", "Le prix du pétrole"], 0,
  "Pour fournir des liquidités au monde, les États-Unis doivent être en déficit extérieur, ce qui mine à terme la confiance dans la convertibilité du dollar en or.",
  "Triffin, Gold and the Dollar Crisis, Yale UP, 1960")
q(R, "Monnaie", "Que dit la « loi de Gresham » ?",
  ["La mauvaise monnaie chasse la bonne", "La bonne monnaie chasse la mauvaise", "Les prix suivent le stock d'or", "L'argent finit toujours par disparaître"], 0,
  "À valeur légale égale, on thésaurise ou exporte la pièce au métal le plus précieux et l'on dépense la plus faible. Le principe se trouve déjà chez Oresme et Copernic (1526) ; le nom est donné par Macleod en 1858.",
  "Macleod, The Elements of Political Economy, 1858 ; Copernic, Monetae cudendae ratio, 1526")
q(R, "Pensée économique", "Qui formule la « loi d'airain des salaires » ?",
  ["Ferdinand Lassalle", "Karl Marx", "David Ricardo", "Thomas Malthus"], 0,
  "Les salaires tendraient vers le minimum de subsistance. Lassalle s'inspire de Ricardo et Malthus ; Marx rejette la formule dans sa Critique du programme de Gotha (1875).",
  "Lassalle, Offenes Antwortschreiben, 1863 ; Marx, Kritik des Gothaer Programms, 1875")
q(R, "Pensée économique", "Qui ouvre en 1920 le débat sur l'impossibilité du calcul économique en régime socialiste ?",
  ["Ludwig von Mises", "Friedrich Hayek", "Oskar Lange", "Joseph Schumpeter"], 0,
  "Sans propriété privée des moyens de production, pas de prix de marché pour eux, donc pas de calcul rationnel. Lange répond par un « socialisme de marché » (1936) ; Hayek déplace la question vers la dispersion de la connaissance (1945).",
  "Mises, Archiv für Sozialwissenschaft und Sozialpolitik, 47, 1920, p. 86-121 ; Hayek, American Economic Review, 35, 1945, p. 519-530")

# ---------------------------------------------------------------- société, humanités, histoire
R = "societe"
q(R, "Sociologie", "Dans Le Suicide (1897), Émile Durkheim constate un taux de suicide plus élevé chez :",
  ["Les protestants que chez les catholiques", "Les catholiques que chez les protestants", "Les mariés que chez les célibataires", "Les femmes que chez les hommes"], 0,
  "Il l'explique par une moindre intégration religieuse : c'est le suicide « égoïste ». Le livre est un acte fondateur de la sociologie comme science des faits sociaux, à partir de statistiques.",
  "Durkheim, Le Suicide, Alcan, 1897, livre II, chap. 2")
q(R, "Sociologie", "Selon Max Weber, quel trait du calvinisme a favorisé l'esprit du capitalisme ?",
  ["La doctrine de la prédestination", "Le culte des saints", "Le célibat des clercs", "L'interdiction de l'usure"], 0,
  "L'angoisse du salut pousse à chercher dans la réussite professionnelle méthodique un signe d'élection, sans jouissance des richesses : l'« ascèse intramondaine ».",
  "Weber, « Die protestantische Ethik und der Geist des Kapitalismus », Archiv für Sozialwissenschaft und Sozialpolitik, 20-21, 1904-1905")
q(R, "Sociologie", "Quelle notion Pierre Bourdieu emploie-t-il pour désigner les dispositions durables intériorisées par l'individu ?",
  ["L'habitus", "L'anomie", "L'idéal-type", "Le fait social"], 0,
  "Le mot vient de la scolastique (traduction de l'hexis d'Aristote) et de Mauss. L'anomie est de Durkheim, l'idéal-type de Weber.",
  "Bourdieu, Esquisse d'une théorie de la pratique, Droz, 1972 ; Le Sens pratique, Minuit, 1980 ; Mauss, « Les techniques du corps », 1936")
q(R, "Anthropologie", "Quelles sont les trois obligations décrites par Marcel Mauss dans l'Essai sur le don (1925) ?",
  ["Donner, recevoir, rendre", "Produire, échanger, consommer", "Prier, combattre, travailler", "Naître, s'unir, mourir"], 0,
  "Du potlatch aux îles Trobriand, le don est un « fait social total » qui oblige. « Prier, combattre, travailler » est le schéma des trois ordres, chez Adalbéron de Laon et Dumézil.",
  "Mauss, « Essai sur le don », L'Année sociologique, nouvelle série, t. 1, 1923-1924 (paru en 1925)")
q(R, "Anthropologie", "Pour Claude Lévi-Strauss, la prohibition de l'inceste est universelle parce qu'elle fonde :",
  ["L'échange matrimonial entre groupes", "La santé génétique des enfants", "L'autorité paternelle", "La propriété héréditaire"], 0,
  "Interdire une femme à son groupe, c'est la rendre disponible pour un autre : la règle marque le passage de la nature à la culture et organise l'alliance.",
  "Lévi-Strauss, Les Structures élémentaires de la parenté, PUF, 1949, chap. I-II")
q(R, "Anthropologie", "Quel terrain Bronisław Malinowski étudie-t-il dans Les Argonautes du Pacifique occidental (1922) ?",
  ["Les îles Trobriand", "Les îles Samoa", "Les Nuer du Soudan", "L'île de Bali"], 0,
  "Il y décrit la kula, circuit d'échange cérémoniel de colliers et de bracelets. L'ouvrage fonde la méthode de l'observation participante. Samoa est le terrain de Margaret Mead, les Nuer celui d'Evans-Pritchard.",
  "Malinowski, Argonauts of the Western Pacific, Routledge, 1922")
q(R, "Histoire médiévale", "Entre qui le traité de Verdun (843) partage-t-il l'Empire carolingien ?",
  ["Les trois fils de Louis le Pieux", "Les fils de Charlemagne", "Les fils de Clovis", "Charles Martel et ses fils"], 0,
  "Lothaire reçoit la Francie médiane et le titre impérial, Louis le Germanique la Francie orientale, Charles le Chauve la Francie occidentale. L'année précédente, les serments de Strasbourg sont le plus ancien texte conservé en langue romane.",
  "Annales de Saint-Bertin, année 843 ; Nithard, Histoire des fils de Louis le Pieux, III, 5")
q(R, "Histoire médiévale", "Quel empereur meurt lors de la prise de Constantinople par Mehmed II, le 29 mai 1453 ?",
  ["Constantin XI Paléologue", "Manuel II Paléologue", "Basile II", "Justinien II"], 0,
  "Dernier empereur byzantin, mort en combattant ; son corps n'a jamais été identifié avec certitude, ce qui a nourri la légende de « l'empereur de marbre ».",
  "Runciman, The Fall of Constantinople 1453, Cambridge UP, 1965")
q(R, "Histoire ancienne", "Qui le général romain Aetius affronte-t-il en 451 à la bataille des Champs Catalauniques ?",
  ["Attila", "Alaric", "Genséric", "Odoacre"], 0,
  "Aetius, allié aux Wisigoths de Théodoric Ier (qui y meurt), arrête l'invasion hunnique de la Gaule. Alaric prend Rome en 410, Genséric en 455 ; Odoacre dépose le dernier empereur d'Occident en 476.",
  "Jordanès, Getica, XXXVI-XLI ; Heather, The Fall of the Roman Empire, Macmillan, 2005")
q(R, "Histoire moderne", "Qui prépare le décret du 27 avril 1848 abolissant l'esclavage dans les colonies françaises ?",
  ["Victor Schœlcher", "L'abbé Grégoire", "Toussaint Louverture", "Condorcet"], 0,
  "Sous-secrétaire d'État à la Marine du gouvernement provisoire, Schœlcher préside la commission d'abolition. Une première abolition, votée le 4 février 1794, avait été annulée par Bonaparte en 1802.",
  "Décret du 27 avril 1848 ; Schmidt, Abolitionnistes de l'esclavage et réformateurs des colonies, Karthala, 2000")
q(R, "Histoire médiévale", "Quelle ville est le centre principal de la Hanse, la ligue des cités marchandes de la Baltique ?",
  ["Lübeck", "Hambourg", "Brême", "Dantzig"], 0,
  "Lübeck accueille la Diète hanséatique (Hansetag) à partir de 1356. Le réseau s'étend de Londres à Novgorod.",
  "Dollinger, La Hanse (XIIe-XVIIe siècles), Aubier, 1964")
q(R, "Relations internationales", "En quelle année les traités de Westphalie mettent-ils fin à la guerre de Trente Ans ?",
  ["1648", "1555", "1713", "1815"], 0,
  "Traités d'Osnabrück et de Münster. Leur rôle de fondateur du système des États souverains, devenu un lieu commun des relations internationales, est contesté par les historiens.",
  "Osiander, « Sovereignty, international relations, and the Westphalian myth », International Organization, 55, 2001, p. 251-287")
q(R, "Science politique", "Qui formule la « loi d'airain de l'oligarchie », d'après l'étude du Parti social-démocrate allemand ?",
  ["Robert Michels", "Vilfredo Pareto", "Gaetano Mosca", "Max Weber"], 0,
  "« Qui dit organisation dit oligarchie » : même un parti démocratique produit une élite dirigeante qui se perpétue. Michels finira rallié au fascisme italien.",
  "Michels, Zur Soziologie des Parteiwesens in der modernen Demokratie, 1911")
q(R, "Science politique", "Selon la « loi de Duverger », le scrutin majoritaire uninominal à un tour tend à produire :",
  ["Le bipartisme", "Le multipartisme", "Un parti dominant", "L'instabilité gouvernementale"], 0,
  "Effet mécanique (sous-représentation des tiers partis) et effet psychologique (vote utile). Les exceptions (Canada, Inde) ont conduit à ne plus y voir qu'une tendance.",
  "Duverger, Les Partis politiques, Armand Colin, 1951 ; Riker, American Political Science Review, 76, 1982, p. 753-766")
q(R, "Science politique", "Quels sont les trois types purs de domination légitime selon Max Weber ?",
  ["Légale, traditionnelle, charismatique", "Monarchique, aristocratique, démocratique", "Militaire, religieuse, économique", "Autoritaire, totalitaire, libérale"], 0,
  "La légitimité repose sur la croyance en la légalité des règles, en la sainteté des traditions ou en la valeur exceptionnelle d'une personne. La deuxième proposition est la typologie antique des régimes.",
  "Weber, Wirtschaft und Gesellschaft, 1922, Ire partie, chap. III")
q(R, "Linguistique", "Pour Ferdinand de Saussure, le lien qui unit le signifiant au signifié est :",
  ["Arbitraire", "Motivé", "Naturel", "Iconique"], 0,
  "Rien dans la suite de sons « s-ö-r » ne la lie à l'idée de « sœur ». Le Cours a été rédigé après la mort de Saussure par Bally et Sechehaye à partir de notes d'étudiants.",
  "Saussure, Cours de linguistique générale, 1916, Ire partie, chap. I")
q(R, "Linguistique", "Qui déchiffre en 1952 le linéaire B, montrant qu'il note une forme archaïque du grec ?",
  ["Michael Ventris", "Jean-François Champollion", "Arthur Evans", "Henry Rawlinson"], 0,
  "Architecte de formation, Ventris s'appuie sur les grilles d'Alice Kober et publie avec John Chadwick. Le linéaire A, plus ancien, reste indéchiffré.",
  "Ventris et Chadwick, « Evidence for Greek dialect in the Mycenaean archives », Journal of Hellenic Studies, 73, 1953, p. 84-103")
q(R, "Linguistique", "Que décrit la « loi de Grimm » ?",
  ["Une mutation des consonnes en germanique", "La palatalisation en latin tardif", "L'accent tonique du sanskrit", "La chute des voyelles finales en français"], 0,
  "Par exemple, le p indo-européen devient f : latin pater, anglais father. Rasmus Rask l'avait observée dès 1818 ; Karl Verner en explique les exceptions en 1875.",
  "Grimm, Deutsche Grammatik, I, 2e éd., 1822 ; Verner, Zeitschrift für vergleichende Sprachforschung, 23, 1877, p. 97-130")
q(R, "Psychologie sociale", "Qu'étudie l'expérience de Stanley Milgram, publiée en 1963 ?",
  ["L'obéissance à l'autorité", "Le conformisme de groupe", "L'effet spectateur", "La dissonance cognitive"], 0,
  "Dans la première version, 26 participants sur 40 administrent la décharge maximale de 450 volts à un comparse. Le conformisme est l'objet de l'expérience d'Asch.",
  "Milgram, « Behavioral study of obedience », Journal of Abnormal and Social Psychology, 67, 1963, p. 371-378")
q(R, "Psychologie sociale", "Dans l'expérience de Solomon Asch sur le conformisme (années 1950), que doivent juger les sujets ?",
  ["La longueur de lignes", "La couleur de cartes", "Le poids d'objets", "Le nombre de points"], 0,
  "Face à des complices unanimes dans l'erreur, les sujets se rallient à la réponse fausse dans environ un tiers des essais ; un seul allié suffit à réduire fortement l'effet.",
  "Asch, « Opinions and social pressure », Scientific American, 193, 1955, p. 31-35")
q(R, "Démographie", "Qu'appelle-t-on la « transition démographique » ?",
  ["La baisse de la mortalité puis de la natalité", "Le baby-boom de l'après-guerre", "L'exode rural massif", "Le vieillissement après une guerre"], 0,
  "Le décalage entre les deux baisses explique la forte croissance intermédiaire. Adolphe Landry en propose le schéma en 1934 (« révolution démographique ») ; Frank Notestein le popularise en 1945.",
  "Landry, La Révolution démographique, Sirey, 1934 ; Chesnais, La Transition démographique, PUF-INED, 1986")
q(R, "Préhistoire", "Où apparaissent les plus anciennes plantes et bêtes domestiquées, vers 9500 av. J.-C. ?",
  ["Au Proche-Orient (Croissant fertile)", "Dans la vallée du Nil", "En Mésoamérique", "Dans la vallée de l'Indus"], 0,
  "Blé, orge, lentilles, puis chèvres et moutons. D'autres foyers indépendants suivent : Chine, Nouvelle-Guinée, Mésoamérique, Andes. L'expression « révolution néolithique » est de Gordon Childe (1936).",
  "Bellwood, First Farmers, Blackwell, 2005 ; Childe, Man Makes Himself, 1936")
q(R, "Historiographie", "Avec qui Lucien Febvre fonde-t-il en 1929 les Annales d'histoire économique et sociale ?",
  ["Marc Bloch", "Fernand Braudel", "Georges Duby", "Jacques Le Goff"], 0,
  "À Strasbourg, contre l'histoire purement politique et événementielle. Bloch, résistant, est fusillé par la Gestapo en 1944. Braudel prend la tête de la revue après Febvre.",
  "Annales d'histoire économique et sociale, 1, 1929 ; Burke, The French Historical Revolution, Polity, 1990")
q(R, "Historiographie", "Quelle notion Fernand Braudel oppose-t-il au « temps court » de l'événement ?",
  ["La longue durée", "Le temps cyclique", "L'histoire immobile", "La fin de l'histoire"], 0,
  "Braudel distingue trois temporalités : l'événement, la conjoncture et la longue durée des structures. « L'histoire immobile » est le titre de la leçon inaugurale de Le Roy Ladurie au Collège de France (1973).",
  "Braudel, « Histoire et sciences sociales. La longue durée », Annales ESC, 13, 1958, p. 725-753")
q(R, "Sociologie", "Qui théorise la « société du risque » dans un livre paru en 1986, l'année de Tchernobyl ?",
  ["Ulrich Beck", "Anthony Giddens", "Niklas Luhmann", "Zygmunt Bauman"], 0,
  "La modernité produit elle-même des risques globaux (nucléaires, écologiques) qui deviennent son principe d'organisation, à côté de la répartition des richesses.",
  "Beck, Risikogesellschaft. Auf dem Weg in eine andere Moderne, Suhrkamp, 1986")
q(R, "Sociologie", "Quel est l'objet de La Distinction (1979) de Pierre Bourdieu ?",
  ["Le goût comme marqueur de classe", "La reproduction par l'école", "Le célibat paysan en Béarn", "Le champ religieux"], 0,
  "Enquête sur les pratiques culturelles : les goûts, en apparence personnels, classent ceux qui les expriment. L'école est l'objet des Héritiers (1964) et de La Reproduction (1970) ; le Béarn, du Bal des célibataires.",
  "Bourdieu, La Distinction. Critique sociale du jugement, Minuit, 1979")
q(R, "Philosophie politique", "Qui distingue, dans un discours de 1819, la liberté des Anciens de celle des Modernes ?",
  ["Benjamin Constant", "Alexis de Tocqueville", "Montesquieu", "Isaiah Berlin"], 0,
  "La première est la participation directe au pouvoir collectif, la seconde la jouissance paisible de l'indépendance privée. Berlin reprend le thème avec les libertés « positive » et « négative » (1958).",
  "Constant, De la liberté des Anciens comparée à celle des Modernes, Athénée royal, 1819 ; Berlin, Two Concepts of Liberty, 1958")
q(R, "Histoire moderne", "En quelle année l'édit de Fontainebleau révoque-t-il l'édit de Nantes ?",
  ["1685", "1661", "1715", "1629"], 0,
  "Louis XIV interdit le culte réformé ; entre 150 000 et 200 000 huguenots fuient vers les Provinces-Unies, l'Angleterre et le Brandebourg. En 1629, la paix d'Alès avait déjà retiré aux protestants leurs places de sûreté.",
  "Garrisson, L'Édit de Nantes et sa révocation, Seuil, 1985")
q(R, "Anthropologie", "Qui distingue les sociétés « froides », qui neutralisent l'histoire, des sociétés « chaudes », qui en font leur moteur ?",
  ["Claude Lévi-Strauss", "Pierre Clastres", "Marcel Mauss", "Margaret Mead"], 0,
  "La distinction, à prendre comme deux pôles et non comme deux classes de sociétés, apparaît dans les entretiens radiophoniques avec Georges Charbonnier.",
  "Charbonnier, Entretiens avec Claude Lévi-Strauss, Plon-Julliard, 1961 ; Lévi-Strauss, La Pensée sauvage, Plon, 1962, chap. VIII")
q(R, "Anthropologie", "Que soutient Pierre Clastres dans La Société contre l'État (1974) ?",
  ["Ces sociétés conjurent un pouvoir séparé", "Ces sociétés n'ont aucune chefferie", "Ce sont des États en germe", "L'économie y domine tout"], 0,
  "Les sociétés amérindiennes ont des chefs, mais sans pouvoir de commandement : elles ne sont pas « sans État » par manque, mais « contre l'État » par refus.",
  "Clastres, La Société contre l'État, Minuit, 1974")
q(R, "Histoire médiévale", "Quelle bataille de 1214 consacre la victoire de Philippe Auguste sur la coalition anglo-impériale ?",
  ["Bouvines", "Crécy", "Poitiers", "Azincourt"], 0,
  "Le 27 juillet 1214, contre l'empereur Otton IV et les alliés de Jean sans Terre. Georges Duby en a fait l'objet d'une étude exemplaire sur la mémoire d'un événement.",
  "Duby, Le Dimanche de Bouvines, Gallimard, 1973")
q(R, "Démographie", "Selon Malthus (1798), la population croît selon une progression … et les subsistances selon une progression … :",
  ["Géométrique / arithmétique", "Arithmétique / géométrique", "Géométrique / géométrique", "Arithmétique / arithmétique"], 0,
  "Sans « obstacles » (misère, vice, puis contrainte morale dans les éditions suivantes), la population double tous les vingt-cinq ans. La révolution agricole et la transition démographique ont démenti le pronostic.",
  "Malthus, An Essay on the Principle of Population, 1798, chap. I-II")

# ---------------------------------------------------------------- arts, culture, jeux
R = "arts"
q(R, "Peinture", "Quel critique forge par moquerie, en 1874, le terme d'« impressionnistes » à propos du tableau de Monet Impression, soleil levant ?",
  ["Louis Leroy", "Émile Zola", "Charles Baudelaire", "Félix Fénéon"], 0,
  "Article paru dans Le Charivari, après la première exposition du groupe chez le photographe Nadar. Baudelaire était mort en 1867 ; Fénéon défendra plus tard le néo-impressionnisme.",
  "Leroy, « L'exposition des impressionnistes », Le Charivari, 25 avril 1874")
q(R, "Peinture", "Qui peint Les Ménines (1656), où l'artiste se représente au travail devant l'infante Marguerite ?",
  ["Diego Velázquez", "Francisco de Goya", "Bartolomé Esteban Murillo", "Francisco de Zurbarán"], 0,
  "Le couple royal n'y apparaît que dans un miroir. Picasso en peint 58 variations en 1957 ; Foucault ouvre Les Mots et les Choses (1966) sur son analyse.",
  "Musée du Prado, inv. P001174 ; Foucault, Les Mots et les Choses, Gallimard, 1966, chap. I")
q(R, "Peinture", "Pourquoi La Cène de Léonard de Vinci (vers 1495-1498) s'est-elle dégradée si tôt ?",
  ["Elle est peinte a secco, non à fresque", "Elle a été bombardée en 1943", "Elle a été peinte à l'encaustique", "Elle a été vernie au XIXe siècle"], 0,
  "Léonard peint à la tempera et à l'huile sur un enduit sec, pour pouvoir reprendre son travail lentement ; la couche picturale adhère mal et s'écaille dès son vivant. Le réfectoire, bombardé en 1943, a épargné le mur protégé.",
  "Brambilla Barcilon et Marani, Leonardo. L'Ultima Cena, Electa, 1999 ; Kemp, Leonardo da Vinci, Oxford UP, 2006")
q(R, "Peinture", "Qui achève en 1432, après la mort de son frère Hubert, le retable de L'Adoration de l'Agneau mystique de Gand ?",
  ["Jan van Eyck", "Rogier van der Weyden", "Hans Memling", "Jérôme Bosch"], 0,
  "L'inscription du cadre attribue la conception à Hubert et l'achèvement à Jan, et date l'œuvre du 6 mai 1432. Le panneau des Juges intègres, volé en 1934, n'a jamais été retrouvé.",
  "Inscription du retable, cathédrale Saint-Bavon de Gand ; Dhanens, Van Eyck: The Ghent Altarpiece, Allen Lane, 1973")
q(R, "Sculpture", "Le Penseur de Rodin, conçu pour le tympan de La Porte de l'Enfer, devait d'abord représenter :",
  ["Dante", "Virgile", "Rodin lui-même", "Orphée"], 0,
  "D'abord appelé Le Poète, il contemple les cercles de La Divine Comédie qui inspirent la porte. Agrandi en 1903-1904, il devient une figure autonome.",
  "Le Normand-Romain, Rodin. La Porte de l'Enfer, Musée Rodin, 2002")
q(R, "Architecture", "Qui conçoit la coupole de Santa Maria del Fiore à Florence, bâtie de 1420 à 1436 sans cintre de bois ?",
  ["Filippo Brunelleschi", "Leon Battista Alberti", "Donato Bramante", "Michel-Ange"], 0,
  "Double coque et briques posées en arêtes de poisson permettent de couvrir plus de 40 mètres de portée. Alberti lui dédie la version italienne de son traité De la peinture (1436).",
  "Vasari, Les Vies, « Filippo Brunelleschi », 1550 ; King, Brunelleschi's Dome, Chatto & Windus, 2000")
q(R, "Architecture", "Qui énonce en 1927 les « cinq points d'une architecture nouvelle » (pilotis, toit-jardin, plan libre, fenêtre en longueur, façade libre) ?",
  ["Le Corbusier", "Walter Gropius", "Ludwig Mies van der Rohe", "Frank Lloyd Wright"], 0,
  "Avec Pierre Jeanneret, à l'occasion de la cité du Weissenhof à Stuttgart. La villa Savoye à Poissy (1928-1931) en est l'application la plus complète.",
  "Le Corbusier et Jeanneret, « Fünf Punkte zu einer neuen Architektur », in Roth, Zwei Wohnhäuser von Le Corbusier und Pierre Jeanneret, Stuttgart, 1927")
q(R, "Musique", "Qui élabore au début des années 1920 la méthode de composition avec douze sons ?",
  ["Arnold Schoenberg", "Alban Berg", "Anton Webern", "Igor Stravinsky"], 0,
  "Les douze demi-tons sont ordonnés en une série dont dérive toute l'œuvre ; la Suite pour piano op. 25 (1921-1923) en est l'une des premières applications. Berg et Webern sont ses élèves ; Stravinsky n'y vient qu'après 1950.",
  "Schoenberg, « Composition with twelve tones », 1941, in Style and Idea, 1950")
q(R, "Musique", "Quelle création provoque un scandale au Théâtre des Champs-Élysées le 29 mai 1913 ?",
  ["Le Sacre du printemps", "Pelléas et Mélisande", "Prélude à l'après-midi d'un faune", "Le Boléro"], 0,
  "Ballet de Stravinsky chorégraphié par Nijinski pour les Ballets russes de Diaghilev. Le chahut visait autant la chorégraphie que la musique.",
  "Taruskin, Stravinsky and the Russian Traditions, University of California Press, 1996")
q(R, "Musique", "Combien de préludes et fugues compte chacun des deux livres du Clavier bien tempéré de Bach ?",
  ["24", "12", "48", "30"], 0,
  "Un prélude et une fugue dans chacune des douze tonalités majeures et mineures. Le premier livre est daté de 1722, le second rassemblé vers 1742. Les Variations Goldberg en comptent trente.",
  "Wolff, Johann Sebastian Bach: The Learned Musician, Norton, 2000")
q(R, "Musique", "Quelle symphonie de Beethoven devait porter le nom de Bonaparte, jusqu'à son sacre impérial ?",
  ["La Troisième, « Héroïque »", "La Cinquième", "La Septième", "La Neuvième"], 0,
  "Selon Ferdinand Ries, Beethoven déchire la page de titre en apprenant le sacre (1804). La partition paraît en 1806 « pour fêter le souvenir d'un grand homme ».",
  "Wegeler et Ries, Biographische Notizen über Ludwig van Beethoven, 1838 ; Solomon, Beethoven, Schirmer, 1977")
q(R, "Littérature", "Qui écrit, vers 1275, la seconde partie, longue de près de 18 000 vers, du Roman de la Rose ?",
  ["Jean de Meun", "Guillaume de Lorris", "Chrétien de Troyes", "Rutebeuf"], 0,
  "Guillaume de Lorris avait laissé vers 1230 un songe allégorique de quelque 4 000 vers. Jean de Meun en fait une somme encyclopédique et satirique, au cœur d'une querelle vers 1400 (Christine de Pizan).",
  "Le Roman de la Rose, éd. Lecoy, Champion, 1965-1970 ; Strubel, introduction à l'éd. Le Livre de Poche, 1992")
q(R, "Littérature", "En 1857, deux procès pour outrage à la morale publique visent Madame Bovary et :",
  ["Les Fleurs du mal", "Les Misérables", "Le Rouge et le Noir", "Nana"], 0,
  "Le même substitut, Ernest Pinard, requiert dans les deux affaires. Flaubert est acquitté en février ; Baudelaire est condamné en août et six poèmes sont retranchés, jusqu'à la révision de 1949.",
  "Leclerc, Crimes écrits. La littérature en procès au XIXe siècle, Plon, 1991")
q(R, "Littérature", "Qui fonde l'Oulipo (Ouvroir de littérature potentielle) avec François Le Lionnais en 1960 ?",
  ["Raymond Queneau", "Georges Perec", "Italo Calvino", "Boris Vian"], 0,
  "Perec y entre en 1967, Calvino en 1973. Les Cent mille milliards de poèmes de Queneau (1961) sont l'une des premières œuvres du groupe.",
  "Oulipo, La Littérature potentielle, Gallimard, 1973")
q(R, "Littérature", "Quelle lettre Georges Perec s'interdit-il dans tout son roman La Disparition (1969) ?",
  ["e", "a", "s", "i"], 0,
  "C'est un lipogramme de près de 300 pages. Les Revenentes (1972) n'emploient au contraire que la voyelle e.",
  "Perec, La Disparition, Denoël, 1969 ; Les Revenentes, Julliard, 1972")
q(R, "Littérature", "Qui publie en 1897 le poème typographique Un coup de dés jamais n'abolira le hasard ?",
  ["Stéphane Mallarmé", "Arthur Rimbaud", "Paul Valéry", "Guillaume Apollinaire"], 0,
  "Paru dans la revue Cosmopolis, le poème distribue les mots sur la double page comme une partition. L'édition voulue par Mallarmé ne paraît qu'en 1914.",
  "Mallarmé, Cosmopolis, mai 1897 ; Œuvres complètes, éd. Marchal, Gallimard, Pléiade, t. I, 1998")
q(R, "Cinéma", "Lequel de ces films ne figurait PAS au programme de la séance des frères Lumière du 28 décembre 1895, au Grand Café ?",
  ["L'Arrivée d'un train en gare de La Ciotat", "La Sortie de l'usine Lumière à Lyon", "Le Jardinier (L'Arroseur arrosé)", "Le Repas de bébé"], 0,
  "Le célèbre film du train n'est projeté qu'à partir de janvier 1896 ; la légende de spectateurs fuyant la salle à sa vue est elle-même douteuse. Le programme du 28 décembre comptait dix films.",
  "Institut Lumière, programme de la séance du 28 décembre 1895 ; Sadoul, Histoire générale du cinéma, t. I, Denoël, 1946 ; Loiperdinger, The Moving Image, 4, 2004, p. 89-118")
q(R, "Cinéma", "Quel film de Dziga Vertov (1929), sans intertitres ni acteurs, est le manifeste du « ciné-œil » ?",
  ["L'Homme à la caméra", "Le Cuirassé Potemkine", "La Grève", "La Terre"], 0,
  "Une journée d'une ville soviétique filmée et montée sous les yeux du spectateur. Le Cuirassé Potemkine et La Grève sont d'Eisenstein, La Terre de Dovjenko.",
  "Vertov, Kino-Eye: The Writings of Dziga Vertov, éd. Michelson, University of California Press, 1984")
q(R, "Cinéma", "Avec qui Lars von Trier signe-t-il à Copenhague, en 1995, le manifeste Dogme 95 ?",
  ["Thomas Vinterberg", "Michael Haneke", "Aki Kaurismäki", "Nicolas Winding Refn"], 0,
  "Le « vœu de chasteté » impose tournage en décors naturels, caméra à l'épaule, son direct, pas de musique ajoutée. Festen (Vinterberg, 1998) est le premier film labellisé.",
  "Dogme 95, manifeste et « vœu de chasteté », Copenhague, 13 mars 1995")
q(R, "Cinéma", "Que montre l'« effet Koulechov » ?",
  ["Le sens d'un plan dépend du plan voisin", "La persistance rétinienne crée le mouvement", "Le son synchrone renforce l'émotion", "La profondeur de champ guide le regard"], 0,
  "Le même gros plan de l'acteur Mosjoukine paraît exprimer la faim, le chagrin ou le désir selon l'image qui suit. L'expérience originale est perdue ; ses reprises expérimentales donnent des résultats discutés.",
  "Koulechov, L'Art du cinéma, 1929 ; Prince et Hensley, « The Kuleshov effect », Cinema Journal, 31, 1992, p. 59-75")
q(R, "Jeux", "Quel programme bat Garry Kasparov, champion du monde en titre, dans un match en six parties en mai 1997 ?",
  ["Deep Blue", "AlphaZero", "Stockfish", "Fritz"], 0,
  "Machine d'IBM évaluant environ 200 millions de positions par seconde, victorieuse 3,5 à 2,5. Kasparov l'avait battue en 1996.",
  "Campbell, Hoane et Hsu, « Deep Blue », Artificial Intelligence, 134, 2002, p. 57-83")
q(R, "Jeux", "Contre quel joueur AlphaGo gagne-t-il quatre parties sur cinq à Séoul en mars 2016 ?",
  ["Lee Sedol", "Ke Jie", "Fan Hui", "Cho Chikun"], 0,
  "Le 37e coup de la deuxième partie a stupéfié les professionnels. AlphaGo avait battu Fan Hui, champion d'Europe, en octobre 2015, puis bat Ke Jie en 2017.",
  "Silver et al., « Mastering the game of Go with deep neural networks and tree search », Nature, 529, 2016, p. 484-489")
q(R, "Jeux", "Combien de positions légales le jeu de go sur un goban 19 × 19 compte-t-il ?",
  ["Environ 2 × 10¹⁷⁰", "Environ 10⁴⁷", "Environ 10⁸⁰", "Environ 10¹²⁰"], 0,
  "John Tromp en a calculé le nombre exact en 2016 : environ 2,08 × 10¹⁷⁰. Le nombre de positions aux échecs est estimé vers 10⁴⁴-10⁴⁷ ; 10¹²⁰ est le « nombre de Shannon », estimation des parties d'échecs.",
  "Tromp, « The number of legal Go positions », Computers and Games 2016, LNCS 10068, Springer, 2016, p. 183-190 ; Shannon, Philosophical Magazine, 41, 1950, p. 256-275")
q(R, "Jeux", "Qui invente en 1970 le « jeu de la vie », automate cellulaire rendu célèbre par Martin Gardner ?",
  ["John Horton Conway", "John von Neumann", "Stephen Wolfram", "Alan Turing"], 0,
  "Trois règles simples de naissance et de survie sur une grille suffisent à produire des structures mobiles et même une machine de Turing universelle. Von Neumann avait conçu dès les années 1940 un automate autoreproducteur.",
  "Gardner, « Mathematical games », Scientific American, 223, octobre 1970, p. 120-123")
q(R, "Jeux", "Quel jeu, breveté en 1904 par Elizabeth Magie pour illustrer les idées de Henry George, inspire le Monopoly ?",
  ["The Landlord's Game", "Le Jeu de l'oie", "Kriegsspiel", "The Mansion of Happiness"], 0,
  "Magie voulait montrer les effets de la rente foncière et défendait l'impôt unique sur la terre. Parker Brothers rachète son brevet en 1935, après avoir lancé le Monopoly attribué à Charles Darrow.",
  "Brevet américain n° 748 626, 5 janvier 1904 ; Pilon, The Monopolists, Bloomsbury, 2015")
q(R, "Jeux", "Avant la fin du XVe siècle, comment se déplaçait le « fers », la pièce des échecs devenue ensuite la dame ?",
  ["D'une case en diagonale", "Comme la tour", "Comme le cavalier", "De deux cases en sautant"], 0,
  "Dérivée du vizir persan, la pièce était la plus faible après le pion. La « dame enragée », apparue en Espagne vers 1475-1500, accélère le jeu et donne naissance aux échecs modernes ; le saut de deux cases était celui de l'ancien fou (l'alfil).",
  "Murray, A History of Chess, Oxford, Clarendon Press, 1913 ; Yalom, Birth of the Chess Queen, HarperCollins, 2004")
q(R, "Peinture", "Qui peint Le Radeau de La Méduse, exposé au Salon de 1819, d'après le naufrage d'une frégate en 1816 ?",
  ["Théodore Géricault", "Eugène Delacroix", "Jacques-Louis David", "Antoine-Jean Gros"], 0,
  "Géricault interroge les survivants Savigny et Corréard et étudie des cadavres à l'hôpital Beaujon. Delacroix a posé pour l'un des naufragés.",
  "Musée du Louvre, inv. 4884 ; Eitner, Géricault's Raft of the Medusa, Phaidon, 1972")
q(R, "Arts", "À qui l'histoire de l'art attribue-t-elle Fontaine (1917), urinoir renversé signé « R. Mutt » ?",
  ["Marcel Duchamp", "Man Ray", "Francis Picabia", "Kurt Schwitters"], 0,
  "Écartée de l'exposition de la Society of Independent Artists à New York, l'œuvre originale est perdue ; on n'en connaît que la photographie d'Alfred Stieglitz. Une attribution à la baronne Elsa von Freytag-Loringhoven a été avancée, sans preuve décisive.",
  "The Blind Man, n° 2, mai 1917 ; Tomkins, Duchamp, Henry Holt, 1996 ; Camfield, Marcel Duchamp: Fountain, Menil Collection, 1989")
q(R, "Musique", "Qui compose l'opéra Pelléas et Mélisande, créé à l'Opéra-Comique en 1902 d'après Maeterlinck ?",
  ["Claude Debussy", "Gabriel Fauré", "Paul Dukas", "Maurice Ravel"], 0,
  "Fauré avait écrit en 1898 une musique de scène pour la pièce ; Schoenberg (1903) et Sibelius (1905) s'en inspireront aussi. Maeterlinck, écarté du choix de l'interprète de Mélisande, désavoua l'opéra.",
  "Lesure, Claude Debussy, Fayard, 2003")
q(R, "Littérature", "Quel écrivain obtient deux fois le prix Goncourt, la seconde en 1975 sous le pseudonyme d'Émile Ajar ?",
  ["Romain Gary", "Louis-Ferdinand Céline", "André Gide", "Patrick Modiano"], 0,
  "Les Racines du ciel (1956), puis La Vie devant soi (1975). La supercherie, interdite par le règlement du prix, n'est révélée qu'après sa mort, en 1981.",
  "Académie Goncourt, palmarès ; Gary, Vie et mort d'Émile Ajar, Gallimard, 1981")
q(R, "Architecture", "Quel édifice est généralement tenu pour le premier de l'architecture gothique, avec son chœur consacré en 1144 ?",
  ["L'abbatiale de Saint-Denis", "Notre-Dame de Paris", "La cathédrale de Chartres", "La cathédrale d'Amiens"], 0,
  "L'abbé Suger y fait voûter sur croisées d'ogives un déambulatoire baigné de lumière. Notre-Dame est commencée en 1163, Chartres reconstruite après 1194, Amiens en 1220.",
  "Suger, De consecratione ; Panofsky, Abbot Suger on the Abbey Church of St.-Denis, Princeton UP, 1946")

# ---------------------------------------------------------------- écriture
chemin = DOSSIER / "quiz.json"
donnees = json.loads(chemin.read_text(encoding="utf-8"))
generales = [dict(x, rubrique=x.get("rubrique", "general")) for x in donnees["questions"] if x.get("rubrique", "general") == "general"]
# l'ordre des clés est ramené à celui des nouvelles questions
generales = [{k: x[k] for k in ("id", "rubrique", "theme", "question", "choix", "bonne", "explication", "source")} for x in generales]
donnees["_aide"] = ("Banque des quiz quotidiens. 'rubrique' = banque du salon (voir options.quiz.salons dans mots_cles.json). "
                    "'bonne' = position de la bonne réponse dans 'choix', en comptant à partir de 0. "
                    "Question : 300 caractères au plus ; chaque choix : 55 au plus (limites de Discord).")
donnees["questions"] = generales + Q
chemin.write_text(json.dumps(donnees, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

TITRES = {"general": "#🏛général", "sciences": "#🏥santé-sciences", "economie": "#💹économie",
          "societe": "#👥société_humanités_histoire", "arts": "#🎭arts_culture_jeux"}
lignes = ["# Quiz du mage : les questions, salon par salon", "",
          "Bonne réponse en gras. L'ordre des réponses est tiré au hasard à chaque publication.", ""]
for rub, titre in TITRES.items():
    qs = [x for x in donnees["questions"] if x["rubrique"] == rub]
    lignes += [f"## {titre} ({len(qs)} questions)", ""]
    for x in qs:
        choix = " · ".join(f"**{c}**" if i == x["bonne"] else c for i, c in enumerate(x["choix"]))
        lignes += [f"**{x['id']}** · *{x['theme']}* · {x['question']}", "", choix, "",
                   f"*{x['explication']}* Source : {x['source'].rstrip('.')}.", ""]
(DOSSIER / "quiz-relecture.md").write_text("\n".join(lignes), encoding="utf-8")
print({rub: len([x for x in donnees["questions"] if x["rubrique"] == rub]) for rub in TITRES})
