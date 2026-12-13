# SparringPoker — SEO Roadmap

- Version : 1.9
- Création / dernière mise à jour : 2026-12-13
- Périmètre : https://sparringpoker.com/ (Android et Windows)
- Document associé : [SEO_METRICS.md](SEO_METRICS.md)
- Étapes actives : **B1 — titres et métadonnées (préparation, plan Codex à valider)** ; A2 clôturée sur les collectes et la matrice ; A1 résiduel et A3 allégé non bloquants ; B2 conditionnelle. Revue/commit du collecteur non vérifiés ici.

## 1. Objectif et périmètre

Développer une acquisition organique durable via Google et Bing, en privilégiant les visiteurs qui souhaitent apprendre et progresser au Texas Hold'em. Le résultat économique recherché est l'augmentation des installations qualifiées et des ventes Premium, pas le volume brut d'impressions.

Le portage Linux est explicitement reporté. Le design, le positionnement et le modèle économique existants ne font pas l'objet d'une refonte. Les publicités, les SDK de tracking comportemental et les campagnes payantes sont hors périmètre de ce chantier.

### Positionnement éditorial à conserver

**Practice. Read. Review. Improve.**

| Pilier | Bénéfice | Fonctionnalités associées |
|---|---|---|
| Practice | S'entraîner sans risquer d'argent réel | Jeu hors ligne, adversaires calibrés |
| Read | Apprendre à identifier les profils adverses | Opponent Reading |
| Review | Comprendre ses décisions | Hand Replay, statistiques, analyse IA facultative |
| Improve | Corriger ses faiblesses et mesurer sa progression | Coaching personnalisé, Progress Tracking |

SparringPoker est un outil d'entraînement, non un bot jouant à la place du joueur, ni un outil d'assistance en temps réel sur des salles de poker. Ne pas cibler intentionnellement les requêtes ambiguës de type `poker bot` ou `bots in poker` sans vérifier l'intention. Présenter l'analyse par une IA externe comme facultative et déclenchée par l'utilisateur, distincte du jeu hors ligne.

### Contraintes permanentes

- Pas de publicité dans le jeu, pas de compte obligatoire, gameplay entièrement hors ligne ; 300 premières mains toutes fonctionnalités débloquées ; jeu gratuit durable avec fonctionnalités réduites ensuite ; Premium en achat unique, sans abonnement ni dark patterns.
- Préserver les URL publiques existantes et leurs liens entrants ; pas de migration inutile des URL anglaises. Si une redirection est indispensable, la documenter, la tester et mettre à jour les liens internes et le sitemap.
- Site statique simple, identité visuelle conservée, pas de duplication manuelle inutile. EN et FR ; architecture extensible, sans engager de traduction supplémentaire maintenant.
- **Toutes les pages doivent être utilisables sur smartphone, tablette et PC, à chaque étape.** Même contenu et mêmes fonctionnalités utiles sur mobile et desktop ; navigation, sélection de langue, liens de téléchargement adaptés à la plateforme, agrandissement des images et tableaux lisibles.
- Pas de tracking supplémentaire ; mesurer via Search Console, Bing Webmaster Tools, statistiques agrégées de téléchargement et de ventes lorsque disponibles.
- Contenu original, utile indépendamment de l'installation ; pas de bourrage de mots-clés, de pages satellites, de promesses de gains ou de backlinks artificiels.
- Ne pas modifier le code de l'application C++/Qt dans ce chantier.

## 2. Méthode d'implémentation et de validation

Pour chaque étape : (1) définir hypothèse, périmètre, critères d'acceptation et mesure initiale ; (2) fournir un prompt Codex en anglais ; (3) Codex inspecte le dépôt et propose un plan avant toute modification ; (4) le mainteneur valide ou amende ; (5) implémentation incrémentale, tests et bilan des changements ; (6) le mainteneur examine et effectue lui-même le commit ; (7) mise à jour des deux documents si nécessaire. Aucun commit ni déploiement automatique sans accord.

Statuts : `[ ]` à faire, `[x]` réalisé et validé. Un statut « en cours » ne vaut pas validation. Distinguer réalisation du code, déploiement et résultat SEO mesuré. Les captures, exports, dates de déploiement et commits pertinents sont référencés dans le journal ; ne pas inventer un résultat absent.

### Tests communs à toute modification du site

