# SparringPoker — Audit éditorial et linguistique EN/FR

**Date :** 14 décembre 2026  
**Source :** archive `sparringpoker-site-14122026.zip` (18 pages publiques, 9 fragments bilingues, manifeste, templates, CSS, JS, données de version et captures).  
**Statut :** recommandations à valider avant publication ; aucune modification du site ni de ses sources.

## 1. Synthèse et priorité

La séparation linguistique a correctement conservé les contenus français et anglais. Le principal problème est éditorial : une partie des textes français donne l'impression d'être traduite de l'anglais, avec des calques, des formulations abstraites, des anglicismes non nécessaires et une terminologie poker non uniformisée. La migration B3 n'était pas une réécriture : ces défauts ont été conservés, et les tests de préservation de contenu ne pouvaient pas les détecter.

**Priorité avant publication :** accueil, guide, bots, captures, FAQ, confidentialité (exactitude terminologique) et libellés communs. Relire également l'intégralité du changelog, dont les notes techniques anciennes concentrent beaucoup d'incohérences lexicales. Corriger l'assistance et les ressources au même passage. Préserver les faits, les fonctionnalités, les conditions commerciales et la structure. Ne pas rouvrir le chantier d'architecture.

### Le titre signalé par Marc

Dans l'archive, le H1 de `fr/index.html` et de la branche française du fragment `_site_src/pages/index.html` est exactement « Entraînement au poker hors ligne », réparti en deux spans : « Entraînement au » et « poker hors ligne ». Le titre SEO est « SparringPoker — Entraînement au poker hors ligne sur Android et Windows ». Le H1 anglais est « Offline poker training ».

Aucune occurrence de « Poker hors ligne entraînement » ou de « robot(s) » dans le texte éditorial français des neuf pages. `meta name="robots"` est une directive technique, non un texte visible, et ne doit pas être modifié.

Le titre signalé et la traduction « robots » sont compatibles avec une traduction automatique par le navigateur de la page anglaise, éventuellement depuis un ancien aperçu. Cette explication n'est pas démontrée. Pour vérifier : ouvrir directement `http://127.0.0.1:8004/fr/` si le serveur tourne encore, désactiver la traduction automatique et vérifier `document.documentElement.lang` (`fr`) ainsi que `location.pathname` (`/fr/`) dans la console du navigateur. Tester un nouvel aperçu de l'archive si nécessaire. Ne pas remplacer le H1 français correct et ne pas désactiver la traduction automatique pour l'ensemble du site : les visiteurs d'autres langues peuvent en bénéficier.

## 2. Charte terminologique à appliquer

Principe : écrire en français comme un joueur de poker francophone, et non traduire mot à mot ni accumuler du jargon. Préserver les noms exacts des fonctions/boutons quand ils sont cités comme tels ; vérifier les chaînes FR de l'application actuelle si elles sont disponibles. Un débutant peut recevoir une courte explication à la première occurrence d'un terme spécialisé, sans le remplacer partout.

