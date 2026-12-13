# SparringPoker — SEO Metrics

- Version : 1.4
- Création / dernière mise à jour : 2026-12-13
- Site : https://sparringpoker.com/
- Document associé : [SEO_ROADMAP.md](SEO_ROADMAP.md)

## 1. Règles de mesure

Ce document contient des observations datées, des calculs reproductibles et des objectifs clairement séparés. Ne pas remplacer un ancien relevé par un nouveau. Ajouter une ligne à l'historique ; indiquer la source, la période exacte, les filtres et les changements de site intervenus. `ND` = non disponible, jamais assimilé à zéro.

- Google Search Console : type Web (textuel), toutes requêtes/pages/pays/appareils sauf mention contraire. Utiliser idéalement les 28 derniers jours complets et comparer à la période précédente de même durée ; relever aussi 6 mois pour le contexte.
- Bing : noter le rapport précis et ses filtres ; ne pas fusionner Site Explorer et Search Performance, ni comparer directement des périodes différentes. Utiliser des fenêtres communes et de même durée pour comparer les moteurs.
- CTR = clics / impressions. Position moyenne : privilégier la valeur officielle du rapport ; si reconstruite, pondérer les moyennes quotidiennes par les impressions (approximation si arrondies). Une position plus basse numériquement est meilleure, mais la moyenne globale peut évoluer avec le mix de requêtes.
- Requêtes de marque : nom SparringPoker, variantes et fautes manifestement associées au produit ; hors marque : autres requêtes identifiables. Classer séparément les requêtes ambiguës et les requêtes masquées/non détaillées. Ne pas estimer les clics hors marque en soustrayant simplement les clics visibles de marque des clics globaux.
- Les totaux par page peuvent compter plusieurs résultats du site pour une même recherche. Ne pas les additionner pour obtenir les impressions globales. Les impressions Keyword Research représentent une demande globale Bing, pas les impressions de SparringPoker.
- Indexation : suivre les URL canoniques destinées à l'index, distinguer redirections, doublons et pages non indexées à examiner. Un sitemap accepté n'implique pas que ses URL soient indexées.
- Backlinks : compter en priorité les domaines référents pertinents, distinguer les liens bruts, préciser l'outil ; les rapports ne sont pas exhaustifs. Aucune attribution automatique des ventes au SEO. Aucun tracking comportemental ajouté.

## 2. Référence historique — performances organiques (exports du 12 décembre 2026)

### 2.1 Vue globale

| Moteur / rapport | Période inclusive | Jours | Impressions | Clics | CTR | Position moyenne |
|---|---|---:|---:|---:|---:|---:|
| Google Search Console — Graphique | 2026-11-13 → 2026-12-10 | 28 | 111 | 11 | 9,91 % | ~9,72 |
| Bing Search Performance Overview | 2026-11-29 → 2026-12-10 | 12 | 19 | 0 | 0 % | ND |
| Google — sous-période commune | 2026-11-29 → 2026-12-10 | 12 | 56 | 6 | 10,71 % | ~10,60 |

Positions Google calculées à partir des moyennes journalières pondérées, susceptibles d'arrondis. Aucun clic hors marque confirmé dans le rapport visible, mais total hors marque réel inconnu.

### 2.2 Évolution interne Google

| Période | Impressions | Clics | CTR |
|---|---:|---:|---:|
| 2026-11-13 → 2026-11-26 | 43 | 3 | 6,98 % |
| 2026-11-27 → 2026-12-10 | 68 | 8 | 11,76 % |

+58,1 % d'impressions et +166,7 % de clics entre ces deux fenêtres de 14 jours. Volumes trop faibles pour attribuer une tendance durable à une action marketing. Bing : 18 des 19 impressions sur les cinq derniers jours de l'export (6–10 décembre).

### 2.3 Pages Google (28 jours)

| URL relative | Impressions | Clics | CTR | Position |
|---|---:|---:|---:|---:|
| / | 56 | 10 | 17,86 % | 4,07 |
| /bots.html | 58 | 1 | 1,72 % | 11,95 |
| /faq.html | 16 | 0 | 0 % | 5,19 |
| /changelog.html | 15 | 0 | 0 % | 23,60 |
| /screenshots.html | 5 | 0 | 0 % | 7,00 |
| /privacy.html | 4 | 0 | 0 % | 19,00 |
| /resources.html | 1 | 0 | 0 % | 3,00 |

7 pages avec impressions, 2 avec clics. L'absence d'une page de cet export ne prouve pas sa non-indexation. Les 58 impressions de bots.html peuvent provenir de recherches à intention non pertinente ; ne pas considérer automatiquement ce volume comme un succès commercial.

### 2.4 Requêtes Google visibles (28 jours)

| Requête | Impressions | Clics | Position |
|---|---:|---:|---:|
| swiper poker | 2 | 0 | 6,5 |
| bots in poker | 2 | 0 | 18 |
| par poker | 1 | 0 | 2 |
| sparrow poker | 1 | 0 | 2 |
| swiper poker play now | 1 | 0 | 8 |
| poker with bot | 1 | 0 | 25 |