- Contrôler les pages affectées à 360, 430, 768 et 1440 px, et les pages représentatives non affectées pour détecter les régressions. Lors d'un changement global, contrôler toutes les pages et langues. Ajouter un contrôle en paysage et à 320 px si nécessaire.
- Pas de débordement horizontal global, texte lisible sans zoom, navigation utilisable au clavier et au toucher ; tableaux éventuellement défilables dans leur propre conteneur ; images non déformées ; vérifier les boutons de téléchargement sur mobile et ordinateur.
- Vérifier les liens locaux, ressources, titres, descriptions, canonical, sitemap et, après leur introduction, hreflang ; pas de lien interne cassé ni de ressource manquante. Contrôler la console navigateur.
- Introduire progressivement des tests automatisés (analyse HTML, liens, métadonnées, Playwright et captures) en réutilisant l'infrastructure existante ; ne pas imposer un nouveau framework sans nécessité. Maintenir les tests IndexNow.
- Pour les modifications SEO : vérifier les pages générées et déployées, le HTTP 200 attendu et l'absence de noindex involontaire ; contrôler les URL concernées dans les outils webmasters après publication. L'indexation et le classement ne sont pas garantis par les tests.

## 3. Phase A — Diagnostic

- [ ] **A1 — Vérifier l'indexation Google et Bing. EN COURS.**
  - [x] Relever les rapports Google Pages et Sitemaps, Bing Recommendations et Site Explorer (2026-12-13).
  - [x] Vérifier dans l'archive du 12 décembre les 9 URL du sitemap et robots.txt.
  - [x] Google : identifier les 3 exclusions dans les rapports filtrés par sitemap (2026-12-13) : resources.html et support.html détectées non indexées ; guide d'entraînement exploré non indexé (dernière exploration 2026-11-28).
  - [ ] Google : confirmer la liste des 6 URL indexées via le rapport filtré ; vérifier les 3 redirections et la variante canonique hors du périmètre des exclusions identifiées.
  - [ ] Google : inspecter en priorité le guide d'entraînement (état individuel, canonical déclaré/choisi si disponible, exploration et indexabilité, test en direct). Si le test est favorable, demander une fois l'indexation ; si un obstacle est détecté, le corriger d'abord. Consigner la date réelle de la demande et recontrôler à J+14/J+30. Ne pas attendre le résultat pour lancer A2. Resources et support : priorité faible, aucun enrichissement artificiel.
  - [x] Bing : sitemap traité avec succès (9 URL découvertes) ; guide confirmé indexé via URL Inspection, 2 H1 et aucun balisage détecté (2026-12-13).
  - [ ] Bing : vérifier privacy.html et identifier les URL supplémentaires via Site Explorer (export complet, vue non filtrée si nécessaire). Huit des neuf URL canoniques sont confirmées indexées.
  - [x] Bing : alerte H1 identifiée sur le guide par inspection ; traitement structurel prévu en B3, balisage Article en B5.
  - [ ] Bing : identifier les URL des alertes de titres et descriptions trop courts (Download all si disponible) ; à traiter en B1. Cette collecte peut être reportée à B1 sans bloquer A2. Ne pas considérer les alertes comme des blocages prouvés.
  - Critère de clôture : état documenté des 9 URL canoniques pour les deux moteurs, exclusions expliquées, actions correctives identifiées. Il n'est pas nécessaire d'attendre l'indexation de toutes les pages pour clôturer le diagnostic. Le diagnostic stratégique est suffisant pour démarrer A2 en parallèle des dernières vérifications A1 ; ne pas cocher A1 avant confirmation des éléments restants ou décision explicite de les reporter.