| Terme | Convention recommandée |
|---|---|
| Bot | un bot, des bots ; jamais robot dans le discours produit |
| Profils | Ultra-Tight, Tight, Loose, Maniac ; ne pas renommer un profil Ultra-Serré. Tight-aggressive (TAG) pour décrire un style ; conserver le libellé officiel lorsqu'il s'agit d'un nom affiché. |
| Range | une range, des ranges ; éventuellement « éventail de mains » en explication |
| Board | le board ; expliquer « cartes communes » si nécessaire ; éviter « tableau » |
| Blinds | les blinds, la petite blind (SB), la grosse blind (BB) ; uniformiser « blindes » / « blinds » selon cette convention |
| Streets | une street, les streets ; flop, turn, river ; jamais « rivière » ; préférer « tour d'enchères » lorsqu'on parle réellement des règles |
| Action | un fold, un call, un check, un raise, un 3-bet, un 4-bet, un check-raise, un all-in ; verbes français naturels (se coucher, suivre, miser, relancer, faire tapis) ou checker, folder selon le contexte |
| Showdown | le showdown ; « abattage » seulement comme explication ou libellé UI attesté |
| Position | en position, hors de position, en début/fin de parole, au bouton ; garder UTG, MP, CO, BTN, SB, BB |
| Formats | Heads-Up, Short Handed, Full Ring, 6-max (conserver les noms de formats du produit) |
| Autres termes poker | stack, short stack, deep stack, leak, tilt, spot, kicker, top pair, overpair, outs, equity/équité, c-bet, value bet, value raise, thin value, bluff-catch, cold-call, squeeze, multiway, runout, SPR, MDF, VPIP, PFR, GTO, solveur |
| Alternatives françaises naturelles | cote du pot, cotes implicites, tirage, couleur, quinte, brelan, full, paire, jetons, pot principal, pots secondaires, taille de mise, historique des mains, statistiques |
| Replay | le Replay (nom de l'écran), revoir une main, replay d'une main ; pas « relecture » ou « rejeu » en texte produit courant |
| Coaching | coaching personnalisé ; conseils par ordre de priorité plutôt que conseils priorisés/retours affinés |
| Opponent Reading / Progress Tracking | « lecture des adversaires » / « suivi de progression » en français courant ; citer le nom anglais en complément à la première occurrence si utile ou si c'est le nom réel dans l'interface ; ne pas alterner arbitrairement |
| Prompt, bug, Premium | conserver ; « un achat unique, sans abonnement » ; ne pas confondre Premium et un autre canal d'achat |
| Anglicismes ordinaires | traduire patterns de taille de mise → habitudes de sizing / de taille de mise ; guard → garde-fou ; early position → début de parole ; feedback → conseils/retour sur vos décisions ; gameplay → jeu/moteur de jeu selon contexte |
| Typographie | apostrophes cohérentes, accents, espace avant : ; ? ! et %, 500 000, 840 000, 2,5 × ; ne pas modifier la valeur des chiffres, exemples de mains ni libellés réellement cités |

Références de terminologie (usage francophone, non prescriptions absolues) : [Lexique Club Poker](https://www.clubpoker.net/lexique-poker), [range](https://www.clubpoker.net/range/definition-346), [leak](https://www.clubpoker.net/leak/definition-255), [glossaire PokerStars FR](https://www.pokerstars.fr/poker/learn/strategies/termes-et-glossaire-du-poker/). Les préférences de genre ou de graphie ci-dessus sont une convention éditoriale SparringPoker ; plusieurs variantes existent dans les usages.

## 3. Accueil (`_site_src/pages/index.html`)

**Priorité très élevée.** Le H1 et son titre SEO sont bons. Les phrases doivent être raccourcies et rendues plus concrètes. Les deux paragraphes d'introduction parlent très tôt du fonctionnement des bots et des solveurs, alors que le visiteur cherche d'abord à comprendre comment s'entraîner. Conserver ces précisions, sans les laisser obscurcir l'intérêt produit.

### Proposition de réécriture de l'introduction

- Kicker : « Votre partenaire d’entraînement au poker » (le H1 précise déjà « hors ligne »).
- H1 : **Entraînement au poker hors ligne** (inchangé).
- Premier paragraphe : « SparringPoker vous permet de vous entraîner au Texas Hold’em sur Android et Windows, face à des bots aux styles de jeu variés. Calibrés à partir de statistiques de poker, ces bots suivent des règles et adaptent certaines décisions à votre façon de jouer. »
- Deuxième paragraphe : « Jouez avec des jetons virtuels, analysez vos mains et progressez grâce à vos statistiques et au coaching personnalisé. SparringPoker est un outil d’entraînement, pas un solveur GTO. Si vous le souhaitez, vous pouvez aussi soumettre vos décisions à un assistant IA externe à l’aide d’un prompt préparé par l’application. »
- CTA : « Essayer gratuitement — 300 mains » ; à proximité, préciser « Toutes les fonctionnalités, sans compte ni moyen de paiement. »
- Promesse courte : « Sans publicité dans le jeu », « Aucun compte requis », « Jeu hors ligne », « Premium : achat unique ».

### Corrections représentatives à intégrer dans une relecture complète

| Texte existant | Proposition |
|---|---|
| Une boucle d'entraînement complète | Un entraînement complet |
| Jouez. Lisez. Analysez. Progressez. | Jouez. Observez. Analysez. Progressez. |
| 02 · LIRE | 02 · OBSERVER |
| Jouez des situations réalistes | Entraînez-vous dans des situations réalistes |
| La version 1.7 relie entraînement réaliste, lecture des adversaires, analyse des décisions et progression dans le temps. | Avec SparringPoker 1.7, entraînez-vous, apprenez à lire vos adversaires, analysez vos décisions et suivez votre progression. |
| Déduisez le style des adversaires | Apprenez à lire vos adversaires |
| afin d'entraîner réellement votre capacité d'observation | pour apprendre à identifier leur style de jeu à partir de leurs actions |
| Analysez ce que vous avez réellement fait | Analysez vos décisions |
| Voyez l'évolution, pas seulement un instantané | Mesurez vos progrès d'une session à l'autre [préférer « d'une période à l'autre » si les périodes ne sont pas des sessions] |
| Nouveau dans la 1.7 · Suivi de progression | Nouveau dans la version 1.7 · Suivi de progression |
| Voyez si votre jeu progresse réellement | Mesurez vos progrès |
| décidez ce qui mérite votre attention ensuite | identifiez vos prochains axes de travail |
| Transformez le coaching en boucle de progression continue plutôt qu'en simple diagnostic ponctuel. | Utilisez les conseils du coaching pour travailler vos points faibles et suivre vos progrès. |
| Entraînez-vous à lire les joueurs sans connaître la réponse | Apprenez à identifier le style de vos adversaires |
| construisez votre propre lecture avant de la vérifier | faites-vous votre propre idée de leur style, puis vérifiez-la |
| Affrontez les mêmes archétypes calibrés sans voir leur étiquette à l'avance. | Affrontez les mêmes profils de bots, sans connaître leur style à l'avance. |
| Les statistiques brutes sont utiles, mais ce n'est pas une fin en soi. | Les statistiques sont utiles, mais elles ne suffisent pas à elles seules. |
| Conseils priorisés | Vos priorités de travail |
| Voyez ce qui est solide et ce qui mérite votre attention ensuite. | Identifiez vos points forts et les aspects de votre jeu à travailler en priorité. |
| Préflop, blinds, flop, postflop et habitudes au showdown. | Sélection des mains préflop, défense des blinds, jeu postflop et discipline au showdown. [Vérifier la liste de domaines affichés ; ne pas supprimer l'analyse spécifique du flop.] |
| Fais/faites analyser chaque décision | Faites analyser vos décisions (le paragraphe précise « décisions volontaires ») |
| Les bots reposent sur des tendances poker distinctes | Les bots reproduisent différents styles de jeu |
| 500k+ | Plus de 500 000 (vérifier le rendu ; ne pas modifier le chiffre de calibrage) |
| Tout est débloqué pour vous permettre de juger le produit complet. | Essayez toutes les fonctionnalités avant de décider. |
| 300 premières mains / Essai complet | 300 premières mains / Essai gratuit complet |
| Tables 6-max illimitées | Mains illimitées sur des tables 6-max |
| Jeu hors ligne complet, français / anglais / espagnol | Jeu hors ligne, en français, anglais et espagnol |
| Conservez la boucle d'entraînement complète | Accédez à toutes les fonctionnalités |
| Un achat. Aucun abonnement. Toutes les fonctions définitivement. | Un achat unique, sans abonnement, pour accéder à toutes les fonctionnalités. |
| Confidentiel par conception | Vos données restent sous votre contrôle |
| Vos données de poker restent locales — et vous pouvez les emporter | Vos données de poker restent sur votre appareil |
| Vos statistiques n'y sont pas prisonnières | Vous pouvez transférer vos statistiques vers un autre appareil. |
| Installation alternative hors Microsoft Store | Installation directe, sans passer par le Microsoft Store |
| Contactez le support | Contactez l’assistance |

Le paragraphe sur les mesures d'usage doit être reformulé pour être compréhensible, sans affaiblir ni élargir les déclarations de la politique de confidentialité. Éviter la phrase catégorique « Les mains, cartes, décisions et statistiques de poker ne sont jamais envoyées » sans qualification : préciser « ne sont jamais incluses dans ces mesures d’usage » et garder la phrase sur les partages volontaires. Appliquer le même contrôle à l'anglais ; voir section 12.

## 4. Bots (`_site_src/pages/bots.html`)

**Priorité très élevée.** Conserver les quatre profils nommés, les informations sur l'adaptation et le calibrage, et la distinction avec les solveurs GTO. Le ton actuel est parfois trop littéral.

| Texte existant | Proposition |
|---|---|
| Des adversaires crédibles pour un entraînement utile | Des bots réalistes pour progresser |
| Entraînez-vous face à des adversaires aux personnalités vraiment différentes | Entraînez-vous contre quatre profils de bots |
| Quatre adversaires. Quatre défis. | Quatre styles de jeu, quatre défis. |
| L'Ultra-Tight ... représente généralement des ranges plus fortes | Le bot Ultra-Tight joue peu de mains. Lorsqu'il entre dans un pot, sa range est généralement plus forte. |
| le jeu positionnel | le jeu en position / l'utilisation de la position |
| le profil le plus proche d'une base TAG conventionnelle | le profil tight-aggressive (TAG) le plus classique |
| la défense face à l'agression, le bluff-catching | la défense face à l'agressivité, le bluff-catch (savoir quand payer un bluff) |
| Le Maniac est volontairement plus volatil | Le Maniac joue volontairement de façon plus imprévisible |
| Ils peuvent commencer à s'adapter à votre façon de jouer | Des bots qui s'adaptent à votre jeu |
| dans un format de table | dans un format de jeu donné |
| Certains patterns de taille de mise | Vos habitudes de sizing (taille des mises) |
| Comment nous maintenons la crédibilité des bots | Comment nous testons et calibrons les bots |
| les métriques poker standard | les statistiques de poker de référence |
| le déroulement de mains complètes | des mains complètes, du début à la fin |
| continuation bets | c-bets (continuation bets à la première occurrence si utile) |
| REJEU DES CAS PARTICULIERS | REPLAY DES SITUATIONS PARTICULIÈRES / TESTS DE SITUATIONS PARTICULIÈRES |
| Empêcher le retour des erreurs difficiles | Éviter la réapparition de bugs complexes |
| rester dans la suite de régression | être intégrées aux tests de non-régression |
| Les différences doivent être intentionnelles | Des différences de style voulues, pas des erreurs |
| Les profils plus serrés et plus larges doivent rester réellement différenciés. | Les profils tight et loose doivent conserver des ranges et des comportements distincts. |
| structurellement perdant à long terme | perdant à long terme en raison même de son style de jeu |
| leur propension à continuer dans un coup | leur tendance à poursuivre une main |
| 0 compte requis | Aucun compte requis (si le design exige un chiffre : « 0 — compte à créer ») |
| Toute cette ingénierie sert simplement à produire des adversaires réellement différents | Ces tests et ce calibrage permettent de proposer des adversaires aux styles distincts |
| un stockage local ne signifie donc pas qu'elles restent prisonnières d'une seule installation | Vous pouvez donc conserver vos statistiques ou les transférer vers un autre appareil. |

Vérifier que la dernière affirmation sur l'export des stats reste qualifiée par l'accès à toutes les fonctionnalités (essai ou Premium), comme indiqué plus haut.

## 5. Captures (`_site_src/pages/screenshots.html`)

**Priorité élevée.** Présenter les fonctions avec des phrases concrètes et conserver le vocabulaire poker.

| Texte existant | Proposition |
|---|---|
| De l'entraînement à une progression mesurable | Entraînez-vous, analysez votre jeu, mesurez vos progrès |
| voyez comment votre propre jeu évolue dans le temps | suivez l'évolution de votre jeu |
| compare les périodes précédente et récente en tenant compte de la quantité de données pertinente pour chaque statistique | compare votre jeu récent aux périodes précédentes, en tenant compte de la taille de l'échantillon propre à chaque statistique |
| Construisez votre lecture avant de révéler le profil | Identifiez le style de vos adversaires avant de le révéler |
| entraîner volontairement votre capacité à déduire leurs tendances | apprendre à reconnaître leurs tendances à partir de leurs actions et de leurs statistiques |
| Sachez quoi travailler ensuite | Identifiez vos prochains axes de travail |
| Vos statistiques accumulées sont transformées en conseils priorisés | Le coaching analyse vos statistiques et vous indique quoi travailler en priorité |
| Travaillez le format que vous voulez | Choisissez votre format de jeu |
| créer la séance que vous souhaitez travailler | adapter votre séance à vos objectifs |
| Transformez vos observations en indices concrets | Appuyez-vous sur les statistiques de vos adversaires |
| Essayez le produit complet | Essayez toutes les fonctionnalités |
| Toutes les fonctionnalités sont débloquées pendant les 300 premières mains | Toutes les fonctionnalités sont gratuites pendant les 300 premières mains |

Méta description : « Découvrez les fonctionnalités de SparringPoker : statistiques de poker, coaching personnalisé, lecture des adversaires, replay des mains et suivi de progression. »

**Captures réellement en anglais :** les sept fichiers affichés sur cette page, et les cinq utilisés sur l'accueil (sous-ensemble des sept), présentent une interface anglaise. Inspection visuelle effectuée. Idéalement créer de véritables captures de la version française actuelle de l'application, surtout les deux écrans de coaching/statistiques et le Replay. Utiliser les attributs `data-src-en/fr` et les liens d'agrandissement localisés déjà supportés par le générateur. Ne pas retraduire artificiellement les pixels, ne pas inventer d'écran. Si les captures FR ne sont pas disponibles, les garder provisoirement, avec éventuellement une mention courte de l'interface illustrée en anglais. Ne pas retarder la publication pour ce seul point.

## 6. FAQ (`_site_src/pages/faq.html`)

**Priorité élevée.** Plusieurs passages sont corrects mais trop administratifs. Simplifier tout en préservant les droits et limitations.

| Texte existant | Proposition |
|---|---|
| Essai, Premium, fonctionnement hors ligne, licences, statistiques et support. | Essai gratuit, Premium, jeu hors ligne, licences, statistiques et assistance. |
| sans limite de mains, sur des tables 6-max | sans limite du nombre de mains, sur des tables 6-max |
| Qu'analyse le coaching personnalisé ? | Que vous apprend le coaching personnalisé ? |
| Statistiques accumulées localement | statistiques enregistrées sur votre appareil |
| Licences & Achats | Licences et achats |
| J'ai acheté sur Google Play, puis-je l'utiliser sur Windows ? | J'ai acheté Premium sur Google Play. Puis-je l'utiliser sur Windows ? |
| canaux de licence Premium distincts | modes d'achat de Premium distincts |
| Premium via DirectWindows relève du canal de licence de l'édition Windows autonome | Si vous avez installé SparringPoker directement sous Windows, votre achat Premium est lié à cette édition. |
| Les achats et droits d'utilisation ne sont pas automatiquement interchangeables ni transférables | Un achat Premium effectué sur l'un de ces canaux ne donne pas automatiquement accès à Premium sur les autres. |
| Le droit d'utilisation lié à l'achat est distinct des données de jeu. | Le transfert de vos statistiques est indépendant de votre achat Premium. |
| export/import des statistiques | exportation et importation des statistiques (ou sauvegarde et restauration selon l'action réelle) |
| historique statistique | statistiques enregistrées |
| Le bot tight a suivi mon 3-bet avec 75s, comment est-ce possible ?!! (et questions similaires) | Comment le bot Tight a-t-il pu call mon 3-bet avec 75s ? |
| Juger une décision isolée sans son contexte complet suffit rarement à conclure qu'elle était incorrecte. | Une décision ne peut pas toujours être évaluée sans connaître le contexte de la main. |
| tailles de stack | taille des stacks |
| ranges standards d'ouverture ou de call | ranges d'open ou de call habituelles |
| enquêterons sur le comportement du bot | vérifierons la décision du bot à partir de l'historique complet |

**Cohérence à corriger :** la FAQ sur la réinstallation conseille directement « Exporter les stats », alors que les autres pages précisent que la sauvegarde nécessite toutes les fonctions débloquées. Ajouter la condition (pendant les 300 premières mains ou avec Premium) après confirmation du fonctionnement. Même clarification en anglais. Vérifier les libellés réels des boutons « Exporter les stats », « Importer les stats », « Copier » dans l'application actuelle, sans modifier l'application.

## 7. Guide pédagogique (`_site_src/pages/articles/how-to-practice-poker-offline.html`)

**Priorité très élevée :** cet article est destiné à l'acquisition organique et doit être agréable à lire. Conserver le H1 et les arguments, mais écrire un vrai texte pédagogique français. Ne pas transformer cette tâche en développement de C2 ni ajouter de nouvelles affirmations techniques.

| Texte existant | Proposition |
|---|---|
| Jouer davantage de mains n'aide vraiment que si l'entraînement vous permet de comprendre et d'améliorer vos décisions. | Jouer plus de mains ne suffit pas : pour progresser, il faut comprendre ses décisions et apprendre de ses erreurs. |
| passer son temps d'étude dans des environnements conçus avant tout pour jouer plutôt que pour apprendre | consacrer votre temps à des plateformes conçues pour jouer plutôt que pour apprendre |
| L'entraînement hors ligne crée un autre cadre : de la répétition sans pression financière. | Hors ligne, vous pouvez répéter les situations de jeu sans pression financière. |
| Le but est la pratique délibérée | L'objectif est de s'entraîner avec méthode |
| sans laisser le résultat d'un seul pot dominer la séance | sans que le résultat d'un seul pot fausse votre jugement |
| La discipline de sélection dépend de la position. | Votre range de départ dépend de votre position. |
| Une main correcte au bouton peut être un fold évident en début de parole. | Une main que vous pouvez jouer au bouton devra parfois être foldée sans hésitation en début de parole. |
| de petites fuites s'accumulent vite | de petits leaks peuvent vous coûter beaucoup de jetons à long terme |
| Lecture des profils adverses | Lire ses adversaires |
| Les adversaires tight, loose, agressifs ou très volatils n'appellent pas les mêmes adaptations. | On ne joue pas de la même façon contre un joueur tight, loose ou très agressif. |
| les chiffres bruts ne suffisent pas | les statistiques seules ne suffisent pas |
| Blind defense | Défense des blinds (libellé du guide français) |
| Entrez-vous dans trop de pots, ou de manière trop passive ? | Jouez-vous trop de mains préflop ? Êtes-vous trop passif ? |
| Abandonnez-vous trop souvent — ou défendez-vous trop large ? | Foldez-vous trop souvent vos blinds, ou les défendez-vous avec une range trop large ? |
| L'écran de coaching actuel ... votre jeu accumulé | Le coaching de SparringPoker analyse votre jeu à partir des mains que vous avez jouées. |
| la couche de coaching aide à déterminer la prochaine priorité | le coaching vous indique les points à travailler en priorité |
| réduit l'écart entre mesure et action | permet de passer du constat à des conseils concrets |
| joueurs très serrés, ... tight-aggressive standards, ... loose-aggressive | joueurs ultra-tight, tight-aggressive (TAG), loose-aggressive (LAG) et maniacs |
| 300 mains avec toutes les fonctionnalités avant le mode gratuit permanent | 300 premières mains gratuites avec toutes les fonctionnalités, puis jeu gratuit illimité avec des fonctions réduites |
| Le but n'est pas de jouer de l'argent. Le but est de s'entraîner. | Ici, l'objectif est de progresser au poker, sans miser d'argent réel. |
| répétition accompagnée de feedback | entraînement régulier et analyse de vos décisions |
| Essayez l'expérience SparringPoker complète pendant 300 mains | Essayez gratuitement toutes les fonctionnalités pendant vos 300 premières mains |

Le titre SEO actuel est naturel ; le garder. Remplacer le kicker « Entraînement poker » par « Entraînement au poker ». Veiller à expliquer brièvement VPIP, PFR, range ou leak là où cela aide le lecteur novice, sans réécrire substantiellement le guide ni inventer de seuils statistiques.

## 8. Confidentialité (`_site_src/pages/privacy.html`)

**Priorité élevée pour l'exactitude.** Il s'agit d'une politique, non d'une page marketing : garder toute la précision, ne pas raccourcir de façon à perdre des engagements, ne pas modifier la portée des traitements, les seuils, durées, finalités, base légale ou droits. Pas de nouvelle affirmation de conformité juridique.

| Texte existant | Proposition |
|---|---|
| application d'entraînement « offline-first » | application d'entraînement conçue pour fonctionner hors ligne |
| données d'entraînement poker | données relatives à votre entraînement au poker |
| Vos cartes et tableaux | Vos cartes privatives et les cartes communes (boards) |
| statistiques de joueur | statistiques des joueurs |
| Une main sélectionnée ne quitte l'application que ... | Une main n'est partagée en dehors de l'application que lorsque vous choisissez de l'exporter, de la partager ou de l'analyser avec un service d'IA. |
| La version 1.7.0 inclut | À partir de la version [à confirmer : le changelog mentionne 1.6.4] |
| vous décidez si et où vous souhaitez le coller | vous choisissez de le coller ou non dans le service de votre choix |
| un petit nombre d'événements | un nombre limité d'événements |
| une tranche large de temps écoulé ou de nombre de mains | une catégorie de durée écoulée ou de nombre de mains (plage large, sans valeur précise) |
| le mois de cohorte de la première main | le mois au cours duquel la première main a été jouée |
| un identifiant aléatoire créé séparément pour la relance de cet événement | un identifiant aléatoire propre à cet événement, utilisé en cas de nouvelle tentative d'envoi |
| les identifiants de relance pour éviter les doublons | les identifiants de nouvelle tentative d'envoi afin d'éviter les doublons |
| compteurs agrégés à faible cardinalité | compteurs agrégés avec un nombre limité de catégories |
| un échec de ces mesures n'affecte jamais le jeu | un échec de transmission de ces mesures n'affecte jamais le fonctionnement du jeu |
| n'inscrivent pas l'installation et ne mettent en file ni n'envoient ces événements | n'enregistrent pas l'installation pour ce dispositif et ne mettent aucun de ces événements en file d'attente ni ne les envoient |
| Base légale, conservation et vos droits | Base légale, conservation des données et droits des utilisateurs |
| Données jamais incluses ... cartes, tableaux | cartes privatives, cartes communes ... |
| l'état du coaching | les données relatives au coaching [vérifier que la formulation conserve bien l'état enregistré, et pas une nouvelle catégorie] |
| après confirmation de sa réception | après confirmation de sa réception (déjà correct) |
| Google Play Billing / Microsoft Store / Stripe / User-Agent | conserver les noms techniques et les rôles exacts |
| données d'entraînement poker | données relatives à votre entraînement au poker |

Proposition d'introduction plus lisible : « SparringPoker est une application d'entraînement au poker conçue pour fonctionner hors ligne. Cette politique décrit les données de jeu traitées sur votre appareil, les mesures d'usage minimales que certaines versions publiques approuvées peuvent transmettre sans identifiant persistant, les partages volontaires avec des services d'IA et les traitements liés aux achats. »

La métadescription française actuelle est cohérente. Conserver sa portée, ainsi que l'information sur les mesures d'usage. La date de mise à jour de la politique ne doit pas être changée automatiquement pour de simples corrections de traduction. Signaler toute clarification substantielle au propriétaire.

## 9. Historique des versions (`_site_src/pages/changelog.html`)

**Priorité moyenne à élevée :** c'est la page qui contient le plus de jargon et de traductions maladroites. Réviser chaque version, y compris les anciennes, en prenant l'anglais comme référence de sens. Conserver les numéros, dates, valeurs, exemples, portée et résultats techniques. Les chaînes de l'UI réellement citées peuvent garder leur traduction historique.

| Version | Texte existant | Proposition |
|---|---|---|
| Intro | Modifications publiées de SparringPoker ... corrections de gameplay | Retrouvez les nouveautés, améliorations du coaching, ajustements du calibrage des bots et corrections du jeu. |
| 1.7.7 | résultats à l'abattage | résultats du showdown |
| 1.7.7 | Relectures de mains plus lisibles | Replay des mains plus lisible |
| 1.7.7 | cartes privatives | cartes privatives (correct) |
| 1.7.7 | bouton du donneur | bouton du dealer (ou « bouton » si contexte évident) |
| 1.7.6 | jetons engagés ... tour de mise en cours | jetons engagés pendant le tour d'enchères en cours |
| 1.7.6 | calls à tapis incomplets | calls all-in avec un stack insuffisant pour payer la totalité de la mise |
| 1.7.6 | la meilleure main possible | les nuts (meilleure main possible), selon le lectorat |
| 1.7.6 | checker en dernier de parole ... tenter de gagner un peu plus | check back avec une paire fragile plutôt que chercher une thin value |
| 1.7.5 | droits de réouverture propres à chaque joueur | règles de réouverture des enchères propres à chaque joueur |
| 1.7.5 | quintes flush hauteur cinq | quintes et quintes flush au 5 (A-2-3-4-5) [éviter une répétition avec le mot « quintes » précédent] |
| 1.7.4 | jalons d'utilisation | seuils d'utilisation |
| 1.7.4 | mode Profils masqués | vérifier le nom historique exact de Hidden Profiles, sans le confondre avec la fonction Opponent Reading |
| 1.7.2 | opportunités de 3-bet | occasions de 3-bet |
| 1.7.2 | flops et turns atteints | flops et turns joués |
| 1.7.0 | le prochain domaine qui mérite votre attention | les prochains points de votre jeu à travailler |
| 1.6.4 | export complet/de débogage | export complet de la main, destiné notamment au débogage |
| 1.6.4 | jeu blind contre blind | jeu SB contre BB / blind contre blind |
| 1.6.4 | tapis d'urgence avec un stack très court | shoves lorsque le stack devient très court (sans modifier les circonstances techniques) |
| 1.6.4 | poursuivent leurs tirages forts ... lorsque le prix est correct | continuent avec leurs tirages forts ... lorsque les cotes le justifient |
| 1.6.4 | mains à une paire | mains avec une seule paire |
| 1.6.4 | all-in agressif | all-in constituant une mise ou une relance (vérifier le sens exact de la règle) |
| 1.6.4 | deux exécutions de production ... contrôles de réconciliation et de stratégie | deux campagnes indépendantes de simulation en configuration de production ... contrôles de cohérence et de stratégie [garder 840 000 mains par campagne] |
| 1.6.2 | une fuite à corriger | un leak à corriger |
| 1.6.2 | top paire / kicker faible | top pair avec un kicker faible |
| 1.6.2 | board se paire | le board double une carte / le board devient pairé |
| 1.5.0 | tendances des joueurs (serré/large/agressif/passif) | tendances des joueurs (tight, loose, agressif, passif) |
| 1.5.0 | résistance passive | adversaires tight qui continuent de payer sans relancer (vérifier que cela restitue le sens voulu) |
| 1.4.5 | micro all-ins | très petits all-ins |
| 1.4.5 | patterns d'agression multi-streets | tendances d'agressivité sur plusieurs streets |
| 1.4.4 | en position early | en début de parole |
| 1.4.4 | broadways dépareillés faibles | broadways offsuit faibles |
| 1.4.4 | range d'appel | range de call |
| 1.4.4 | Le guard cold-caller | Un garde-fou tenant compte de la présence d'un cold-caller |
| 1.4.4 | connecteurs assortis faibles (57s, 86s) | mains suited faibles (57s, 86s) ; voir incohérence EN/FR section 12 |
| 1.4.4 | refuser les tirages aux cotes | priver les tirages de cotes suffisantes |
| 1.4.4 | des appels rentables sur tirage | des calls rentables avec un tirage |
| 1.4.4 | value-raise | value raise / relance pour value |
| 1.4.4 | quand une couleur complète | quand le board permet une couleur |
| 1.4.4 | boards trois-flush | boards avec trois cartes de la même couleur |
| 1.4.4 | un nouveau guard semi-bluff | un nouveau garde-fou pour les semi-bluffs |
| 1.4.4 | une main nulle | une main sans équité significative / un bluff pur (vérifier le sens de pure air dans la source anglaise) |
| 1.4.3 | pour une valeur faible | en thin value |
| 1.4.3 | équité de range borderline | équité de range limite |
| 1.4.3 | plancher basé sur les pot-odds pour les seuils d'appel post-flop | seuil minimal de call postflop fondé sur les cotes du pot |
| 1.4.2 | bot Ultra-Serré | bot Ultra-Tight |
| 1.4.2 | valeur étroite | thin value |
| 1.4.2 | il passe dans ces situations (river, après « ne mise plus ») | il checke dans ces situations, à confirmer sur le texte EN « checks » |
| 1.4.2 | l'écran de relecture | l'écran de Replay |
| 1.4.1 | ne se couchait plus à tort ... face à une 3-bet | ne folde désormais plus à tort ... face à un 3-bet |
| 1.4.0 | détecteur de fuites | détecteur de leaks (ou libellé exact de l'écran) |
| 1.4.0 | appel excessif ... à la rivière ... fuite au showdown | calls trop fréquents ... à la river ... pertes de jetons au showdown |
| 1.3.1 | mauvais gameplay sur le check-raise au turn | leak lié aux check-raises au turn |
| 1.3.1 | boards tendus | boards riches en tirages |
| 1.2.6 | fuites exploitables | leaks exploitables |
| 1.2.5 | stack court ... si la relance engage le stack du joueur | short stack ... si la relance rend le joueur pot-committed |
| 1.2.4 | fenêtre glissante (25 mains) pour le replay | Replay des 25 dernières mains |

**Attention aux formulations historiques :** v1.3.1 EN indique aussi que tous les styles passent le détecteur de leaks intégré dans chaque format, détail absent de la FR ; v1.3.0 EN donne également cette précision alors que la FR parle seulement de « statistiques cohérentes et attendues ». Rétablir ces détails si les déclarations anglaises sont exactes, sans les transformer en promesse générale d'inexploitabilité. Les résultats décrivent des tests de versions données, pas une garantie actuelle.

## 10. Ressources et assistance

### Ressources (`_site_src/pages/resources.html`)

- « Lectures optionnelles » → « Pour aller plus loin ».
- « Ressources poker » → « Ressources pour progresser au poker » ou « Ressources poker » si un libellé de navigation doit rester court ; le titre SEO actuel est bon.
- « Sites et outils poker indépendants » → « Sites et outils de poker indépendants, pour compléter votre entraînement ».
- « Guides, tests et informations sur les plateformes poker » → « Guides, tests et informations sur les plateformes de poker ».
- Conserver la description de The Poker Agent et la distinction avec un partenaire commercial, une affiliation ou une salle d'argent réel. Ne pas inventer de relation commerciale.
- « Visiter le site externe » → « Découvrir The Poker Agent » (si le caractère externe reste indiqué).

### Assistance (`_site_src/pages/support.html`)

- « Support » → « Assistance » dans le kicker et la navigation française ; le titre SEO est déjà « Assistance ».
- « Pour les licences, les problèmes d'installation, les bugs ou les questions sur une décision prise par un bot, envoyez-nous un message. » → « Une question sur votre licence, un problème d'installation, un bug ou une décision de bot qui vous surprend ? Contactez-nous. »
- « votre plateforme/modèle d'appareil et, pour un signalement de gameplay, suffisamment de contexte pour reproduire la main » → « Précisez votre version de SparringPoker, votre système et le modèle de votre appareil. Si vous signalez un problème de jeu, ajoutez les informations nécessaires pour reproduire la main. »
- Conserver l'adresse de contact et le lien FAQ.

## 11. Éléments communs, métadonnées et accessibilité

- `_site_src/templates/footer.html` : « Captures » → « Captures d’écran » si le rendu reste correct ; « Fonctionnement des bots » est correct ; « Support » → « Assistance » ; conserver « Versions » (déjà validé pour le rendu mobile). Le lien « Ressources poker » existe seulement dans le footer de l'accueil (anglais et français). Ce n'est pas une erreur de traduction ; une harmonisation ultérieure du maillage pourra le rendre visible ailleurs, mais pas de changement de navigation non demandé dans cette passe.
- Sur les pages internes, « Retour à la présentation » → « Retour à l’accueil » quand le lien mène à l'accueil. Les titres de boutons doivent être explicites (« Essayer gratuitement », « Télécharger SparringPoker »).
- `_site_src/pages.json` : conserver les titres SEO français corrects (notamment accueil, bots, guide). Modifier uniquement les descriptions qui gagnent réellement en naturel. Préserver les métadonnées anglaises B1 ; une incohérence commerciale EN doit être signalée et traitée avec accord explicite.
- `SCHEMA_DESCRIPTION_FR` dans `_site_src/build.py` : remplacer « adversaires aux règles calibrées statistiquement et au comportement adaptatif » par « bots aux styles de jeu variés, calibrés à partir de statistiques et capables d'adapter certaines décisions à votre jeu ». Proposition complète : « Entraînement au Texas Hold’em hors ligne sur Android et Windows face à des bots calibrés à partir de statistiques, qui adaptent certaines décisions à votre jeu. Lecture des adversaires, replay des mains, statistiques, coaching personnalisé et suivi de progression. » Ne pas changer le type ou les autres faits de SoftwareApplication (B5 séparée).
- Alt text, labels ARIA, titres de liens et descriptions sociales : traduire avec les mêmes conventions. Les alt text actuels sont majoritairement bons, mais éviter « lecture des adversaires ... identités masquées » si le sens précis est celui du profil stratégique, non d'une identité personnelle réelle.
- CTA et formulations commerciales : préciser « 300 premières mains gratuites avec toutes les fonctionnalités » et « jeu gratuit illimité après l’essai, avec fonctions réduites ». Ne jamais présenter le jeu gratuit comme intégralement débloqué.
- Utiliser le vouvoiement dans les deux genres ; éviter des phrases contenant trop de concepts abstraits. Pas de tutoiement soudain, de nouvelles garanties ni de répétitions SEO forcées.

## 12. Cohérence factuelle EN/FR et entre pages — à confirmer avec le propriétaire

| Point | Éléments observés | Traitement |
|---|---|---|
| Date d'introduction de l'analyse IA | Le changelog EN/FR v1.6.4 (15/09/2026) annonce la nouvelle fonction « AI review of my decisions » ; la confidentialité EN dit « Version 1.7.0 and later includes », FR « La version 1.7.0 inclut ». Ce n'est pas une contradiction logique stricte (1.7.0 peut inclure une fonction déjà introduite), mais la rédaction peut suggérer une date d'introduction différente. | Vérifier les versions réellement concernées ; si confirmé, « Depuis la version 1.6.4 » ou éviter le numéro si le propriétaire préfère. Aligner EN/FR. |
| Statistiques adverses du prompt IA | Accueil EN/FR : statistiques disponibles « à ce moment-là » ; confidentialité et changelog EN/FR : statistiques disponibles au début de la main. | Vérifier l'implémentation actuelle. Distinguer le contexte à chaque décision du snapshot des stats au début de la main si c'est bien le fonctionnement. |
| Export des stats | Accueil et bots : avec fonctions débloquées ; FAQ réinstallation sans cette condition ; seconde FAQ avec la condition ; dernier paragraphe bots sans la condition. | Clarifier les limitations sur chaque page sans modifier l'offre. |
| Envoi de données | Accueil EN/FR : données de poker « jamais envoyées », immédiatement suivi d'une possibilité de partage volontaire/IA. La politique distingue précisément les mesures d'usage et les partages volontaires. | « Ne sont jamais incluses dans les mesures d'usage » ou « ne sont pas envoyées automatiquement par SparringPoker » selon le comportement confirmé. Ne pas revendiquer l'absence totale de télémétrie. |
| 57s et 86s (v1.4.4) | FR « connecteurs assortis » ; EN « suited connectors ». Ces deux exemples ont un rang intermédiaire manquant, ce sont des suited one-gappers, pas des connecteurs consécutifs. | Faire vérifier l'exemple et la catégorie : conserver les cartes, corriger la dénomination en EN/FR si confirmé. |
| Résultats de calibrage v1.3.0/1.3.1 | Les détails sur le détecteur de leaks présentés en anglais sont absents/atténués en français. | Restaurer la précision historique si les faits sont confirmés. |
| Comptes et achats | « Aucun compte » signifie aucun compte SparringPoker ; les stores peuvent demander leur propre compte pour installation/achat. La politique l'explique indirectement. | Garder la promesse, préciser « Aucun compte SparringPoker » si besoin ; ne pas prétendre supprimer les comptes des stores. |
| Captures UI | Sept captures en anglais sur la page française. | Préparer captures françaises réelles ; vérification séparée de la version de l'application. |
| Date et version affichées | `assets/version.json` : 1.7.7, 29/11/2026, installateur v1.7.7 ; première entrée du changelog cohérente. Sections « Nouveau dans la 1.7 » cohérentes avec la version majeure mais pourraient être moins datées dans une future révision. | Pas de mise à jour de version ni de lien de téléchargement dans cet audit. |

Ne pas corriger arbitrairement les divergences factuelles : les signaler, obtenir les réponses nécessaires et aligner les deux langues. Les règles commerciales (achat unique, canaux distincts, essai 300 mains, version gratuite durable, Premium, absence de publicité dans le jeu) sont globalement cohérentes dans l'archive.

## 13. Contrôles techniques effectués sur l'archive

- Les neuf pages FR existent, ont `lang="fr"`, un seul H1, des titres et descriptions propres, une canonical FR, des alternates réciproques. Les pages EN existent aux URL historiques. La génération vers un aperçu temporaire a réussi ; le validateur interne du générateur contrôle liens, fragments et assets. Le sitemap régénéré correspond textuellement à celui de l'archive.
- Comparaison de chaque HTML généré dans cet aperçu avec le fichier fourni : le contenu textuel et le balisage sont identiques, à l'exception des deux paramètres de cache de CSS/JS sur chaque page. Les sources françaises et les fichiers publics concordent.
- L'archive est en CRLF. Le générateur calcule le SHA-256 de `assets/site.css` et `assets/site.js` sur les octets bruts, et compare un output existant normalisé LF à un résultat généré pouvant être CRLF. Les empreintes de l'archive, après normalisation LF, sont précisément celles présentes dans les HTML fournis (CSS `c381518d3b24`, JS `634050c301db`). Les empreintes brutes CRLF diffèrent (`2e7c24fb9ecc`, `b5fa85e7a172`). En conséquence `build.py --check` a signalé les 18 HTML obsolètes dans la copie extraite, même si les contenus sont identiques après retrait de ces paramètres. Ce n'est pas un défaut linguistique et ne démontre pas un échec dans le checkout Git de Marc. Faire vérifier le comportement sous Windows/avec `core.autocrlf` et corriger seulement si reproductible ou justifié ; utiliser des fins de ligne cohérentes et des comparaisons symétriques si une correction est nécessaire. Ne pas relancer une migration ni adopter les fichiers legacy.
- Tests IndexNow : 13/13 ; tests SEO : 24/24. Tests du générateur : 11 réussis, deux erreurs liées à l'absence de `.git` et des commits historiques `788157f` / `2b685f8`, un échec de comparaison CRLF/LF. Les résultats Codex dans son dépôt Git ne sont pas remis en cause par ces seules limites d'archive. Relancer dans le véritable checkout.
- Les captures ont été examinées visuellement ; aucun test navigateur responsive complet, aucune validation Jekyll et aucune vérification du déploiement public effectués lors de cet audit. Pas de consultation du code actuel de l'application : libellés UI et divergences fonctionnelles à confirmer.

## 14. Mise en œuvre recommandée (avant publication)

Créer un commit éditorial distinct sur `seo/b3-b4-multilingual`, après avoir committé B4. Nom proposé : `content: polish French poker terminology and localized copy`.

1. Éditer les neuf fragments bilingues, le footer, les métadonnées FR pertinentes et la description FR du SoftwareApplication à leur source. Ne pas modifier manuellement les pages générées. Considérer ce rapport comme un guide de correction, non une liste exhaustive de remplacements mécaniques ; choisir les formulations finales en contexte, vérifier les neuf pages en entier.
2. Établir la charte terminologique ci-dessus dans une courte section de `_site_src/MAINTENANCE.md` (ou un fichier de style interne simple) pour les futurs articles. Ne pas introduire de framework, de nouvelle dépendance ou de traduction automatique à l'exécution.
3. Signaler les points factuels de la section 12 pour validation. Préserver les textes EN et les métadonnées B1, sauf correction factuelle explicitement approuvée. Préserver les noms d'ancres, URLs, balises hreflang, liens de téléchargement, design et offre produit. Ne pas changer les dates `lastmod` en fonction de l'heure de génération.
4. Régénérer les 18 pages avec le générateur existant ; contrôler `--check`, les trois suites et les liens. Vérifier le diff anglais (identique sauf changement explicitement approuvé ou cache justifié) et le diff français complet. Vérifier la lisibilité sur 360, 430, 768 et 1440 px, avec une attention particulière au H1, aux cartes de prix, aux boutons et au footer ; les changements de texte peuvent modifier les hauteurs, ce n'est pas une régression en soi.
5. Prévisualiser les neuf URL FR directement, navigateur sans traduction automatique. Fournir un aperçu et un rapport de validation, puis attendre la revue de Marc. Relancer la validation finale de l'artefact Pages avant publication. Aucun commit/push/déploiement ni notification IndexNow par l'assistant de codage.

Les corrections factuelles confirmées et la qualité du texte français priment sur un lancement immédiat. Les captures françaises et une éventuelle amélioration technique CRLF peuvent être traitées séparément si elles ne bloquent pas le checkout. B5, B6 et la phase C restent hors périmètre de cette passe éditoriale.