8 impressions détaillées sur 111 (~7,2 %) ; 103 impressions et 11 clics ne sont pas détaillés dans le tableau des requêtes. Les intentions sont ambiguës ou peu qualifiées ; impossible de calculer la part réelle de trafic hors marque.

### 2.5 Appareils Google (28 jours)

| Appareil | Impressions | Clics | CTR | Position |
|---|---:|---:|---:|---:|
| Mobile | 67 | 6 | 8,96 % | 12,42 |
| Ordinateur | 44 | 5 | 11,36 % | 5,61 |

60,4 % des impressions sur mobile ; cela justifie une attention particulière au responsive, mais ne prouve pas un problème de performance mobile.

### 2.6 Pays Google (28 jours)

41 pays présents dans l'export. Principaux volumes : États-Unis 22 impressions/2 clics ; France 11/1 ; Royaume-Uni 8/1 ; Vietnam 6/2 ; Corée du Sud 4/1 ; Espagne 4/1. Les volumes ne permettent pas de conclure à une rentabilité supérieure d'un marché. Conserver l'anglais et le français ; pas de nouvelle traduction du site décidée sur ces seules données.

## 3. Indexation — relevé du 13 décembre 2026

### 3.1 Google Search Console

Capture « Toutes les pages connues » :

| Indicateur | Valeur |
|---|---:|
| URL connues | 13 |
| URL indexées | 6 |
| URL non indexées | 7 |
| Page avec redirection | 3 |
| Autre page avec balise canonique correcte | 1 |
| Détectée, actuellement non indexée | 2 |
| Explorée, actuellement non indexée | 1 |

Les 4 premières exclusions (redirections + variante canonique) peuvent être légitimes, à confirmer. Les nouvelles captures des rapports d'exclusion filtrés par sitemap identifient les 3 autres URL (voir §3.3). Six URL sur neuf semblent donc indexées par différence, sous réserve de confirmation du rapport filtré et de sa fraîcheur. Date de dernière mise à jour du rapport Pages non lisible sur la capture.

Sitemap `https://sparringpoker.com/sitemap.xml` : soumis le 2026-11-28, dernière lecture le 2026-12-09, statut « Opération effectuée », 9 pages découvertes, 0 vidéo. L'acceptation ne garantit pas l'indexation. Ne pas resoumettre à l'identique sans motif.

### 3.2 Bing Webmaster Tools — Site Explorer

Capture du 13 décembre : filtre **Indexed URLs** ; panneau « Folder information », période affichée **Last 6 months**. Les bornes exactes de la fenêtre ne sont pas affichées.

| Indicateur | Valeur affichée |
|---|---:|
| URL indexées | 11 |
| Erreurs / avertissements / exclues dans cette vue filtrée | 0 / 0 / 0 |
| Clics | 55 |
| Impressions | 370 |
| CTR calculé à partir de ces compteurs | ~14,86 % |
| Backlinks | 13 |

Les zéros de la vue filtrée ne prouvent pas l'absence d'erreurs sur l'ensemble du site. Le nombre 11 n'est pas directement comparable aux 6 URL de Google ni aux 9 URL du sitemap. Liste visible : 7 URL ; le reste reste à identifier. Une capture complémentaire confirme le traitement réussi du sitemap (9 URL découvertes). Date affichée : `12/11/2026`, probablement 11 décembre 2026 en format MM/DD/YYYY, non confirmée. L’inspection individuelle confirme également le guide indexé. La liste exhaustive des 11 URL n’a pas été fournie.

| URL visible | Clics | Impressions | Dernière exploration | HTTP |
|---|---:|---:|---|---:|
| / | 53 | 275 | 2026-12-07 | 200 |
| /faq.html | 1 | 23 | 2026-11-29 | 200 |
| /bots.html | — | 37 | 2026-10-25 | 200 |
| /support.html | — | 18 | 2026-11-23 | 200 |
| /changelog.html | — | 9 | 2026-11-20 | 200 |
| /resources.html | — | — | 2026-11-21 | 200 |
| /screenshots.html | — | 3 | 2026-11-01 | 200 |

`—` = tiret affiché, non transformé en mesure numérique. Les dates d'exploration indiquent que plusieurs pages ont pu ne pas être réexplorées depuis les dernières évolutions. La page d'accueil concentre 53/55 clics (~96,4 %) du compteur de cette vue ; ne pas en déduire une proportion de recherches de marque.

### 3.3 Suivi des 9 URL canoniques (sitemap dans l'archive du 12 décembre)

