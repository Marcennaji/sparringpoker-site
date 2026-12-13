# SparringPoker — SEO Metrics

- Version : 1.1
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

Bing Keyword Research, capture du 12 décembre, 3 mois, filtres affichés All : `poker offline` ~1 400 impressions ; `offline poker` 528. Demande globale, pas visibilité du site ; somme illustrative ~1 928, non assimilable à des internautes uniques. Aucun volume disponible ici pour les termes d'entraînement prioritaires.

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

Les captures et exports peuvent être conservés séparément dans un emplacement privé. Si le dépôt est public, vérifier que les chiffres commerciaux et rapports que l'on souhaite garder confidentiels n'y sont pas commités ; ne pas y ajouter de secrets ni de données personnelles.