- [x] **A2 — Étudier les mots-clés et intentions de recherche.** Clôture de la recherche validée par le mainteneur ; A2.3 reportée sans bloquer cette clôture.
  - Étudier Bing Keyword Research (mêmes filtres/périodes), requêtes Search Console et résultats de recherche réels ; obtenir si possible des exports sur 6 mois. Distinguer demande, visibilité acquise, concurrence et intention commerciale. Prioriser les expressions en lien avec l'entraînement.
  - Première sélection : `poker trainer`, `poker training software`, `poker training app`, `poker practice app`, `offline poker trainer`, `poker simulator`, `play poker against computer`, `practice poker against bots`, `practice poker against AI`, `practice poker without real money`, `how to improve at poker`, `poker training without subscription`, `poker coaching software`, `poker leak analysis`, `texas holdem practice`. Explorer aussi les équivalents français.
  - [x] Premier lot de huit requêtes Bing étudié le 2026-12-13 : 398 impressions pour `poker trainer`, ~2 600 pour `poker simulator`, six volumes ND ; voir SEO_METRICS.md §5.1–5.3. Accueil SparringPoker affiché en première ligne pour `offline poker trainer` (volume ND). Aucun classement universel ni trafic garanti.
  - [x] Deuxième lot de six captures Bing (2026-12-13) : classements complets de `poker trainer`, `poker simulator`, `poker practice`, `poker offline`, `offline poker` et neuf lignes visibles de `poker training` ; 91 impressions pour `poker training`, 474 pour `free poker practice` (expression associée). Voir SEO_METRICS.md §5.5.
  - [x] Volumes directs et lot pédagogique collectés par API (2026-12-13) : `poker practice` 886, `texas holdem practice` 25 ; les sept requêtes pédagogiques du lot initial sont ND. Voir METRICS §5.7. Classement direct de `practice poker` non collecté, non bloquant.
  - [x] Complément Bing EN/FR (42 expressions, 2026-12-13) : 84 HTTP 200 sans retry, 69 s, 3 volumes positifs, 1 zéro explicite, 38 ND ; 2 165 associations / 954 suggestions distinctes / 996 expressions dans l’union du lot. Voir METRICS §5.8. Sur les deux lots directs, 64 expressions distinctes, 12 positives, 1 zéro, 51 ND.
  - [x] Complément Google Keyword Planner (2026-12-13) : exports historiques EN/FR, tous pays/toutes langues, Google seul, déc. 2025–nov. 2026 ; 48 lignes (32 EN et 16 FR), 37 tranches disponibles, 11 ND ; trois expressions EN absentes, déjà mesurées par Bing. Voir METRICS §5.9. Les valeurs CSV représentent des tranches, pas des volumes exacts. Fin des collectes recommandée ; aucune campagne payante nécessaire. Clôture de A2 validée ; aucune nouvelle collecte de masse prévue.
  - Orientation provisoire : préserver le titre actuel de l'accueil (« SparringPoker — Offline Texas Hold’em Trainer for Android and Windows »), sauf justification issue de la suite d'A2 ; privilégier entraînement et pratique ; relever `poker simulator` au rang de cible secondaire prioritaire grâce aux résultats orientés simulation jouable (volume ~2 600), en l’associant explicitement à l’entraînement. Tester `free poker practice` comme variante du guide existant sans promettre toutes les fonctions gratuites sans limite. `poker practice` devient une cible principale à qualifier (886 impressions, intention mixte entraînement/jeu navigateur) ; `poker offline` / `offline poker` restent secondaires ; `poker trainer` reste pertinent mais concurrence directe de marques spécialisées. Ne pas cibler solveurs / automatisation. Prioriser les guides spécialisés et prospecter les comparatifs déjà classés (Cardplayer Lifestyle, PokerSkill, PokerNews, etc.) sans dépenses ; ne pas relancer PokerListings pour une publication payante.
  - **Décision validée le 2026-12-13 : suspendre la collecte manuelle répétitive Bing** au profit d'une collecte groupée locale, en privilégiant l'API officielle. Ne pas suspendre les vérifications A1/A3 indépendantes.
  - [x] **A2.1 — Faisabilité API Bing. TEST AUTHENTIFIÉ RÉUSSI (2026-12-13), validée techniquement.** Codex inspecte le dépôt et propose un plan avant toute modification. Après validation, réaliser un test minimal en lecture seule de l'API REST/JSON officielle (`GetKeyword`, `GetKeywordStats`, `GetRelatedKeywords` selon disponibilité réelle). Vérifier authentification, paramètres pays/langue/période, couverture et limites. SOAP/POX exclus (retrait annoncé au 2026-08-31). Comparer au relevé manuel du 2026-09-12 au 2026-12-10 : `poker trainer` 398, `poker training` 91, `poker simulator` ~2 600 (arrondi UI), `offline poker trainer` ND. Ne pas assimiler ND à zéro ; ne pas supposer que les filtres API reproduisent ceux de l'interface. Critère : réponse authentifiée réelle documentée, écarts et limites identifiés, décision de poursuite validée ; sinon blocage documenté et stratégie alternative à approuver. Aucun secret transmis dans le chat, logs ou dépôt.
    - [x] Résultats authentifiés rapportés par Codex : propriété vérifiée, trois méthodes utilisables ; `Impressions` concorde avec l'UI pour les références, filtres omis concordants avec le monde et pays `us` seul avec l'UI US ; langue indépendante, période effective. Voir SEO_METRICS.md §5.6. Sémantique de `BroadImpressions`, couverture globale hors échantillon, inclusivité des bornes et écart de taille des suggestions non établis. Le JSON original et le code n'ont pas été audités ici ; aucun commit ni résultat de tests post-implémentation confirmé dans le rapport reçu.
    - A2.2 a été implémentée et exécutée par le mainteneur ; passage à A2.2 constaté. Revue du code et commit non confirmés ici.
  - [x] **A2.2 — Collecte groupée API (acceptation technique recommandée après examen des exports ; revue/commit mainteneur à confirmer).** Après validation A2.1, créer un outil Python local dans `scripts/_seo/` (structure retenue dans le plan Codex, exclusion Jekyll à vérifier), liste UTF-8 de mots-clés, paramètres explicites, CSV de synthèse et mots-clés associés, historique si disponible, métadonnées de collecte et erreurs distinctes. Respecter les quotas, temporisations et conditions du service ; tests hors réseau avec réponses simulées, documentation et exécution réelle séparée. Ne pas générer de classements fictifs. Critère : collecte reproductible de la liste sans captures manuelles ; sortie exploitable et sans secrets, erreurs/ND identifiables, tests passants, validation mainteneur.
    - Orientations A2.2 : conserver `Impressions` et `BroadImpressions` dans tous les exports concernés ; utiliser la première pour comparaison UI, sans additionner les volumes associés. Mode sans filtres par défaut (concordance mondiale observée, non garantie hors échantillon) ; omettre réellement les paramètres absents, autoriser pays et langue indépendamment. Conserver les dates réelles de l'historique et ses lacunes, sans interpolation ni zéros artificiels. Préserver la provenance des suggestions par seed ; dédupliquer uniquement les vues analytiques, ne pas interroger récursivement les suggestions. Collecter les 22 expressions initiales avec associés, historique facultatif ; limiter les requêtes. Exports uniques hors checkout (chemins résolus), secrets exclus, tests hors réseau et validation réelle locale. Pas de modification du site ni d'automatisation navigateur à ce stade.
    - [x] Première collecte authentifiée : 22 seeds, 44 HTTP 200 sans retry, 38 s, 9 volumes directs disponibles / 13 ND, 1 453 associations / 586 termes associés distincts / 600 termes dans l’union. Les références A2.1 sont reproduites. Codex rapporte 24 tests SEO et 11 IndexNow réussis, build de 58 fichiers identiques, exclusion du toolkit et refus des sorties dans le checkout. Code et tests non audités indépendamment. Voir METRICS §5.7.
  - [ ] **A2.3 — Classements et données complémentaires (conditionnel, reporté).** Aucun endpoint public de Top 10 identifié à ce stade. Évaluer les moyens officiels avant Playwright ; vérifier les conditions d'utilisation, ne pas contourner les protections ni automatiser l'authentification sans accord. Implémentation uniquement après décision distincte ; privilégier maintenant quelques recherches ciblées ou une autre source clairement identifiée. Aucun besoin démontré de Playwright à ce stade.
  - [x] **A2.4 — Google et complément éditorial.** Collectes Bing et Google terminées le 2026-12-13 ; matrice finale proposée dans METRICS §5.9. Google confirme un signal sur `poker statistics`, `poker vpip` (1k–10k/mois chacun), `poker player types` et `poker hand analysis` (100–1k chacun), et les expressions FR `entraînement poker`, `simulateur poker`, `statistiques poker` (100–1k chacun). Réviser l’ordre éditorial proposé sans renuméroter les étapes. Ne pas confondre concurrence Ads et difficulté SEO. Automatisation récurrente des performances hors du premier livrable.
  - Outils strictement locaux, séparés du site public et du pipeline de déploiement ; credentials par variable d'environnement ou mécanisme local sûr, sorties privées non publiées ni committées par défaut. Ne pas modifier le site, IndexNow, le code C++/Qt ou l'architecture responsive pour cette sous-phase. Les contraintes responsive restent applicables aux futures modifications du site.
  - Critère : matrice requêtes / intention / demande / concurrence / page cible / priorité ; éviter les sujets qui se cannibalisent. Les requêtes à intention d'automatisation ne sont pas une cible.