| URL relative | lastmod déclaré dans l'archive | Google (état actuel) | Bing (capture) |
|---|---|---|---|
| / | 2026-11-28 | Indexée (déduite) | Indexée |
| /bots.html | 2026-11-28 | Indexée (déduite) | Indexée |
| /screenshots.html | 2026-10-06 | Indexée (déduite) | Indexée |
| /changelog.html | 2026-11-28 | Indexée (déduite) | Indexée |
| /support.html | 2026-11-28 | Détectée, non indexée | Indexée |
| /privacy.html | 2026-10-21 | Indexée (déduite) | Non visible, à vérifier |
| /resources.html | 2026-09-09 | Détectée, non indexée | Indexée |
| /faq.html | 2026-12-03 | Indexée (déduite) | Indexée |
| /articles/how-to-practice-poker-offline.html | 2026-09-09 | Explorée, non indexée (2026-11-28) | Indexée (inspection) |

Les impressions Google historiques ne constituent pas une confirmation individuelle d'indexation actuelle. Les six états « Indexée (déduite) » résultent du rapprochement des rapports et restent à confirmer. Les trois exclusions sont directement identifiées dans les rapports filtrés par sitemap. Bing : au moins 8/9 URL confirmées ; privacy.html reste à vérifier. Contrôler les dates lastmod par rapport aux changements réellement significatifs.

### 3.4 Guide pédagogique — suivi prioritaire (A1)

| Observation du 2026-12-13 | Google | Bing |
|---|---|---|
| URL | `/articles/how-to-practice-poker-offline.html` | Même URL |
| Statut | Explorée, actuellement non indexée (rapport Pages) | Indexed successfully (inspection, Bing Index) |
| Dernière exploration | 2026-11-28 | ND |
| H1 | ND dans le rapport | 2 instances ; 1 problème SEO/GEO |
| Balisage structuré | ND dans le rapport | No Markup found |
| Canonical choisi, test en direct | ND | ND |
| Demande manuelle d'indexation | Non confirmée | Non nécessaire pour une URL déjà indexée sans changement |

Le motif Google ne démontre ni une pénalité, ni une cause technique ou éditoriale particulière. Le sitemap est correctement traité. Priorité : inspection Google individuelle, test en direct, demande unique si favorable après contrôle ; relecture à J+14 et J+30 après la date réelle de demande. Si le test échoue, traiter la cause avant de demander l'indexation. La séparation linguistique B3, le balisage B5 et l'enrichissement C2 restent prévus ; leur effet sur l'indexation sera à mesurer. Aucun changement de site ni demande d'indexation effectués par l'assistant.

Les pages resources et support sont utiles mais de priorité d'acquisition faible : ne pas les réécrire seulement pour obtenir leur indexation. Le rapport « Détectée » affiche une dernière exploration « Sans objet » pour ces deux URL. La date de première détection du 06/06/2026 affichée dans les rapports concerne la catégorie d'exclusion et ne date pas nécessairement la première détection de chaque URL.


## 4. Recommandations Bing et audit source — 13 décembre 2026

| Recommandation Bing | Sévérité Bing | Pages signalées | Suite |
|---|---|---:|---|
| Plusieurs H1 | Haute | 1 | Guide confirmé par inspection (2 H1) ; traiter la structure linguistique en B3 |
| Meta descriptions trop courtes | Modérée | 3 | Identifier URL, optimiser en B1 |
| Titres trop courts | Modérée | 1 | Identifier URL, optimiser en B1 |

Total 5 erreurs et 5 pages avec erreurs, selon l'écran. Il s'agit de recommandations, pas d'une pénalité démontrée ni d'un blocage d'indexation.

Vérification directe de l'archive `sparringpoker-site-source-12122026.zip` : les 9 fichiers HTML ont chacun 2 H1, liés aux variantes linguistiques EN/FR. Les 9 pages ont un titre et une meta description. Longueurs des descriptions (caractères) : accueil 173, bots 136, screenshots 121, FAQ 112, changelog 48, privacy 142, resources 76, support 89, guide 115. Ces longueurs sont descriptives ; elles ne permettent pas d'identifier à elles seules les 3 URL signalées par Bing. L'analyseur Bing peut disposer d'une version antérieure ou d'un périmètre différent. Préférer des titres et descriptions utiles et exacts, sans allongement artificiel. Aucun fichier du site modifié.

## 5. Backlinks et demande de recherche — repères antérieurs

| Date | Source | Indicateur | Valeur |
|---|---|---|---|
| 2026-11-28 | Bing Backlinks / Referring domains | Domaines référents SparringPoker | 5 |
| 2026-11-28 | Même rapport | Liens recensés | 12 |
| 2026-12-13 | Bing Site Explorer / Folder information | Backlinks affichés | 13 |

Les 5 domaines du 28 novembre : google.com (6), indiedb.com (2), moddb.com (2), thepokeragent.com (1), twoplustwo.com (1). Les deux derniers sont spécialisés poker. Le compteur de 13 du 13 décembre n'est pas issu du même rapport ; ne pas conclure à un nouveau backlink sans export comparable.

Bing Keyword Research, capture du 12 décembre, 3 mois, filtres affichés All : `poker offline` ~1 400 impressions ; `offline poker` 528. Demande globale, pas visibilité du site ; somme illustrative ~1 928, non assimilable à des internautes uniques. Ce relevé historique est complété par la campagne A2 ci-dessous.

### 5.1 A2 — Première campagne Keyword Research (13 décembre 2026)

Relevé initial conservé ; les classements manquants et l’appréciation de `poker simulator` sont complétés/révisés au §5.5.

Source : huit captures Bing Webmaster Tools, mots-clés saisis individuellement, trois filtres `All`, période 3 M ; bornes affichées sur les deux résultats chiffrés : 2026-09-12 → 2026-12-10. Les volumes sont des impressions globales de mots-clés selon Bing, non des impressions de SparringPoker ni des utilisateurs uniques. ND = Bing ne dispose pas de suffisamment de données pour afficher une tendance ; ne pas assimiler à zéro. Les valeurs K sont arrondies. Les moyennes mensuelles ci-dessous sont de simples divisions par trois.

| Expression | Impressions 3 mois | Moyenne mensuelle indicative | Intention / concurrence observée (ou hypothèse) | Page cible / priorité provisoire |
|---|---:|---:|---|---|
| poker trainer | 398 | ~133 | Entraînement, mais aussi marque Poker Trainer et univers GTO ; résultats classés non visibles | Accueil ; haute |
| poker training software | ND | ND | Comparatifs, logiciels d'entraînement et sites spécialisés | Accueil ; haute, intérêt éditorial externe |
| poker training app | ND | ND | Comparatifs, applications et fiches de magasin | Accueil / captures ; haute |
| poker practice app | ND | ND | Applications, trainers et jeux dans le navigateur | Accueil ; haute |
| poker simulator | ~2 600 | ~867 | Ambigu : termes associés aux calculateurs, équité, variance, jeu ; résultats classés non visibles | Accueil ou guide avec qualificatif entraînement ; moyenne, à vérifier |
| offline poker trainer | ND | ND | Intention très proche du produit ; SparringPoker 1re ligne du classement affiché | Accueil ; haute, préserver l'acquis |
| play poker against computer | ND | ND | Résultats surtout jeux gratuits jouables directement en ligne / navigateur | Guide / bots ; secondaire |
| how to improve at poker | ND | ND | Conseils pédagogiques de médias spécialisés et généralistes | Guides ; thématique pertinente, requête générique concurrentielle |

Tendances qualitatives : `poker trainer` fluctue sans évolution monotone nette ; `poker simulator` présente un niveau plus faible en fin de fenêtre qu'au pic de septembre. Ne pas chiffrer les séries à partir du graphique. Les quatre pays visibles (liste non exhaustive) : poker trainer — États-Unis 142, Royaume-Uni 19, Inde 4, Canada 29 ; poker simulator — États-Unis 277, Royaume-Uni 107, Inde 16, Canada 129. Ne pas extrapoler aux autres pays.

### 5.2 A2 — Mots-clés associés visibles

| Expression associée | Mot-clé source | Impressions affichées (3 mois) |
|---|---|---:|
| practice poker | poker trainer | 121 |
| poker simulator | poker trainer | ~2 600 (déjà comptabilisé en §5.1) |
| gto wizard | poker trainer | ~37 700 |
| gtowizard | poker trainer | ~6 000 |
| video poker trainer | poker trainer | 90 |
| gto | poker trainer | ~46 300 |
| gto wizard poker | poker trainer | 758 |
| poker solver | poker trainer | 400 |
| gto wizard login | poker trainer | 544 |
| gto solver | poker trainer | 265 |
| advanced poker training login | poker trainer | 521 |
| texas holdem odds calculator | poker simulator | 364 |
| variance calculator | poker simulator | ~2 300 |
| poker hand calculator | poker simulator | 208 |
| poker calculator | poker simulator | ~1 000 |
| odds calculator | poker simulator | ~5 700 |
| card player | poker simulator | 591 |
| poker odds calculator | poker simulator | ~1 100 |
| poker equity calculator | poker simulator | 425 |
| poker | poker simulator | ~176 500 |
| poker online | poker simulator | ~40 800 |

Listes partielles visibles, non exports exhaustifs ; questions et nouveaux mots-clés non fournis. Les associations ne mesurent pas la part des intentions sur le mot-clé source. Ne pas additionner ces volumes. Les requêtes de marque tierce, connexion, solveurs et calculateurs ne sont pas des cibles prioritaires.

### 5.3 A2 — Résultats classés et implications