- [ ] **A3 — Établir la mesure initiale de performance.**
  - [x] Exports Google et Bing du 12 décembre consignés dans SEO_METRICS.md.
  - [ ] Diagnostic allégé, non bloquant pour B1 : deux tests PageSpeed Insights mobiles (accueil et screenshots), si possible avant modifications visuelles. Relever les données disponibles ; distinguer terrain et laboratoire. Pas de script/API supplémentaire. Élargir le diagnostic seulement si un problème significatif apparaît.
  - Critère : baseline limitée datée, mesures reproductibles et données manquantes indiquées explicitement ; le mainteneur peut reporter la mesure sans bloquer B1.

## 4. Phase B — Améliorations techniques

Ordre opérationnel validé le 2026-12-13 : B1 dès maintenant ; B3 puis B4 (publication conjointe de la migration) ; B5 et B6 avant clôture technique selon le plan, puis C1/C2 et C4 en priorité. B2 devient conditionnelle à un problème mesuré ; les vérifications A1/A3 restent non bloquantes, C8 peut continuer en parallèle. Pas de chantier de performance systématique.

- [ ] **B1 — Titres et descriptions SEO.** Affiner après A2 ; titres uniques, précis, orientés vers les utilisateurs ; descriptions utiles plutôt qu'une longueur arbitraire. Corriger les alertes Bing pertinentes. Préserver les URL. Examiner la hiérarchie des titres ; la cause structurelle des deux H1 bilingues sera traitée en B3, sans masquer le problème ni supprimer les traductions en attendant. Critère : métadonnées pertinentes et sans duplication involontaire, contrôles HTML et responsive. Plan B1 : conserver les titres accueil et guide ; revoir titres bots, screenshots et FAQ, et descriptions des cinq pages ; synchroniser les champs Open Graph et Twitter correspondants. Conserver les quatre autres pages si leurs métadonnées restent pertinentes. Propositions à valider dans le plan Codex sur le dépôt courant. Aucun changement de structure, de H1, de CSS/JS ou de langue à cette étape. Les traductions de métadonnées seront traitées en B3. Ne pas imposer de longueur arbitraire.
- [ ] **B2 — Images et affichage responsive (conditionnelle, reportée sauf problème significatif mesuré).** Convertir les PNG lourds en WebP lorsque la qualité reste suffisante ; générer des tailles adaptées via srcset/sizes, garder une version haute définition si agrandissement utile, dimensions explicites, chargement différé hors écran et priorité à l'image principale. Comparer poids et mesures A3 sans dégrader la lisibilité. Critère : baisse mesurée du poids transféré, aucun défaut visuel.
- [ ] **B3 — URL distinctes EN/FR.** Garder les URL anglaises actuelles ; proposer `/fr/` et des pages françaises localisées. Évaluer un générateur Python depuis les sources bilingues ; le plan devra préciser templates, ressources partagées, pipeline de génération/déploiement et maintenance. Une page publiée = une langue principale, `html lang` correct, un H1 principal, titre/description localisés, canonical propre, hreflang EN/FR réciproques (x-default si approprié). Pas de redirection automatique qui empêche l'accès à une langue. Critère : pages générées complètes, accessibles directement sans JavaScript, traductions et ressources cohérentes. B3 et B4 sont deux sous-étapes revues séparément, mais ne publier la migration qu'une fois B4 également validée.
- [ ] **B4 — Navigation, sitemap, IndexNow.** Sélecteur de langue sous forme de liens HTML vers les pages correspondantes ; liens internes adaptés à la langue, sitemap incluant uniquement les URL canoniques indexables, lastmod fiable en cas de modification significative ; robots.txt et scripts IndexNow conservés/adaptés et testés. Pas de notification répétitive sans changement. Critère : navigation et découverte cohérentes en EN/FR, tests des liens et soumissions ; documentation du déploiement.
- [ ] **B5 — Données structurées.** Conserver SoftwareApplication ; ajouter Article et BreadcrumbList là où pertinents, uniquement avec données réelles et visibles ; adapter Open Graph aux langues ; vérifier la syntaxe et la conformité, sans supposer de gain de classement. Critère : balisage valide et cohérent.
- [ ] **B6 — Validation globale mobile et PC.** Exécuter tous les contrôles communs sur les pages EN/FR, tests navigateur et captures représentatives ; vérifier les performances comparées aux mesures A3 disponibles (ou consigner leur absence) et l'état des URL après déploiement. Critère : pas de régression bloquante et résultats documentés.

## 5. Phase C — Enrichissement éditorial

Ordre proposé après A2 (à valider) : C1/C2 d’abord, puis C4 (statistiques VPIP/PFR et correction des faiblesses) comme premier test spécialisé ; C3 et C6 ensuite, puis C5/C7. Google fournit un signal de demande pour Read/Review/Improve malgré les ND Bing : voir METRICS §5.9. Guide débutant Texas Hold’em orienté premier entraînement : proposition supplémentaire à fort volume potentiel, à tester sans retarder les guides à forte adéquation produit ; non encore approuvée. Ne pas renuméroter C3–C9. Difficulté SEO et conversion inconnues ; maintenir les quatre piliers et la localisation FR. Pour chaque guide : intention distincte, contenu original, exemples vérifiables, illustrations légères si utiles, traduction FR, intégration à la navigation et au sitemap, liens internes pertinents, CTA honnête et non intrusif. Vérifier la lisibilité mobile et prévoir une mesure des impressions/clics sur l'URL. Ne pas présenter les observations des bots comme des résultats universels de poker ; distinguer simulation, hypothèse et observation.

- [ ] **C1 — Créer la rubrique Poker Training Guides.** Page centrale `articles/index.html` (URL publique canonique à fixer dans le plan) et équivalent FR. Organiser selon les quatre piliers, liens depuis le site et vers les guides existants ; pas de rubriques vides.
- [ ] **C2 — Enrichir le guide existant.** Conserver `/articles/how-to-practice-poker-offline.html` ; ajouter une routine pratique, exemples et liens avec Opponent Reading, Replay, coaching et Progress Tracking. Éviter les doublons avec de futurs guides.
- [ ] **C3 — Guide Opponent Reading.** « How to Identify Different Poker Player Types » : profils, observations, limites des échantillons, exercice de lecture sans profil révélé.
- [ ] **C4 — Guide d'analyse des faiblesses.** Titre de travail proposé : « Poker Statistics Explained: VPIP, PFR and How to Find Leaks » ; interpréter les statistiques réellement disponibles, prioriser une faiblesse, travailler puis réévaluer. Ne pas présenter SparringPoker comme HUD pour le jeu en ligne.
- [ ] **C5 — Guide de progression.** « How to Track Your Poker Progress » : périodes comparables, taille d'échantillon, limites des résultats bruts.
- [ ] **C6 — Guide de revue des mains.** « How to Review Your Own Poker Hands » : décisions, contexte disponible, biais de résultat, exemple de replay.
- [ ] **C7 — Guide d'analyse IA.** « How to Use ChatGPT to Analyze Poker Decisions » : analyse après la main, limites de l'IA et partage volontaire, pas de RTA.
- [ ] **C8 — Liens internes et externes.** Maillage entre guides et fonctionnalités ; poursuivre les contacts éditoriaux spécialisés et partenaires complémentaires en parallèle, sans achat de liens. Préserver la base de prospects du 28 novembre ; ne pas relancer systématiquement des demandes déjà engagées (Uptodown en attente).
- [ ] **C9 — Mesurer et décider.** Bilans à 30, 60 et 90 jours après déploiement significatif, puis mensuellement ; comparer fenêtres de même durée, annoter les changements, distinguer requêtes de marque, hors marque et non détaillées. Conserver, modifier ou abandonner les expérimentations selon les données ; ne pas attribuer automatiquement un changement à une action particulière.