- `offline poker trainer` : accueil SparringPoker affiché en première ligne, titre « SparringPoker — Offline Texas Hold’em Trainer for Android and Windows », devant notamment Poker Trainer – Coach Hold'em, Runout et PokerBrain. Ce relevé ponctuel du classement Keyword Research ne constitue ni une position moyenne Search Performance, ni une garantie de classement pour chaque internaute, ni une mesure de trafic. Volume ND. Suivre les impressions, clics et positions réelles quand disponibles.
- `poker training software` : Cardplayer Lifestyle (comparatif) en première ligne ; PokerStrategy, Advanced Poker Training, PokerSkill, PokerNews, PokerListings et WorldMetrics dans les lignes visibles. `poker training app` : PokerListings puis PokerSkill ; Poker Trainer, Advanced Poker Training, Runout et une fiche Google Play figurent aussi dans les résultats visibles. `poker practice app` : fiche Google Play Poker Trainer, app Poker Trainer, trainer navigateur PokerSkill, Poker Trainer, Aced Poker, comparatifs PokerSkill et PokerListings. Ces observations confortent une prospection éditoriale ciblée, sans présumer du trafic ou des conditions de publication.
- `play poker against computer` : PokerTH (client web), Arkadium, PlayBoardGames, 247FreePoker, Poker Practice Simulator, All In Central, Crash or Cash, The World at Play et FizzPoker dans les lignes visibles. Beaucoup de résultats répondent au besoin de jouer immédiatement ; ne pas assimiler cette audience à des prospects Premium.
- `how to improve at poker` : Upswing Poker, Cardplayer Lifestyle, wikiHow, LiveAbout, PokerNews, Reddit, The Spruce Crafts, PokerOrg, Jurojin Poker, Pokerology. Approche conseillée : sujets pédagogiques plus précis et différenciants plutôt qu'un guide généraliste supplémentaire.
- Les classements pour `poker trainer` et `poker simulator` ne sont pas visibles sur les captures. Aucun score chiffré de difficulté SEO, aucun volume Google, aucun taux de conversion disponible.

### 5.4 A2 — Suite proposée après le premier lot

Plan historique : le deuxième lot a complété une partie de ces recherches (voir §5.5 pour le statut actuel).

Compléter avec un petit lot de requêtes courtes : `poker practice`, `poker training`, `practice poker`, `poker offline`, `offline poker`, `texas holdem practice`. `practice poker`, `poker offline` et `offline poker` ont déjà des volumes visibles ; rechercher surtout les résultats classés et les variantes pertinentes. Obtenir aussi le Top 10 des deux requêtes chiffrées du §5.1. Tester ensuite des expressions des piliers Read / Review / Improve (p. ex. `poker player types`, `poker hand review`, `poker statistics`, `poker leaks`, `poker progress tracking`) et les équivalents français. Compléter via Google Keyword Planner si accessible sans dépense, en notant période, zone, langue et éventuelles fourchettes ; Search Console mesure uniquement la visibilité acquise. Ne pas traiter la concurrence publicitaire comme une difficulté SEO organique.

Recommandations provisoires (non déployées) : conserver le titre actuel de l'accueil sauf preuve contraire ; employer des variantes naturelles orientées entraînement, éviter l'optimisation pour « poker simulator » seul et les bots d'automatisation ; privilégier des guides concrets et les comparatifs éditoriaux existants. A2 reste en cours.

### 5.5 A2 — Deuxième lot : six captures complémentaires (13 décembre 2026)

Source : captures Bing Keyword Research du 13 décembre ; requête identifiée par le champ Keyword ou le paramètre URL `keyword=` (les `+` représentent des espaces). Période affichée pour `poker training` : 2026-09-12 → 2026-12-10 ; autres captures montrant le bas des rapports, filtres et période non visibles, rapprochées des relevés précédents. Les rangs sont l’ordre affiché dans Keyword Research, pas des positions moyennes Search Performance. Les intentions sont inférées d’après les titres visibles, sans audit des pages externes.

#### Volumes et matrice actualisée (demande globale Bing)

| Requête | Impressions 3 mois | Source / état | Intention probable et priorité proposée | Page cible |
|---|---:|---|---|---|
| poker simulator | ~2 600 | Premier lot, classement complété | Mixte jeu / entraînement ; opportunité secondaire prioritaire, qualifier par training/practice/offline | Accueil, guide existant |
| poker offline | ~1 400 | Relevé du 12 décembre, classement complété | Jeux et téléchargements gratuits ; secondaire | Accueil, guide existant |
| offline poker | 528 | Relevé antérieur, confirmé comme associé | Jeux gratuits, navigateur et magasins ; secondaire | Accueil, guide existant |
| free poker practice | 474 | Associé à poker practice, classement propre non collecté | Entraînement gratuit ; à tester, intention encore non vérifiée | Guide existant, offre gratuite de l’accueil |
| poker trainer | 398 | Premier lot, classement complété | Forte adéquation mais concurrence de marques et trainers spécialisés ; cible principale | Accueil |
| practice poker | 121 | Mot-clé associé, confirmé | Pratique ; classement propre non collecté | Guide existant |
| poker training | 91 | Mesure directe (environ 30/mois) | Cours, sites d’entraînement et simulateurs ; variante naturelle | Accueil / guides |
| poker practice | ND | Volume principal hors capture (pas un message d’insuffisance de données) | Jeux immédiatement jouables et outils d’entraînement ; secondaire | Guide existant |
| offline poker trainer | ND | Premier lot : insuffisance de données | Forte adéquation ; accueil premier résultat affiché au premier lot | Accueil, préserver le titre provisoirement |
| texas holdem practice | ND | Non testé dans les captures reçues | À qualifier si utile | À décider |

`poker training` : courbe intermittente, sans tendance durable démontrée ; pays visibles : États-Unis 39, Royaume-Uni 5, Inde 2, Canada 2. Autres expressions associées : `advanced poker training` ~1 800 et `advanced poker training login` 521 (marque tierce, ne pas cibler comme requêtes génériques). Les valeurs associées ne doivent pas être additionnées ni considérées comme des utilisateurs uniques.

#### Classements affichés — listes dans l’ordre des captures

| Requête | URL / sites identifiables, dans l’ordre |
|---|---|
| poker simulator | 1. AI Poker Simulator ; 2. 247FreePoker ; 3. Simulator Lab (Free Poker Simulator with Texas Hold’em Bots) ; 4. Poker Practice Simulator ; 5. Arkadium ; 6. Simulator Lab (Play poker simulator) ; 7. Poker Patio ; 8. app.pokertrainer.se ; 9. The Casino Labs ; 10. PokerSim |
| poker trainer | 1. pokertrainer.se ; 2. app.pokertrainer.se ; 3. Advanced Poker Training ; 4. PokerSkill (Free Poker Trainer) ; 5. pokertrainer.org ; 6. pokertrainer.cc ; 7. pokertrainerai.com ; 8. GTO Wizard ; 9. poker-trainer.app ; 10. pokertrainer.se/about/ |
| poker practice | 1. CardPractice ; 2. Poker Practice Simulator ; 3. 247FreePoker ; 4. AARP ; 5. Poker Practice (poker-practice5.com) ; 6. PlayGreatPoker ; 7. Arkadium ; 8. The Casino Labs ; 9. Poker Power ; 10. pokertrainer.se |
| poker offline | 1. FunnyGames (Poker World) ; 2. poker-offline.vercel.app ; 3. Microsoft Store (Poker’s Texas Holdem Offline) ; 4. PokerTH client web ; 5. SnappyWords ; 6. 247FreePoker ; 7. Google Play (Poker Offline) ; 8. Arkadium ; 9. PokerX.online ; 10. Google Play Store (Poker Offline: Texas Holdem) |
| offline poker | 1. FunnyGames ; 2. SnappyWords ; 3. 247FreePoker ; 4. Microsoft Store ; 5. PokerX.online ; 6. poker-offline.vercel.app ; 7. Google Play ; 8. Governor of Poker ; 9. LittleGames/Gameforge ; 10. Keygames |
| poker training | 1. Advanced Poker Training ; 2. PokerNews ; 3. pokertrainer.se ; 4. Upswing Poker ; 5. Tools Of Poker ; 6. PokerStars Learn ; 7. AI Poker Simulator ; 8. PokerCoaching ; 9. Pokerista Academy ; 10e non visible |

SparringPoker ne figure pas dans ces lignes visibles ; aucune position exacte au-delà de celles-ci n'est connue. `poker trainer` : trois URL de pokertrainer.se dans les dix premières, dont les deux premières ; présence d'autres services portant des noms très proches du terme. La concurrence directe est observable, mais sa difficulté SEO n'est pas chiffrée.

`poker simulator` : contrairement à l’hypothèse initiale fondée sur les mots-clés associés, aucun des dix titres visibles ne se présente principalement comme un calculateur autonome ; plusieurs décrivent la pratique ou l’entraînement. Les intentions demeurent mixtes et la proportion de prospects qualifiés n’est pas mesurable à partir du classement. Priorité secondaire relevée ; conserver l’entraînement comme positionnement principal.

#### Autres mots-clés associés pertinents pour interpréter les intentions

| Requête source | Expressions associées et impressions affichées |
|---|---|
| poker practice | free poker practice 474 ; practice poker 121 ; play poker for fun 221 ; free poker online ~5 200 ; free online poker ~6 500 ; free texas holdem poker games ~1 300 ; free texas holdem ~1 600 ; poker game ~6 000 |
| poker offline | offline poker 528 ; poker simulator ~2 600 ; free poker ~27 400 ; poker games ~27 700 ; poker online no money 917 ; poker world ~2 100 |
| offline poker | free poker games ~15 700 ; play poker online free ~1 300 ; free poker online ~5 200 ; free texas holdem poker games ~1 300 ; play poker ~1 900 ; free offline games for pc ~1 600 ; game offline ~62 100 |

Relevés partiels : 57 expressions associées à `poker practice`, 31 à `poker offline`, 46 à `offline poker`, 14 à `poker trainer` et 123 à `poker simulator` selon les compteurs visibles. Pas de nouvel export exhaustif. Les volumes élevés des requêtes génériques de jeu en ligne ne justifient pas un changement de positionnement.

#### Suite et décisions proposées