## 6. État de référence et décisions

| Date | Décision / observation | Statut |
|---|---|---|
| 2026-11-28 | Base de backlinks concurrents créée ; acquisition gratuite et médias poker prioritaires. | Historique |
| 2026-12-12 | Portage Linux reporté ; SEO Google/Bing prioritaire. | Validé |
| 2026-12-12 | Exports de performances et archive du site v1.7 disponibles ; conservation du positionnement Practice / Read / Review / Improve. | Référence |
| 2026-12-13 | Roadmap progressive, responsive sur toutes les pages, documents de suivi acceptés. | Validé |
| 2026-12-13 | Google : 6 URL indexées, 7 exclues, sitemap accepté (9 découvertes). Bing : 11 URL indexées dans la vue filtrée, 5 alertes SEO. | A1 partiel |
| 2026-12-13 | Vérification de l'archive : les 9 pages HTML ont chacune deux H1 (EN/FR) ; les recommandations Bing n'en signalent qu'une. Correction structurelle prévue en B3. | Observation / décision de planification |
| 2026-12-13 | Captures complémentaires : 3 exclusions Google du sitemap identifiées ; les deux sitemaps sont traités ; guide indexé par Bing mais non indexé dans le rapport Google. | Observation A1 |
| 2026-12-13 | Prioriser l'inspection Google du guide ; support et resources ne justifient pas de réécriture pour la seule indexation. Démarrer A2 en parallèle des vérifications résiduelles. | Recommandation de travail ; aucune action webmaster exécutée |
| 2026-12-13 | Premier lot A2 : 8 recherches Bing ; première ligne affichée pour `offline poker trainer` ; 6 volumes ND. Conservation du titre actuel de l’accueil recommandée à titre provisoire, pas de modification déployée. | Observation / recommandation à valider |
| 2026-12-13 | Deuxième lot A2 : Top 10 de `poker simulator` principalement orienté jeu/simulation jouable plutôt que calculateurs ; priorité secondaire relevée. `free poker practice` à explorer ; garder le positionnement et le titre de l’accueil à titre provisoire. | Observation / recommandation à valider |
| 2026-12-13 | Automatisation A2 validée : API REST/JSON Bing en premier, collecte manuelle répétitive suspendue ; Playwright conditionnel, Google par import groupé. | Validé ; aucun code ni appel authentifié réalisé |
| 2026-12-13 | A2.1 : faisabilité authentifiée réussie selon le rapport Codex ; collecte sans filtres concordante avec les références mondiales ; recommandation de lancer A2.2. | Résultat rapporté ; approbation mainteneur A2.2 à confirmer |
| 2026-12-13 | A2.2 : collecte réelle complète et cohérente ; `poker practice` 886, `poker simulator` 2 554, `free poker practice` 474. Priorité aux intentions d’entraînement ; pas de Playwright pour le moment. | Acceptation technique recommandée ; revue/commit mainteneur à confirmer |
| 2026-12-13 | Les sept requêtes pédagogiques initiales sont ND et les suggestions sont souvent hors sujet ; compléter par un lot EN/FR et Google, puis concentrer les efforts sur les pages existantes et C2. | Orientation proposée, à valider |
| 2026-12-13 | Deuxième collecte groupée : 42 seeds, 38 ND, 1 zéro, 3 positives ; apprentissage débutant mieux documenté que les thèmes spécialisés. Recommander la fin des recherches Bing, Google en dernier complément facultatif, C2 puis test débutant sans abandonner Read/Review/Improve. | Observation / orientation à valider |
| 2026-12-13 | Google Keyword Planner : signal confirmé pour entraînement, statistiques/VPIP, profils et analyse de mains ; priorité C4 spécialisée proposée après C1/C2. Maintenir le FR et tester le guide débutant sans en faire la priorité absolue. Fin des recherches A2 recommandée. | Observation / orientation à valider |
| 2026-12-13 | A2 clôturée ; B1 prioritaire ; A3 limité à deux tests mobiles non bloquants et B2 conditionnelle. Préparer les métadonnées à partir de l’archive du 12 décembre et de la matrice de recherche. | Orientation validée ; textes et plan Codex à approuver |