- Conserver provisoirement le titre de l’accueil et son positionnement d’entraînement hors ligne. À B1/C2, intégrer naturellement « offline poker simulator », « Texas Hold’em training simulator », « poker practice simulator » si le contexte s’y prête. Pas de page satellite dédiée à chaque variante.
- `free poker practice` : opportunité à vérifier ; présenter précisément les 300 premières mains complètes, puis le jeu gratuit aux fonctionnalités réduites. Ne pas promettre un trainer complet gratuit sans limite.
- `poker practice` : récupérer le volume si facile ; `practice poker` et `texas holdem practice` : classement/test directs encore facultatifs. Ne pas bloquer A2 sur ces variantes.
- Prochain lot prioritaire : `poker player types`, `reading poker opponents`, `poker hand review`, `poker hand analysis`, `poker statistics`, `poker leaks`, `poker progress tracking`. Tester ensuite Google Keyword Planner (si accessible sans dépense, sans confondre concurrence Ads et SEO) et quelques équivalents FR. Pour les rapports avec données insuffisantes, les premiers résultats sont utiles, sans rechercher systématiquement tous les associés.
- PokerSkill : prospect éditorial renforcé par ses positions sur les comparatifs du premier lot et la 4e ligne `poker trainer` ; Cardplayer Lifestyle conserve une priorité élevée. PokerNews est aussi 2e sur `poker training`. Aucun accord de publication ni trafic attendu n'est établi.
- A2 reste en cours. Aucun changement du site, aucune nouvelle soumission, aucune mesure de conversion ou volume Google obtenus.

### 5.6 A2.1 — Test de faisabilité authentifié (13 décembre 2026)

Source : rapport de Codex communiqué par le mainteneur, qui indique avoir examiné `bing-feasibility-20261213T150444.706806Z.json`. Le JSON lui-même n'a pas été fourni à cet assistant. Les observations ci-dessous sont rapportées, non reproduites indépendamment. Bing a vérifié la propriété SparringPoker et les trois méthodes officielles `GetKeyword`, `GetKeywordStats`, `GetRelatedKeywords` ont retourné des données utilisables.

Période de comparaison : 2026-09-12 → 2026-12-10. UI tous pays/langues/appareils pour le monde ; US toutes langues/appareils. API : locale omise pour le monde, `country=us` et langue omise pour les US.

| Mot-clé | UI monde | API sans locale, Impressions | UI US | API US sans langue, Impressions |
|---|---:|---:|---:|---:|
| poker trainer | 398 | 398 | 142 | 142 |
| poker training | 91 | 91 | 39 | 39 |
| poker simulator | ~2 600 | 2 554 | 277 | 277 |
| offline poker trainer | ND | ND | ND | ND |

Cinq valeurs numériques exactes concordent ; la sixième concorde à la précision arrondie affichée. Pour `offline poker trainer`, l'API renvoie un mot-clé null et deux zéros de substitution : statut indisponible, pas zéro réel. Les valeurs UI précédentes sont conservées comme historique.

| Vérification | Observation rapportée | Conséquence |
|---|---|---|
| Métriques | `poker training` : Impressions 91, BroadImpressions 2 402 | Conserver les deux ; utiliser Impressions pour comparaison UI. Sémantique exacte du broad non établie. |
| Pays/langue | `poker trainer` US sans langue 142, avec `en-US` 138 | Filtres indépendants ; ne pas assimiler US à anglais US. |
| Sans locale | Concordance mondiale sur l'échantillon | Mode par défaut proposé ; couverture hors benchmark non documentée. |
| Période | `poker trainer` : début déplacé au 2026-11-12, 107 au lieu de 398 | Date effective ; inclusivité non vérifiée. |
| Associés | 110 termes distincts pour `poker trainer` via API, compteur UI 14 ; les 10 exemples UI relevés figurent dans les réponses et leurs comptes concordent exactement ou à la précision affichée | Exploiter les suggestions, garder provenance par seed ; différence de taille inexpliquée, ne pas sommer les volumes. |
| Historique | 22 lignes datées du 2026-06-20 au 2026-12-05, trois intervalles de 14 jours entre observations sinon hebdomadaires | Conserver dates et valeurs originales ; ne pas imputer de zéros, interpoler ni inventer de bornes d'intervalle. |

**Décision recommandée :** clôturer A2.1 après validation mainteneur et lancer A2.2 uniquement après accord explicite. Exécuter le lot initial de 22 expressions, période fixe de référence, filtres omis, associés activés et historique facultatif ; exporter les deux métriques, les statuts, la provenance et les paramètres réellement envoyés. Les résultats représentent la demande Bing, pas la visibilité de SparringPoker. Aucun nouveau classement Top 10, volume Google ni résultat de conversion obtenu. Pas de nouvelle mesure Search Performance ; aucune évolution de trafic attribuable à ce test.

## 6. Baseline technique et commerciale à compléter (A2/A3)

| Indicateur | Référence au 2026-12-13 | Prochaine collecte |
|---|---|---|
| LCP, CLS, INP terrain | ND | PageSpeed Insights, si données suffisantes |
| Performance laboratoire mobile / PC | ND | Accueil, bots, screenshots, guide |
| Clics hors marque réels | ND | Exports de requêtes, limites de confidentialité |
| Pages canoniques indexées sur les 9 | 6/9 déduites pour Google (3 exclusions confirmées) ; au moins 8/9 confirmées dans Bing | Rapport filtré / inspection |
| Citations dans Bing AI Performance | ND | Capture/export |
| Téléchargements Windows / Android attribuables au SEO | ND | Sources agrégées si disponibles |
| Achats Premium / CA / ARPU attribuables au SEO | ND | Données agrégées, sans attribution inventée |

## 7. Objectifs expérimentaux (proposés, non prévisions)

| Google sur 28 jours | Référence | À 3 mois | À 6 mois |
|---|---:|---:|---:|
| Impressions | 111 | 500 | 2 000 |
| Clics | 11 | 30 | 100 |
| Pages avec impressions | 7 | 10 | 15 |
| Pages avec clics | 2 | 5 | 10 |

Objectifs provisoires évoqués lors du diagnostic précédent, à réviser après A2 et selon le calendrier de déploiement réel. Les cibles en nombre de pages supposent l'enrichissement du site. Prioriser les clics sur intentions d'entraînement, les téléchargements et ventes observables plutôt que l'atteinte brute de ces chiffres. Pas de prévision de revenu faute de données.

## 8. Historique des relevés comparables (à compléter mensuellement)

| Date du relevé | Moteur | Période | Impressions | Clics | CTR | Position | Clics hors marque visibles | Pages avec clics | Contexte |
|---|---|---|---:|---:|---:|---:|---|---:|---|
| 2026-12-12 | Google | 2026-11-13 → 2026-12-10 | 111 | 11 | 9,91 % | ~9,72 | 0 dans les lignes visibles ; total ND | 2 | Avant chantier SEO |
| 2026-12-12 | Bing | 2026-11-29 → 2026-12-10 | 19 | 0 | 0 % | ND | 0 (aucun clic global) | ND | Export 12 jours, ne pas comparer à 28 jours |

### Historique des expérimentations

| ID | Hypothèse | Déploiement / commit | Mesure initiale | J+30 / J+60 / J+90 | Décision |
|---|---|---|---|---|---|
| B1 (prévu) | Métadonnées orientées entraînement améliorent la visibilité qualifiée et les clics | ND | Voir §2 | ND | À lancer après A2 |
| B2 (prévu) | Images optimisées améliorent la vitesse sans perte de lisibilité | ND | A3 à compléter | ND | À lancer |
| B3/B4 (prévu) | URL linguistiques distinctes améliorent découverte et pertinence des versions FR/EN | ND | 9 URL du sitemap, indexation à vérifier | ND | À lancer |
| C1–C7 (prévu) | Guides originaux attirent des visiteurs qualifiés hors marque | ND | Guide non indexé selon Google Pages, indexé par Bing ; performances individuelles ND | ND | À lancer après A2 |

Pour chaque expérience, ajouter les dates réelles, métriques et critères de succès avant le déploiement ; noter les autres changements susceptibles d'influencer les résultats. Si le volume demeure trop faible, prolonger l'observation plutôt que conclure sur du bruit.

## 9. Sources des relevés

- `sparringpoker.com-Performance-on-Search-2026-12-12.zip` : Graphique.csv, Requêtes.csv, Pages.csv, Pays.csv, Appareils.csv, Filtres.csv.
- `sparringpoker.com_SearchPerformanceOverview_All_12_12_2026.csv`.
- `sparringpoker-site-source-12122026.zip` : sitemap.xml, robots.txt, 9 pages HTML.
- Captures Google Search Console (Pages et Sitemaps) et Bing Webmaster Tools (Recommendations et Site Explorer), fournies le 2026-12-13.
- Sept captures complémentaires du 2026-12-13 : Google détail du sitemap et deux rapports d’exclusion filtrés ; Bing sitemap, Site Explorer, Recommendations et inspection du guide.
- Capture Bing Keyword Research du 2026-12-12 et export Bing ReferringDomainsSimilarSite du 2026-11-28 (repères historiques).

- Huit captures Bing Keyword Research du 2026-12-13 (premier lot A2 ; voir §5.1–5.4).

- Six captures complémentaires Bing Keyword Research du 2026-12-13, requêtes identifiées par le champ Keyword ou le paramètre URL `keyword=` (deuxième lot A2, §5.5).

- Rapport textuel Codex du 2026-12-13 sur A2.1 et son JSON de faisabilité mentionné mais non fourni (§5.6).

Les captures et exports peuvent être conservés séparément dans un emplacement privé. Si le dépôt est public, vérifier que les chiffres commerciaux et rapports que l'on souhaite garder confidentiels n'y sont pas commités ; ne pas y ajouter de secrets ni de données personnelles.