## 7. Journal des interventions

| Date | Étape | Action et résultat | Commit / déploiement | Suite |
|---|---|---|---|---|
| 2026-12-13 | A1/A3 | Initialisation des documents, collecte des captures, vérification des exports et de l'archive. Aucune modification du site. | Non applicable | Terminer A1, puis A2/A3. |
| 2026-12-13 | A1 | Sept captures complémentaires analysées ; ROADMAP et METRICS v1.1. Statut du guide et exclusions Google consignés. Aucune demande d'indexation ni modification du site effectuée par l'assistant. | Non applicable | Inspection Google du guide, confirmation des URL restantes ; A2 en parallèle. |
| 2026-12-13 | A2 | Huit captures Keyword Research analysées ; ROADMAP et METRICS v1.2 ; matrice initiale et pistes de prospection. Aucun changement du site. | Non applicable | Compléter A2 et A3 ; A1 résiduel à confirmer. |
| 2026-12-13 | A2 | Six captures complémentaires analysées ; ROADMAP et METRICS v1.3 ; classements manquants complétés et priorités ajustées. Aucun changement du site. | Non applicable | Lot pédagogique ciblé, Google/FR selon disponibilité ; A1 et A3 résiduels. |
| 2026-12-13 | A2.1–A2.4 | ROADMAP v1.4 : sous-étapes d’automatisation définies ; prompt de planification Codex préparé. METRICS v1.3 inchangé (aucune nouvelle mesure). | Non applicable | Valider le plan Codex, puis tester l’API officielle en lecture seule. |
| 2026-12-13 | A2.1 | ROADMAP v1.5 et METRICS v1.4 : synthèse du test authentifié Codex, limites et exigences A2.2. Aucun changement du site par cet assistant. | Non confirmé | Revue/validation mainteneur, puis A2.2 ; collecte initiale des 22 termes. |
| 2026-12-13 | A2.2 | ROADMAP v1.6 / METRICS v1.5 : vérification des trois exports réels ; corpus dédupliqué et priorités provisoires ; lot complémentaire proposé. | Non confirmé | Revue/commit du mainteneur ; complément ciblé A2 et A3, puis B1. |
| 2026-12-13 | A2.4 (Bing) | ROADMAP v1.7 / METRICS v1.6 : deuxième collecte vérifiée, priorités et matrice consolidées, listes Google EN/FR préparées. Aucun changement du site. | Non confirmé | Import groupé Google si accessible, A1/A3 résiduels, puis validation B1. |
| 2026-12-13 | A2.4 (Google) | ROADMAP v1.8 / METRICS v1.7 : lecture des deux exports historiques, matrice finale proposée, limites et données manquantes consignées. Aucun changement du site. | Non applicable | Valider clôture A2 et ordre éditorial ; compléter A1/A3, puis B1. |
| 2026-12-13 | B1 (préparation) | ROADMAP v1.9 : réordonnancement des priorités, audit des 9 pages de l’archive et propositions de métadonnées. Aucune modification du site, aucune nouvelle mesure. | Non applicable | Faire inspecter le dépôt courant par Codex ; approuver le plan puis implémenter B1 seule. |

À chaque étape, ajouter une entrée et ne cocher que les tâches réellement validées. Préserver les anciennes entrées et les identifiants. Les versions complètes des fichiers peuvent être remplacées après relecture du diff Git ; un patch ciblé est préférable si le mainteneur a ajouté d'autres changements. Pour les étapes futures, fournir le fichier courant ou son contenu si nécessaire afin de ne pas écraser des modifications locales.

## 8. Références techniques officielles

- [Google — Rapport d'indexation](https://support.google.com/webmasters/answer/7440203)
- [Google — Rapport Sitemaps](https://support.google.com/webmasters/answer/7451001)
- [Google — Inspection d'URL](https://support.google.com/webmasters/answer/9012289)
- [Google — Versions localisées](https://developers.google.com/search/docs/specialty/international/localized-versions)
- [Google — Descriptions de résultats](https://developers.google.com/search/docs/appearance/snippet)
- [Bing — Site Explorer](https://www.bing.com/webmasters/help/site-explorer-c680da37)
- [Bing — Inspection d'URL](https://www.bing.com/webmasters/help/url-inspection-55a30305)
- [Bing — Webmaster Guidelines](https://www.bing.com/webmasters/help/webmaster-guidelines-30fba23a)

- [Bing — API officielle REST/JSON et retrait SOAP/POX](https://learn.microsoft.com/en-us/bingwebmaster/)
- [Bing — Authentification API](https://learn.microsoft.com/en-us/bingwebmaster/getting-access)
- [Bing — Référence des méthodes API](https://learn.microsoft.com/en-us/dotnet/api/microsoft.bing.webmaster.api.interfaces.iwebmasterapi)
