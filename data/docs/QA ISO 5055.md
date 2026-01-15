![](_page_0_Picture_0.jpeg)

### DANS LE CADRE D'UN PROJET ACADÉMIQUE DE LA MATIÈRE QUALITÉ LOGICIEL

![](_page_0_Picture_2.jpeg)

![](_page_0_Picture_3.jpeg)

Réalisé par : Chedly CHAHED - Kmar MLAYHI - Oumaima MZOUGHI - Siwar LABASSI

Sous l'encadrement de : Dr Sana BEN ABDALLAH

3 ème INLOG 2 2025-2026

QA ISO 5055 Page 1 of 108

# **MEMBRES DU GROUPE**

![](_page_1_Picture_1.jpeg)

**Chedly CHAHED** 

![](_page_1_Picture_3.jpeg)

Kmar Mlayhi

![](_page_1_Picture_5.jpeg)

Oumaima Mzoughi

![](_page_1_Picture_7.jpeg)

Siwar Labassi

3 ème INLOG2 2025-2026

QA ISO 5055 Page 2 of 108

# PLAN 1 Introduction 2 Historique et Contexte de la Norme ISO/IEC 5055 3 Dimensions de la qualité selon ISO 5055 4 Dette technique 5 Outils et exemples 6 Conclusion

QA ISO 5055 Page 3 of 108

# **INTRODUCTION**

# *CONSTRUISONS LES LIENS !*

![](_page_3_Picture_2.jpeg)

![](_page_3_Picture_3.jpeg)

![](_page_3_Picture_4.jpeg)

### [Bienvenue](https://view.genially.com/68e383936cd39636fae91c0b/interactive-content-vous-allez-acheter-une-maison) Chez Samsara Oumaima

Nous serons votre guide idéal pour trouver la maison qui vous correspond.

1

QA ISO 5055 Page 4 of 108

![](_page_4_Picture_0.jpeg)

# *Qualité du code source ?*

[Brainstorming](https://app.wooclap.com/events/JSJEER/questions/68e6c1d78f2241d5b85a0023) together

2

QA ISO 5055 Page 5 of 108

![](_page_5_Figure_0.jpeg)

### Étape 1 : Contexte – ISO 25000 et ISO 25010

La famille ISO/IEC 25000 (SQuaRE) fournit un cadre pour évaluer la qualité des logiciels, et ISO/IEC 25010 définit 8 caractéristiques de qualité telles que fiabilité, sécurité et maintenabilité. Les normes comme ISO 25023 mesurent surtout la qualité au niveau comportemental et non au niveau des problèmes spécifiques du code source, créant un besoin d'évaluation plus précise.

### Étape 2 : Création de CISQ (2010)

Le Consortium for Information & Software Quality (CISQ) a été cofondé en 2010 par l'OMG et le SEI de Carnegie Mellon pour développer des standards open-source d'évaluation du logiciel. Son objectif principal était de compléter ISO 25000 specifiquement les 4 caracteristiques (..) du l'iso 25010 en mesurant automatiquement la qualité structurelle du code source.

### Étape 3 : Développement des mesures au niveau du code source CISQ a conçu des mesures automatisées pour évaluer la fiabilité, la sécurité, la maintenabilité et la performance du code source. Ces mesures identifient les problèmes précis dans le code et permettent de produire des standards actionnables pour améliorer la qualité logicielle avant le dép loiement.

### Étape 4 : Consolidation et publication ISO/IEC 5055

Ces mesures ont été regroupées dans le standard OMG "Automated Source Code Quality Measures" et publiées par ISO le 31 mars 2021 sous ISO/IEC 5055:2021. Elles couvrent fiabilité, sécurité, résilience et confidentialité, avec l'inclusion de Safety prévue après la mise à jour d'ISO 2 5010.

QA ISO 5055 Page 6 of 108 \*\*\*\*\*\*\*\*\*\*

CISQ (Consortium for Information & Software Quality) est un consortium qui élabore des standards internationaux pour automatiser la mesure de la qualité des logiciels et promouvoir le développement de logiciels sécurisés, fiables et dignes de confiance. Ses travaux permettent de créer des standards soutenus par l'industrie pour mesurer la taille des logiciels, leur qualité structurelle et la dette technique (Technical Debt) à partir du code source. Ces standards sont utilisés par de nombreuses organisations informatiques, prestataires de services IT et éditeurs de logiciels pour contracter, développer, tester, valider et déployer des applications logicielles.

QA ISO 5055 Page 7 of 108

![](_page_7_Figure_0.jpeg)

### \*\*\*\*\*\*\*\*\*\*

CISQ (Consortium for Information & Software Quality) est un consortium qui élabore des standards internationaux pour automatiser la mesure de la qualité des logiciels et promouvoir le développement de logiciels sécurisés, fiables et dignes de confiance. Ses travaux permettent de créer des standards soutenus par l'industrie pour mesurer la taille des logiciels, leur qualité structurelle et la dette technique (Technical Debt) à partir du code source. Ces standards sont utilisés par de nombreuses organisations informatiques, prestataires de services IT et éditeurs de logiciels pour contracter, développer, tester, valider et déployer des applications logicielles.

QA ISO 5055 Page 8 of 108

![](_page_8_Figure_0.jpeg)

QA ISO 5055 Page 9 of 108

![](_page_9_Figure_0.jpeg)

Mesurables automatiquement dans le code (niveau "structurel")

Ces quatre dimensions se traduisent par des faiblesses structurelles détectables de façon fiable par analyse statique (ex. CWE pour la sécurité, gestion d'erreurs, complexité, couplage, accès aux données).

ISO 5055 formalise une liste de faiblesses sévères et leurs patrons de détection, ce qui permet des mesures reproductibles (densité, ratio de conformité, sigma, etc.). ISO

+2

csrc.nist.gov

+2

### Priorité risque & confiance logicielle

Ce quatuor couvre les risques qui créent le plus de dégâts côté opérations et réputation : pannes (fiabilité), latence/saturation (performance), brèches (sécurité), et dette technique qui paralyse l'évolution (maintenabilité). Ce sont les facteurs "socles" de la fiabilité/opérabilité d'un système et de sa résilience, mis en avant par CISQ et les praticiens (finances, télécoms, administrations, industriels). CISQ

+1

Alignement direct avec le modèle ISO/IEC 25010

Ces 4 caractéristiques sont définies dans 25010 et ISO 5055 en fournit la traduction instrumentée au niveau code. L'idée est de compléter les mesures surtout "externes/comportementales" de

QA ISO 5055 Page 10 of 108 25023 par des indicateurs internes avant-coup (pendant le dev) pour éviter que les faiblesses structurelles ne se manifestent en production.

CISQ

+2

CISQ

+2

QA ISO 5055 Page 11 of 108

# **ISO 5055**

Des recherches approfondies montrent que 90 % des problèmes de production logicielle sont dus à seulement 8 % des défauts logiciels : des défauts d'architecture\* .

Sans surprise, ce sont aussi les plus difficiles à détecter. -Rado Nikolov dirigeant du marketing produit et la communication de la plateforme d'intelligence logicielle CAST

- La nouvelle norme ISO 5055 ( [ISO/IEC](https://www.iso.org/standard/80623.html) 5055 ) répond **à ce défi** en fournissant des règles d'ingénierie pour identifier et prévenir les failles critiques.
- Cet ensemble de règles permet d'évaluer **le fonctionnement interne des systèmes logiciels** selon quatre critères essentiels : la sécurité, la fiabilité, la maintenabilité et l' efficacité des performances.
- Ces facteurs déterminent le degré de fiabilité, de sécurité et de résilience d' un système logiciel.

[https://www.oteria.fr/blog-oteria/vulnerabilite-en](https://www.castsoftware.com/pulse/iso-5055-standard-explained_is-your-software-rock-solid-efficient-and-safe) [cybersecurite#quest-ce-quune-vulnerabilite-en-cybersecurite](https://www.castsoftware.com/pulse/iso-5055-standard-explained_is-your-software-rock-solid-efficient-and-safe)

7

Selon l'article ecrit par : Rado Nikolov : 90% des problèmes qui surviennent une fois un logiciel en production (donc utilisé en conditions réelles) proviennent d'un faible pourcentage, seulement 8%, des défauts logiciels. Ces défauts-là sont des défauts d'architecture du logiciel, c'est-à-dire des erreurs structurelles ou conceptuelles dans la façon dont le logiciel est conçu et organisé.

Ces défauts d'architecture sont également les plus difficiles à détecter avant que le logiciel ne soit déployé.

QA ISO 5055 Page 12 of 108

![](_page_12_Figure_0.jpeg)

\*\*Dans le cadre ISO 5055, on parle de « weaknesses » comme éléments détectés par analyse statique et comptabilisés pour mesurer les qualités internes (maintenabilité, sécurité, etc.) de l'application.

"Cette slide résume parfaitement la relation fondamentale entre la faiblesse et la vulnérabilité

\*\*En bas, nous avons la 'Faiblesse', que l'on peut décrire comme la 'Cause fondamentale'. C'est la racine du problème, le défaut de conception ou de mise en œuvre.

 Une faiblesse est un défaut structurel ou de conception au sein du code ou de l'architecture logicielle — un élément latent qui, s'il n'est pas corrigé, peut conduire à un problème plus grave.

\*\*En haut, nous avons la 'Vulnérabilité'. C'est la manifestation concrète et exploitable de cette faiblesse.

\*\*Faille / Vulnérabilité: est une faiblesse ou un défaut exploitable — c'est-à-dire une condition dans laquelle un acteur malveillant, ou une situation non prévues, peut tirer parti de cette faiblesse pour compromettre la confidentialité, l'intégrité ou la disponibilité d'un système.

QA ISO 5055 Page 13 of 108

![](_page_13_Figure_0.jpeg)

« Maintenant qu'on a compris la différence entre faiblesse et vulnérabilité, on va passer à un référentiel très important qui classe justement les faiblesses les plus fréquentes dans le code :

le CWE, Common Weakness Enumeration.

- --> je ne vais pas tout lire, je vais vous laisser compléter les mots manquants grâce aux hints qu'on vous a donnés.
- \*\*Au final on peut dire que le

CWE = la base de données mondiale des faiblesses du code, vous trouvez dans l'email que nous avons envoyé le livre officiel de l'ISO5055 dedans vous trouvez la liste des CWE !

QA ISO 5055 Page 14 of 108

![](_page_14_Figure_0.jpeg)

« Maintenant qu'on a compris la différence entre faiblesse et vulnérabilité, on va passer à un référentiel très important qui classe justement les faiblesses les plus fréquentes dans le code :

le CWE, Common Weakness Enumeration.

--> je ne vais pas tout lire, je vais vous laisser compléter les mots manquants grâce aux hints qu'on vous a donnés.

\*\*Au final on peut dire que le

CWE = la base de données mondiale des faiblesses du code, vous trouvez dans l'email que nous avons envoyé le livre officiel de l'ISO5055 dedans vous trouvez la liste des CWE !

https://cwe.mitre.org/about/index.html

QA ISO 5055 Page 15 of 108

![](_page_15_Figure_0.jpeg)

Maintenant, regardez le centre du diagramme :

Les petites icônes indiquent à quel moment on introduit des faiblesses dans le logiciel.

Pendant le Design, on introduit déjà une faiblesse (1).

Pendant le Development, on en ajoute encore deux (2).

Ce sont des faiblesses CWE :

des erreurs de conception ou de programmation qui ne sont pas encore des vulnérabilités, mais qui vont le devenir si elles ne sont pas détectées.

Ensuite, regardez la partie "Vulnerabilities Discovered" :

les faiblesses qui n'ont pas été corrigées vont être découvertes beaucoup plus tard, souvent au moment du déploiement ou en phase de maintenance.

Et là… ça devient une vulnérabilité exploitable.

Et maintenant la partie la plus importante :

la barre de coût en bas.

Elle montre que :

Corriger une faiblesse pendant la phase de design coûte presque rien!

Corriger la même faiblesse devenue vulnérabilité après le déploiement coûte énormément plus cher → jusqu'à des milliers de dollars.

Même pendant les tests, il peut en apparaître.

### Donc l'idée clé :

Plus on détecte les faiblesses tôt dans le cycle de vie, moins on aura de vulnérabilités et

QA ISO 5055 Page 16 of 108 moins ça coûtera cher au projet.

Connaître les faiblesses qui entraînent des vulnérabilités permet aux développeurs de logiciels, aux concepteurs de matériel et aux architectes de sécurité de les éliminer avant le déploiement, lorsque c'est beaucoup plus facile et économique de le faire

QA ISO 5055 Page 17 of 108

![](_page_17_Picture_0.jpeg)

# **1- RELIABILITY - FIABILITÉ DU CODE**

Selon iso 5055, la fiabilité mesure **le risque** de **défaillances potentielles** d'une application et **la stabilité** d'un système **lorsqu'il est confronté à des conditions inattendues.**

Elle représente le degré selon lequel un système, un produit ou un composant **exécute** les fonctions spécifiées, dans des conditions données, pendant une période de temps déterminée.

- ISO 25010 : évalue la fiabilité du logiciel en fonctionnement (est-ce qu'il tombe souvent en panne ?).
- ISO 5055 : évalue la fiabilité du code source (y a-t-il des erreurs dans le code qui peuvent provoquer ces pannes ?).

Source: CISQ – Code Quality Standards: Reliability

6

Avant de passer au prochain critère d'ISO 5055, je vais vous demander de retrouver une définition parmi les papiers du tableau.

Je cherche la définition de la fiabilité du code, c'est-à-dire Reliability.

Selon (ISO/IEC 25010)

La fiabilité est la capacité du système ou du composant à maintenir un niveau de performance spécifié,

sous des conditions spécifiées et pendant une période spécifiée.

### En d'autres termes :

"Le logiciel est fiable s'il fonctionne correctement sans panne ni erreur pendant une durée donnée." Tolérence aux pannes

QA ISO 5055 Page 18 of 108

![](_page_18_Figure_0.jpeg)

« Maintenant qu'on a vu ce qu'est une faiblesse, on va regarder quelques exemples concrets dans le référentiel CWE.

J'ai choisi cinq faiblesses et j'ai préparé des hints.

Chacun peut venir choisir un hint, deviner de quel type de faiblesse il s'agit, et l'expliquer au groupe. : Les hints donneront juste une idée,

QA ISO 5055 Page 19 of 108

![](_page_19_Figure_0.jpeg)

- L' IOException peut se produire ? par expl :
- +Le fichier est corrompu ou illisible.
- +Le support de stockage (disque dur) rencontre une erreur. /Une défaillance empêche la lecture.
- +Le fichier a été supprimé ou verrouillé pendant que tu le lis.
- Tous ces cas déclenchent une IOException.
- Si fr.read() lance une IOException :
- +L'exécution est immédiatement arrêtée.
- +La ligne fr.close() n'est jamais atteinte.
- ==> Donc le fichier reste ouvert → fuite de ressource.
- \*\* Explications

try (FileReader fr = new FileReader(filename))

On utilise try-with-resources, qui est un mécanisme Java moderne.

Tout objet qui implémente AutoCloseable (comme FileReader) sera automatiquement fermé à la fin du bloc try, même si une exception survient.

Pourquoi on enlève fr.close() ?

Avant, on écrivait fr.close() manuellement → risque qu'une exception avant cette ligne empêche la fermeture → fuite.

QA ISO 5055 Page 20 of 108 Avec try-with-resources, Java s'occupe de fermer le fichier automatiquement → plus besoin de fr.close() explicite.

--------------

FileReader fr = new FileReader(filename);

- → Ouvre un fichier pour le lire (par exemple "books.txt"). ( nasna fi objet de type file reader bsh nakra byh)++ bsh nekhou espace mel mémoire je charge fyh el gichier mteeiii Cela réserve une ressource du système (comme une porte ouverte vers le fichier). int c = fr.read();
- → Essaie de lire le premier caractère du fichier.

fr.close();

- → Ferme le fichier (libère la ressource).
- \*\*Si le fichier est vide, corrompu, supprimé pendant la lecture, ou que tu n'as pas les droits de lect ure,

la méthode read() peut lancer une exception de type IOException.

 Quand une exception est lancée, Java interrompt immédiatement l'exécution du reste de la mét hode.

Donc les lignes suivantes (comme fr.close()) ne s'exécutent jamais.

 Résultat : le fichier reste ouvert dans la mémoire du programme = "fuite de ressource": n'est pas libérée correctement.

hata ken namel thro lel exception ca ne ressoulu pas le probeleme mta ressources kaadet akeka ! maynjamsh lfichier ysaker rouhou wahdou w ken ahan lmethode edhyka nedilha fi barsha blayes bsh nekel barsha ressources --> système mtei yekefff !!

- ==> donc hatyna le 3 lignes el critique fi TRY !w baed catch besh el exception eli thrweha tokhrej fel catch; ken saret moshkla fili fel try l methode kol tekef w elle sera annulée ! ==> try with ressources; deja try hatyneha fe ligne mtaaa eli allouuina fiha el ressource pour lire ! donc fel java howa ki tsyr moshkla il 'occupe enou ysaker el reesources lui meme automatiquement !
- ==> ken fama haja saret moush ena je gére le probléme, l'objeth howa elii il gére l'exception !
- --> bsh y catchy el erreeur w yaffichiha ama omrou mao bsh ysaker el fichier !!
- ==> matelhesh heya bel exception tabathaha lelei bsh yhandliha w yaffichiha on juts throw el exception wel classe heya elli t catchiha ,

el thneya elle s'occupe heya bel exception mteha fi bloc try catch .

QA ISO 5055 Page 21 of 108

![](_page_21_Picture_0.jpeg)

### **CWE-459 : OUVERTURE D'UN FICHIER SANS GARANTIR LA FERMETURE (RESOURCE LEAK). = INCOMPLETE CLEANUP**

9

L' IOException peut se produire ? par expl :

- +Le fichier est corrompu ou illisible.
- +Le support de stockage (disque dur, USB, réseau) rencontre une erreur.
- +Une défaillance système temporaire empêche la lecture.
- +Le fichier a été supprimé ou verrouillé pendant que tu le lis.
- Tous ces cas déclenchent une IOException.

Si fr.read() lance une IOException :

- +L'exécution est immédiatement arrêtée.
- +La ligne fr.close() n'est jamais atteinte.
- ==> Donc le fichier reste ouvert → fuite de ressource.
- \*\* Explications

try (FileReader fr = new FileReader(filename))

On utilise try-with-resources, qui est un mécanisme Java moderne.

Tout objet qui implémente AutoCloseable (comme FileReader) sera automatiquement fermé à la fin du bloc try, même si une exception survient.

Pourquoi on enlève fr.close() ?

Avant, on écrivait fr.close() manuellement → risque qu'une exception avant cette ligne empêche

QA ISO 5055 Page 22 of 108 la fermeture → fuite.

Avec try-with-resources, Java s'occupe de fermer le fichier automatiquement → plus besoin de fr.close() explicite.

QA ISO 5055 Page 23 of 108

![](_page_23_Figure_0.jpeg)

### \*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*

FileWriter fw = new FileWriter("loans.log", true);

- → Ouvre (ou crée) le fichier loans.log en mode append (true), donc on ajoute à la fin du fichier sans écraser son contenu.
- \*\*fw.write(student + " emprunte\n");
- → Écrit une ligne dans le fichier, par exemple : Sami emprunte.
- \*\*fw.close();
- → Ferme le fichier pour libérer la ressource et s'assurer que les données sont écrites sur le disque .

System.out.println("Log écrit pour " + student);

→ Message console confirmant l'écriture.

catch (Exception e) { /\*...\*/ }

→ Ici on attrape toute exception mais on ne fait rien : on ignore l'erreur (on l'avale). C'est une mauvaise pratique.

==========>

Ici on utilise try/catch :

L'idée : « Je capture l'exception ici et je peux la gérer immédiatement. »

Le catch (Exception e) attrape toutes les exceptions qui héritent de Exception :

QA ISO 5055 Page 24 of 108 IOException (erreur d'écriture, disque plein, permission refusée)

Mais aussi d'autres exceptions non prévues (RuntimeException, NullPointerException si tu en avais dans le try)

Problème : tu as mis un catch vide → exception avalée, silent fail ==>

throws : tu ne gères pas l'erreur, tu la signales à l'appelant. → bon si tu veux que l'appelant décide quoi faire.

\*try/catch : tu gères l'erreur immédiatement. → utile si tu veux corriger, logguer ou continuer, mais ne jamais avaler l'exception.

✅ Idéal : combiner try-with-resources + catch (IOException e) pour gérer proprement la ressource et l'erreur.

--------

el thneya elle s'occupe heya bel exception mteha fi bloc try catch .

Exemple 2 : hatyna try catch donc la methode bsh tetlhé bel exceptions mteeha , mais on affiche aucune exception

file writer kakda elle alloue espace fel mémoire , idha saret exception mahoush bsh ya ffichiha enty msh fibelek tekteb ma rellement maksh tu ajoutes rien fel fichier khater saret exception deja !donc manesh bsh anarfou win el moshkla aret ! ken fam a exception ray heya bsh tkharejah wahdah adheka aleh fel prog principale mamalnehlhesh try /catch, ahna amlna lahea besh elle gere ses exceptions wtcatchihom w twarina ama heya elle n'affiche rien : exception soloowwed

QA ISO 5055 Page 25 of 108

```
CWE-703: IMPROPER CHECK OR
 HANDLING OF EXCEPTIONAL
       CONDITIONS
                          11
```

\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*\*

FileWriter fw = new FileWriter("loans.log", true);

→ Ouvre (ou crée) le fichier loans.log en mode append (true), donc on ajoute à la fin du fichier sans écraser son contenu.

fw.write(student + " emprunte\n");

→ Écrit une ligne dans le fichier, par exemple : Sami emprunte.

fw.close();

→ Ferme le fichier pour libérer la ressource et s'assurer que les données sont écrites sur le disque .

System.out.println("Log écrit pour " + student);

→ Message console confirmant l'écriture.

```
catch (Exception e) { /*...*/ }
```

→ Ici on attrape toute exception mais on ne fait rien : on ignore l'erreur (on l'avale). C'est une mauvaise pratique.

==========>

Ici on utilise try/catch :

L'idée : « Je capture l'exception ici et je peux la gérer immédiatement. »

QA ISO 5055 Page 26 of 108 Le catch (Exception e) attrape toutes les exceptions qui héritent de Exception :

IOException (erreur d'écriture, disque plein, permission refusée)

Mais aussi d'autres exceptions non prévues (RuntimeException, NullPointerException si tu en avais dans le try)

Problème : tu as mis un catch vide → exception avalée, silent fail ==>

throws : tu ne gères pas l'erreur, tu la signales à l'appelant. → bon si tu veux que l'appelant décide quoi faire.

try/catch : tu gères l'erreur immédiatement. → utile si tu veux corriger, logguer ou continuer, mais ne jamais avaler l'exception.

✅ Idéal : combiner try-with-resources + catch (IOException e) pour gérer proprement la ressource et l'erreur.

QA ISO 5055 Page 27 of 108

![](_page_27_Figure_0.jpeg)

### D'abord, je pose une question :

Selon vous, qu'est-ce que ce code va afficher ? "Egal" ou "Différent" ?

### \* Pourquoi ?

Parce que a et b sont deux objets différents en mémoire.

Ils ont le même contenu ("hello"), mais ce ne sont pas la même référence.

En Java, l'opérateur == sur des objets ne compare pas le contenu, il compare l'adresse mémoire (la référence).

Donc ici, on tombe exactement sur la faiblesse CWE-595 :

on compare les références d'objets au lieu de comparer leur contenu logique.

---------------------

Pourquoi c'est une violation (CWE-595)

== compare les références des objets (sont-ils le même objet en mémoire ?) — pas leur contenu. Pour les Strings et autres objets, il faut comparer le contenu.

Symptôme : comparaisons logiques qui échouent même si les valeurs semblent identiques → décisions incorrectes.

QA ISO 5055 Page 28 of 108

```
CWE-595 — COMPARISON OF OBJECT
                                                 REFERENCES INSTEAD OF OBJECT
                                                           CONTENTS
                                                                                 13
Source: https://www.it-cisq.org/coding-rules/
```

Pourquoi c'est une violation (CWE-595)

== compare les références des objets (sont-ils le même objet en mémoire ?) — pas leur contenu. Pour les Strings et autres objets, il faut comparer le contenu.

Symptôme : comparaisons logiques qui échouent même si les valeurs semblent identiques → décisions incorrectes.

QA ISO 5055 Page 29 of 108

# 2- SECURITY - SÉCURITÉ DE CODE

Selon ISO 5055, La sécurité correspond à la détection et au comptage des faiblesses du code source qui introduisent des vulnérabilités exploitables par des attaquants, touchant ainsi la **confidentialité**, **l'intégrité**, et la **disponibilité du logicie**l.

Ce qui permet de prévenir les failles de sécurité avant qu'elles ne causent des problèmes en production.

- ISO 25010 : évaluer la sécurité logicielle comme une qualité du produit, avec un focus sur la protection contre les attaques et la protection des données.
  - ISO 5055 : évaluer la qualité du code source, incluant des aspects de sécurité en détectant des faiblesses critiques dans le code.

Source: CISQ - Code Quality Standards: Security

14

La norme ISO/IEC 5055 définit la sécurité du code source comme l'un des quatre facteurs critiques de qualité du logiciel à évaluer à travers des mesures automatisées. La sécurité selon ISO 5055 correspond à la détection et au comptage des faiblesses du code source qui introduisent des vulnérabilités exploitables par des attaquants, compromettant ainsi la confidentialité, l'intégrité, et la disponibilité du logiciel. Ces faiblesses sont des défauts structurels majeurs dans le code qui doivent être éliminés pour éviter les atteintes à la sécurité et garantir un logiciel digne de confiance et résilient.

Dans le cadre d'un projet qualité selon ISO 5055, la sécurité du code est donc mesurée automatiquement en identifiant ces faiblesses à partir de règles d'ingénierie précises, ce qui permet de prévenir les failles de sécurité avant qu'elles ne causent des problèmes en production. Cette norme s'appuie sur des critères objectifs et mesurables, ce qui facilite l'évaluation fiable et répétable de la sécurité logicielle à partir du code source directement

Points clés sur la sécurité dans ISO 5055

Le critère "sécurité" identifie les faiblesses dans le code source pouvant être exploitées (vulnérabil ités).

Ces faiblesses mettent en danger la confidentialité, l'intégrité et la disponibilité.

La détection est automatique selon des règles précises basées sur des défauts structurels.

L'objectif est d'éviter les attaques réussies dues à des vulnérabilités présentes dans le code.

QA ISO 5055 Page 30 of 108

La norme fournit un cadre fiable et validé par des professionnels pour mesurer la sécurité au niveau du code source.// https://www.castsoftware.com/news/cast-communiquepresse-iso-5055

QA ISO 5055 Page 31 of 108

![](_page_31_Figure_0.jpeg)

QA ISO 5055 Page 32 of 108

![](_page_32_Figure_0.jpeg)

Dans certaines applications Java, la concaténation de chaînes de caractères à l'aide de l'opérateur + dans des boucles ou sur de grandes quantités de données peut entraîner une consommation excessive de CPU et de mémoire. Chaque concaténation crée un nouvel objet String, tandis que l'ancien reste en mémoire jusqu'à ce que le garbage collector le libère, ce qui peut fortement ralentir l'exécution et réduire la scalabilité du programme.

### CWE liée

Cette situation correspond au CWE-1046 : Creation of Immutable Text Using String Concatenation, classée dans la catégorie Performance Efficiency selon ISO 5055. Elle met en évidence l'utilisation inefficace de ressources CPU et mémoire en raison de la manipulation répétée d'objets immuables.

### Solution

La solution consiste à utiliser des objets mutables tels que StringBuilder ou StringBuffer pour la concaténation répétée. Ces classes permettent de modifier le contenu d'un buffer existant sans créer de nouveaux objets, ce qui réduit l'empreinte mémoire et améliore les performances. Cette approche est reconnue et recommandée par les outils d'analyse statique tels que SonarQube pour optimiser l'efficacité des applications Java.

QA ISO 5055 Page 33 of 108

![](_page_33_Figure_0.jpeg)

Dans certaines applications Java, la concaténation de chaînes de caractères à l'aide de l'opérateur + dans des boucles ou sur de grandes quantités de données peut entraîner une consommation excessive de CPU et de mémoire. Chaque concaténation crée un nouvel objet String, tandis que l'ancien reste en mémoire jusqu'à ce que le garbage collector le libère, ce qui peut fortement ralentir l'exécution et réduire la scalabilité du programme.

### CWE liée

Cette situation correspond au CWE-1046 : Creation of Immutable Text Using String Concatenation, classée dans la catégorie Performance Efficiency selon ISO 5055. Elle met en évidence l'utilisation inefficace de ressources CPU et mémoire en raison de la manipulation répétée d'objets immuables.

### Solution

La solution consiste à utiliser des objets mutables tels que StringBuilder ou StringBuffer pour la concaténation répétée. Ces classes permettent de modifier le contenu d'un buffer existant sans créer de nouveaux objets, ce qui réduit l'empreinte mémoire et améliore les performances. Cette approche est reconnue et recommandée par les outils d'analyse statique tels que SonarQube pour optimiser l'efficacité des applications Java.

QA ISO 5055 Page 34 of 108

```
Source: https://www.it-cisq.org/coding-rules/ 14
??????????????????????
              IMPACT
               Fuite de données
               Destruction de données
               Évasion d'authentification
```

Dans certaines applications Java, la concaténation de chaînes de caractères à l'aide de l'opérateur + dans des boucles ou sur de grandes quantités de données peut entraîner une consommation excessive de CPU et de mémoire. Chaque concaténation crée un nouvel objet String, tandis que l'ancien reste en mémoire jusqu'à ce que le garbage collector le libère, ce qui peut fortement ralentir l'exécution et réduire la scalabilité du programme.

### CWE liée

Cette situation correspond au CWE-1046 : Creation of Immutable Text Using String Concatenation, classée dans la catégorie Performance Efficiency selon ISO 5055. Elle met en évidence l'utilisation inefficace de ressources CPU et mémoire en raison de la manipulation répétée d'objets immuables.

### Solution

La solution consiste à utiliser des objets mutables tels que StringBuilder ou StringBuffer pour la concaténation répétée. Ces classes permettent de modifier le contenu d'un buffer existant sans créer de nouveaux objets, ce qui réduit l'empreinte mémoire et améliore les performances. Cette approche est reconnue et recommandée par les outils d'analyse statique tels que SonarQube pour optimiser l'efficacité des applications Java.

QA ISO 5055 Page 35 of 108

![](_page_35_Figure_0.jpeg)

Dans certaines applications Java, la concaténation de chaînes de caractères à l'aide de l'opérateur + dans des boucles ou sur de grandes quantités de données peut entraîner une consommation excessive de CPU et de mémoire. Chaque concaténation crée un nouvel objet String, tandis que l'ancien reste en mémoire jusqu'à ce que le garbage collector le libère, ce qui peut fortement ralentir l'exécution et réduire la scalabilité du programme.

### CWE liée

Cette situation correspond au CWE-1046 : Creation of Immutable Text Using String Concatenation, classée dans la catégorie Performance Efficiency selon ISO 5055. Elle met en évidence l'utilisation inefficace de ressources CPU et mémoire en raison de la manipulation répétée d'objets immuables.

### Solution

La solution consiste à utiliser des objets mutables tels que StringBuilder ou StringBuffer pour la concaténation répétée. Ces classes permettent de modifier le contenu d'un buffer existant sans créer de nouveaux objets, ce qui réduit l'empreinte mémoire et améliore les performances. Cette approche est reconnue et recommandée par les outils d'analyse statique tels que SonarQube pour optimiser l'efficacité des applications Java.

QA ISO 5055 Page 36 of 108

```
Source: https://www.it-cisq.org/coding-rules/ 15
       ?????????????
             IMPACT
```

Dans certaines applications Java, la concaténation de chaînes de caractères à l'aide de l'opérateur + dans des boucles ou sur de grandes quantités de données peut entraîner une consommation excessive de CPU et de mémoire. Chaque concaténation crée un nouvel objet String, tandis que l'ancien reste en mémoire jusqu'à ce que le garbage collector le libère, ce qui peut fortement ralentir l'exécution et réduire la scalabilité du programme.

### CWE liée

Cette situation correspond au CWE-1046 : Creation of Immutable Text Using String Concatenation, classée dans la catégorie Performance Efficiency selon ISO 5055. Elle met en évidence l'utilisation inefficace de ressources CPU et mémoire en raison de la manipulation répétée d'objets immuables.

### Solution

La solution consiste à utiliser des objets mutables tels que StringBuilder ou StringBuffer pour la concaténation répétée. Ces classes permettent de modifier le contenu d'un buffer existant sans créer de nouveaux objets, ce qui réduit l'empreinte mémoire et améliore les performances. Cette approche est reconnue et recommandée par les outils d'analyse statique tels que SonarQube pour optimiser l'efficacité des applications Java.

QA ISO 5055 Page 37 of 108

```
Source: https://www.it-cisq.org/coding-rules/ 15
CWE-287:
                                         SOLUTION
```

Dans certaines applications Java, la concaténation de chaînes de caractères à l'aide de l'opérateur + dans des boucles ou sur de grandes quantités de données peut entraîner une consommation excessive de CPU et de mémoire. Chaque concaténation crée un nouvel objet String, tandis que l'ancien reste en mémoire jusqu'à ce que le garbage collector le libère, ce qui peut fortement ralentir l'exécution et réduire la scalabilité du programme.

### CWE liée

Cette situation correspond au CWE-1046 : Creation of Immutable Text Using String Concatenation, classée dans la catégorie Performance Efficiency selon ISO 5055. Elle met en évidence l'utilisation inefficace de ressources CPU et mémoire en raison de la manipulation répétée d'objets immuables.

### Solution

La solution consiste à utiliser des objets mutables tels que StringBuilder ou StringBuffer pour la concaténation répétée. Ces classes permettent de modifier le contenu d'un buffer existant sans créer de nouveaux objets, ce qui réduit l'empreinte mémoire et améliore les performances. Cette approche est reconnue et recommandée par les outils d'analyse statique tels que SonarQube pour optimiser l'efficacité des applications Java.

QA ISO 5055 Page 38 of 108

|      | Fig. 45, Top 25 commonly seen CWEs.  Source: CWE list |                                                                                                                                                                                                                       |       |                |                         | Vulnerabilities                                                                  |  |
|------|-------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-------|----------------|-------------------------|----------------------------------------------------------------------------------|--|
| Rank | ID                                                    | Name                                                                                                                                                                                                                  | Score | CVEs in<br>KEV | Rank Change<br>vs. 2023 | CVE : Vulnérabilités et<br>Expositions Communes                                  |  |
| 1    | CWE-79                                                | Improper Neutralization of Input During Web Page Generation ('Cross-site<br>Scripting')                                                                                                                               | 56,92 | 3              | +1                      | → Une faille connue, mais pas                                                    |  |
| 2    | CWE-<br>787                                           | Out-of-bounds Write                                                                                                                                                                                                   | 45,2  | 18             | -1                      | encore utilisée                                                                  |  |
| 3    | CWE-89                                                | Improper Neutralization of Special Elements used in an SQL Command ("SQL Injection")                                                                                                                                  | 35,88 | 4              | 0                       |                                                                                  |  |
| 4    | CWE-<br>352                                           | Cross-Site Request Forgery (CSRF)                                                                                                                                                                                     |       | 0              | +5                      | CISA = Cybersecurity and<br>Infrastructure Security Agency                       |  |
| 5    | CWE-22                                                | Improper Limitation of a Pathname to a Restricted Directory ('Path<br>Traversal')                                                                                                                                     | 12,74 | 4              | +3                      | (Agence américaine pour la                                                       |  |
| 6    | CWE-<br>125                                           | Out-of-bounds Read                                                                                                                                                                                                    | 11,42 | 3              | +1                      | cybersécurité et la sécurité des                                                 |  |
| 7    | CWE-78                                                | Improper Neutralization of Special Elements used in an OS Command ('OS Command Injection')                                                                                                                            | 11,3  | 5              | -2                      | infrastructures)                                                                 |  |
| 8    | CWE-<br>416                                           | Use After Free                                                                                                                                                                                                        | 10,19 | 5              | -4                      |                                                                                  |  |
| 9    | CWE-<br>862                                           | Missing Authorization                                                                                                                                                                                                 | 10,11 | 0              | +2                      | Formule = (Nombre de CVE) ×                                                      |  |
| 10   | CWE-<br>434                                           | Unrestricted Upload of File with Dangerous Type                                                                                                                                                                       | 10,03 | 0              | 0                       | (Gravité CVSS) × (Facilité d'exploi                                              |  |
|      |                                                       | https://www.enisa.europa.eu/sites/default/files/2025-10/ENISA%20Threat%20Landscape%202:<br>jawNtYeRleHRua2FlbQkMABlcmlkETFDcGJQUFNGXK3TIVVWmg4AR4u7BgmEqPhEPCkQctBm74tZG<br>BPxHblwoQtJ5Q_aem_iVDJLSZ2kz9plFQSvIdNing |       | gCefRaATI2_6-  |                         | (Common Vulnerability Scoring System) CVSS = la "note de danger" d'une faille 16 |  |

- --> À quoi sert le catalogue KEV ? : C'est une liste officielle et prioritaire de vulnérabilités réellement exploitées dans des attaques réelles (par des cybercriminels, États, etc.), gérer par CISA = Cybersecurity and Infrastructure Security Agency
- --> Objectif: Aider les (entreprises à prioriser les correctifs.
- --> Critère d'ajout : Une vulnérabilité n'est ajoutée que si CISA a des preuves concrètes d'exploitation active (ex : ransomware, espionnage, etc.).
- \*18 vulnérabilités liées à CWE-787 (écriture hors limites) sont activement exploitées dans le monde.

C'est un signal d'alerte fort : patch immédiat recommandé!

===>Relation entre CVE et CWE : De nombreuses vulnérabilités distinctes (identifiées par des CVE) partagent la même cause fondamentale (le CWE-79).

Le CWE-79 est la cause racine, tandis que les CVE sont les manifestations spécifiques de cette cause racine dans des produits ou systèmes particuliers.

- ==> "CVE = c'est comme une carte d'identité officielle d'une faille de sécurité, donnée par un organisme mondial (MITRE)."
- ==> CVE (Common Vulnerabilities and Exposures) = Instance réelle d'une CWE Il y a des milliers de CVE pour une seule CWE -
- ==> CVE seulement → Une faille connue, mais pas encore utilisée. → "Comme une voiture défectueuse, mais personne n'a eu d'accident."
- \*CVE in KEV → Une faille connue ET déjà utilisée par des hackers. → "Cette voiture a déjà causé 18 accidents → rappel immédiat !"

QA ISO 5055 Page 39 of 108

![](_page_39_Figure_0.jpeg)

À quoi sert le catalogue KEV ?

C'est une liste officielle et prioritaire de vulnérabilités réellement exploitées dans des attaques réelles (par des cybercriminels, États, etc.).

Objectif : Aider les organisations (entreprises, administrations, etc.) à prioriser les correctifs.

Critère d'ajout : Une vulnérabilité n'est ajoutée que si CISA a des preuves concrètes d'exploitation active (ex : ransomware, espionnage, etc.).

\*18 vulnérabilités liées à CWE-787 (écriture hors limites) sont activement exploitées dans le monde.

C'est un signal d'alerte fort : patch immédiat recommandé !

QA ISO 5055 Page 40 of 108

# **3- AUTOMATED SOURCE CODE PERFORMANCE EFFICIENCY MEASURE (ASCPEM)- EFFICIENCE DU CODE**

Selon iso 5055, l'efficience de performance du code **mesure** la **capacité** du logiciel à **utiliser ses ressources de manière optimale pour exécuter ses fonctions**, en évitant **les faiblesses structurelles** majeures qui entraîneraient **une consommation excessive de ressources** ou **une latence inefficace**.

- ISO 25010 : Mesurer les **performances réelles** du logiciel **pendant** son exécution.
- ISO 5055 : Détecter les **causes structurelles** de **lenteur avant** l'exécution.

[S](https://www.omg.org/spec/ASCQM/1.1/PDF)ource: CISQ – Code Quality [Standards:](https://www.omg.org/spec/ASCQM/1.1/PDF) Performance efficiency

18

Selon ISO 5055, l'efficience du code mesure la capacité du logiciel à utiliser ses ressources de manière optimale pour exécuter ses fonctions, en évitant les faiblesses structurelles majeures qui entraîneraient une consommation excessive de ressources ou une latence inefficace.

Plus précisément, l'ISO 5055 définit l'efficience comme le degré selon lequel un logiciel minimise l'utilisation inutile des ressources (comme la mémoire, le processeur, etc.) tout en obtenant des performances adéquates dans les conditions spécifiées. Cela inclut la détection automatique des faiblesses critiques dans le code source qui provoquent des inefficiences, telles que des fuites de mémoire ou des blocages de ressources, pouvant compromettre la réactivité et la rapidité du syst ème.

Ainsi, de la même manière que la fiabilité mesure le risque de défaillance et la stabilité du système dans des conditions imprévues, l'efficience selon ISO 5055 représente le degré selon lequel un système, un produit ou un composant exécute ses fonctions efficacement en optimisant l'usage des ressources, afin d'assurer des performances élevées de manière stable sur le temps.

f iso 25010 il evalue systeme comment il comporte wa9et l huwa en execution sayee selon plusieurs caractéristqiues kima temps de reponses selon qadeh men utilisateurs yaccedi ll site adheka , qadeh 9a3ed yconsommi f cpu w ram w hedhom kol dans des conditions données ya3ni f cadre mouayen haseb nty chnya tekhdem , par exemple volume de base de données , pc nteik perfermance nteu qadeh mn ram cpu core , w zid par debit de reseaux , hedhe kol 3andou impact sur effcicacité du produit , donc iso 5055 khdhe volet Performance Efficiency ml iso 25010 bch

QA ISO 5055 Page 41 of 108 yepreventi machekel l ynajem yetaardhelhom user k yexectui selon analyse statique du code source automatises ya3ni par des outils précises l bch ya3mloulek detection de cwe l huma des faiblesses f code tkhali systéme nteik non efficace de terme de perfermance ya3ni consommation memoire cpu ...

QA ISO 5055 Page 42 of 108

![](_page_42_Figure_0.jpeg)

les faiblesses concernent des ressources système (mémoire, objets, fichiers, descripteurs, connexions) non correctement fermées, relâchées ou détruites.

cat2:

QA ISO 5055 Page 43 of 108

![](_page_43_Figure_0.jpeg)

les faiblesses concernent des ressources système (mémoire, objets, fichiers, descripteurs, connexions) non correctement fermées, relâchées ou détruites.

cat2:

QA ISO 5055 Page 44 of 108

![](_page_44_Figure_0.jpeg)

les faiblesses concernent des ressources système (mémoire, objets, fichiers, descripteurs, connexions) non correctement fermées, relâchées ou détruites.

cat2:

QA ISO 5055 Page 45 of 108

![](_page_45_Figure_0.jpeg)

les faiblesses concernent des ressources système (mémoire, objets, fichiers, descripteurs, connexions) non correctement fermées, relâchées ou détruites.

cat2:

QA ISO 5055 Page 46 of 108

| Nom<br>du seuil<br>(Threshold)                                                            | Description<br>/ Ce<br>qu'il<br>mesure                                                                 | Valeur<br>par<br>défaut                    | Interprétation                                                                                          |
|-------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------|--------------------------------------------|---------------------------------------------------------------------------------------------------------|
| <numberofrowsthresholdvalue></numberofrowsthresholdvalue>                                 | Nombre<br>total de<br>lignes<br>d'une<br>table<br>de<br>données                                        | 1 000<br>000<br>lignes                     | Table<br>volumineuse<br>→<br>risque<br>de<br>lenteur dans<br>les<br>requêtes<br>et surcharges<br>d'E/S. |
| <numberofjoinsthresholdvalue></numberofjoinsthresholdvalue>                               | Nombre<br>maximum<br>de jointures<br>dans<br>une<br>requête                                            | 5<br>jointures                             | Trop<br>de<br>jointures<br>→<br>requêtes<br>lourdes, temps<br>d'exécution<br>élevé.                     |
| <numberofsubqueriesthresholdvalue></numberofsubqueriesthresholdvalue>                     | Nombre<br>maximum<br>de sous-requêtes<br>imbriquées                                                    | 3<br>sous-requêtes                         | Requête<br>trop<br>complexe<br>→<br>surconsommation<br>CPU<br>et mémoire.                               |
| <indexrangethresholdvalue></indexrangethresholdvalue>                                     | Taille<br>maximale<br>du<br>segment d'un<br>index<br>parcouru<br>lors<br>d'une<br>recherche            | 10<br>valeurs                              | Si trop<br>de<br>lignes<br>sont scannées<br>→<br>index<br>inefficace.                                   |
| <indexrangethresholdvalue></indexrangethresholdvalue>                                     | Nombre<br>maximum<br>d'index<br>par table                                                              | 3                                          | Trop<br>d'index<br>→<br>ralentit les<br>insertions<br>et<br>mises<br>à jour.                            |
| <numberoftableindicesthresholdvalue></numberoftableindicesthresholdvalue>                 | Nombre<br>maximal de<br>requêtes<br>exécutées<br>sur une<br>même<br>ressource                          | 2<br>côté<br>client /<br>5 côté<br>serveur | Trop<br>de<br>requêtes<br>→<br>surcharge<br>réseau<br>ou<br>serveur.                                    |
| <numberofaggregatedobjectsthresholdv<br>alue&gt;</numberofaggregatedobjectsthresholdv<br> | Nombre<br>maximal d'objets<br>agrégés<br>non<br>primitifs<br>dans<br>une<br>structure<br>de<br>données | 5                                          | Trop<br>d'objets<br>imbriqués<br>→<br>complexité<br>excessive<br>et consommation<br>mémoire<br>élevée.  |

« Dans la mesure de performance du code selon la norme ASCPEM, plusieurs types de seuils ou thresholds sont définis.

Ces seuils servent à identifier les dépassements de bonnes pratiques en matière d'efficacité du code et de gestion des ressources.

Autrement dit, ce sont des valeurs limites : si le code les dépasse, il peut entraîner une dégradation des performances, une consommation excessive ou un temps de réponse lent.

On distingue sept principaux seuils. »

### DataAccessComponentList

Ce seuil correspond à la liste des composants du logiciel qui gèrent les accès aux données. Il permet de définir clairement les parties du code responsables des opérations sur la base de don nées.

L'objectif est de bien isoler ces composants pour mieux mesurer leur performance et éviter une dispersion des accès aux données dans tout le code.

### NumberOfRowsThresholdValue

Il s'agit du nombre de lignes dans une table de données.

Le seuil par défaut est fixé à 1 000 000 de lignes.

Lorsqu'une table dépasse ce volume, les requêtes et les analyses deviennent plus coûteuses.

Cela peut provoquer un index scan important ou des temps de lecture très longs, surtout si les index sont mal configurés.

QA ISO 5055 Page 47 of 108

### NumberOf.JoinsThresholdValue

Ce seuil définit le nombre maximal de jointures dans une requête SQL.

Le seuil par défaut est 5 jointures.

Au-delà, les requêtes deviennent complexes, plus lentes à exécuter et peuvent entraîner une consommation excessive de mémoire pour le traitement des relations entre tables.

### NumberOfSubQueriesThresholdValue

Il correspond au nombre de sous-requêtes imbriquées dans une requête principale. Le seuil est fixé à 3 sous-requêtes.

Trop de sous-requêtes augmentent la latence, car la base doit exécuter plusieurs requêtes internes avant de produire le résultat final.

Cela nuit à l'efficacité globale du traitement.

### IndexRangeThresholdValue

Ce seuil mesure l'étendue de la recherche dans un index.

Le seuil par défaut est 10.

Si une requête doit parcourir un grand nombre de lignes dans l'index, cela indique une recherche inefficace, par exemple lorsque les critères de filtrage ne sont pas sélectifs. Résultat : la base fait presque un scan complet, perdant l'avantage de l'indexation.

### NumberOfTableIndicesThresholdValue

Ce seuil indique le nombre maximal d'index qu'une table doit contenir, avec un seuil de 3 index.

Trop d'index augmentent la charge mémoire et le coût des mises à jour : à chaque insertion ou modification de données, tous les index doivent être ajustés.

Un équilibre est donc nécessaire entre rapidité de recherche et efficacité de mise à jour.

### NumberOfDataQueriesThresholdValue

Ce seuil représente le nombre maximal de requêtes de données autorisées par composant.

Par défaut : 2 requêtes côté client, et 5 requêtes côté serveur.

L'objectif est de limiter le nombre d'allers-retours avec la base de données, qui dégradent la performance et la consommation réseau.

### NumberOfAggregatedObjectsThresholdValue

Enfin, ce seuil concerne le nombre maximal d'objets agrégés dans une structure de données.

QA ISO 5055 Page 48 of 108

Le seuil par défaut est 5.

Cela signifie qu'un objet ne doit pas contenir trop de sous-objets complexes (non primitifs).

Sinon, la mémoire et le temps d'accès augmentent, rendant le programme moins efficace.

https://chatgpt.com/c/6900863b-8560-8331-aebb-5aef0a60c911

QA ISO 5055 Page 49 of 108

![](_page_49_Figure_0.jpeg)

### Selon (ISO/IEC 25010)

La fiabilité est la capacité du système ou du composant à maintenir un niveau de performance spécifié, sous des conditions spécifiées et pendant une période spécifiée.

### En d'autres termes :

"Le logiciel est fiable s'il fonctionne correctement sans panne ni erreur pendant une durée donnée."

QA ISO 5055 Page 50 of 108

![](_page_50_Figure_0.jpeg)

Cette faiblesse se produit lorsque le programme crée ou manipule des chaînes de caractères de manière répétée en utilisant l'opérateur + ou une concaténation directe dans une boucle.

En Java, les chaînes (String) sont immuables, c'est-à-dire qu'à chaque concaténation, une nouvelle instance d'objet String est créée en mémoire.

Cela entraîne une consommation excessive du CPU et de la mémoire, notamment dans les traitements massifs ou les boucles, réduisant les performances globales.

### CWE liée

Cette situation correspond au CWE-1046 : Creation of Immutable Text Using String Concatenation, classée dans la catégorie Performance Efficiency selon ISO 5055. Elle met en évidence l'utilisation inefficace de ressources CPU et mémoire en raison de la manipulation répétée d'objets immuables.

### Solution

La solution consiste à utiliser des objets mutables tels que StringBuilder ou StringBuffer pour la concaténation répétée. Ces classes permettent de modifier le contenu d'un buffer existant sans créer de nouveaux objets, ce qui réduit l'empreinte mémoire et améliore les performances. Cette approche est reconnue et recommandée par les outils d'analyse statique tels que SonarQube pour optimiser l'efficacité des applications Java.

QA ISO 5055 Page 51 of 108

![](_page_51_Picture_0.jpeg)

Dans certaines applications Java, la concaténation de chaînes de caractères à l'aide de l'opérateur + dans des boucles ou sur de grandes quantités de données peut entraîner une consommation excessive de CPU et de mémoire. Chaque concaténation crée un nouvel objet String, tandis que l'ancien reste en mémoire jusqu'à ce que le garbage collector le libère, ce qui peut fortement ralentir l'exécution et réduire la scalabilité du programme.

### CWE liée

Cette situation correspond au CWE-1046 : Creation of Immutable Text Using String Concatenation, classée dans la catégorie Performance Efficiency selon ISO 5055. Elle met en évidence l'utilisation inefficace de ressources CPU et mémoire en raison de la manipulation répétée d'objets immuables.

### Solution

La solution consiste à utiliser des objets mutables tels que StringBuilder ou StringBuffer pour la concaténation répétée. Ces classes permettent de modifier le contenu d'un buffer existant sans créer de nouveaux objets, ce qui réduit l'empreinte mémoire et améliore les performances. Cette approche est reconnue et recommandée par les outils d'analyse statique tels que SonarQube pour optimiser l'efficacité des applications Java.

QA ISO 5055 Page 52 of 108

![](_page_52_Figure_0.jpeg)

Cette faiblesse se produit lorsque le programme crée ou manipule des chaînes de caractères de manière répétée en utilisant l'opérateur + ou une concaténation directe dans une boucle.

En Java, les chaînes (String) sont immuables, c'est-à-dire qu'à chaque concaténation, une nouvelle instance d'objet String est créée en mémoire.

Cela entraîne une consommation excessive du CPU et de la mémoire, notamment dans les traitements massifs ou les boucles, réduisant les performances globales.

### CWE liée

Cette situation correspond au CWE-1046 : Creation of Immutable Text Using String Concatenation, classée dans la catégorie Performance Efficiency selon ISO 5055. Elle met en évidence l'utilisation inefficace de ressources CPU et mémoire en raison de la manipulation répétée d'objets immuables.

### Solution

La solution consiste à utiliser des objets mutables tels que StringBuilder ou StringBuffer pour la concaténation répétée. Ces classes permettent de modifier le contenu d'un buffer existant sans créer de nouveaux objets, ce qui réduit l'empreinte mémoire et améliore les performances. Cette approche est reconnue et recommandée par les outils d'analyse statique tels que SonarQube pour optimiser l'efficacité des applications Java.

QA ISO 5055 Page 53 of 108

![](_page_53_Figure_0.jpeg)

Dans certaines applications Java, la concaténation de chaînes de caractères à l'aide de l'opérateur + dans des boucles ou sur de grandes quantités de données peut entraîner une consommation excessive de CPU et de mémoire. Chaque concaténation crée un nouvel objet String, tandis que l'ancien reste en mémoire jusqu'à ce que le garbage collector le libère, ce qui peut fortement ralentir l'exécution et réduire la scalabilité du programme.

### CWE liée

Cette situation correspond au CWE-1046 : Creation of Immutable Text Using String Concatenation, classée dans la catégorie Performance Efficiency selon ISO 5055. Elle met en évidence l'utilisation inefficace de ressources CPU et mémoire en raison de la manipulation répétée d'objets immuables.

### Solution

La solution consiste à utiliser des objets mutables tels que StringBuilder ou StringBuffer pour la concaténation répétée. Ces classes permettent de modifier le contenu d'un buffer existant sans créer de nouveaux objets, ce qui réduit l'empreinte mémoire et améliore les performances. Cette approche est reconnue et recommandée par les outils d'analyse statique tels que SonarQube pour optimiser l'efficacité des applications Java.

QA ISO 5055 Page 54 of 108

![](_page_54_Figure_0.jpeg)

Dans certaines applications Java, la concaténation de chaînes de caractères à l'aide de l'opérateur + dans des boucles ou sur de grandes quantités de données peut entraîner une consommation excessive de CPU et de mémoire. Chaque concaténation crée un nouvel objet String, tandis que l'ancien reste en mémoire jusqu'à ce que le garbage collector le libère, ce qui peut fortement ralentir l'exécution et réduire la scalabilité du programme.

### CWE liée

Cette situation correspond au CWE-1046 : Creation of Immutable Text Using String Concatenation, classée dans la catégorie Performance Efficiency selon ISO 5055. Elle met en évidence l'utilisation inefficace de ressources CPU et mémoire en raison de la manipulation répétée d'objets immuables.

### Solution

La solution consiste à utiliser des objets mutables tels que StringBuilder ou StringBuffer pour la concaténation répétée. Ces classes permettent de modifier le contenu d'un buffer existant sans créer de nouveaux objets, ce qui réduit l'empreinte mémoire et améliore les performances. Cette approche est reconnue et recommandée par les outils d'analyse statique tels que SonarQube pour optimiser l'efficacité des applications Java.

QA ISO 5055 Page 55 of 108

![](_page_55_Figure_0.jpeg)

Lorsqu'une requête dépasse les seuils définis par CWE-1049, plusieurs problèmes peuvent survenir. D'abord,

\*\*\*\*la dégradation des performances : le traitement de nombreuses sous-requêtes et joins sur de grandes tables ralentit considérablement l'application, affectant l'expérience utilisateur.

\*\*\*\*\*Ensuite, cela peut provoquer un déni de service (DoS), car le serveur est occupé à exécuter la requête lourde, empêchant d'autres requêtes légitimes de s'exécuter et rendant la base de données temporairement indisponible.

\*\*\*\*La surcharge du serveur est une conséquence directe : CPU, mémoire et connexions sont saturées, ce qui peut provoquer des blocages ou des plantages.

\*\*\*\*Enfin, la maintenance devient difficile : le code est complexe, lourd à comprendre et à optimiser, et toute modification peut introduire de nouveaux problèmes ou ralentir encore davantage le système.

QA ISO 5055 Page 56 of 108

### **Définition (ISO/IEC 25010) :**

- **C------** d'un produit à être **modifié efficacement** et **rapidement** par les **mainteneurs**.
- → Cela inclut **----ger des d-----s**, **adapter à de nouveaux environnements**, **améliorer les f------------s**.

### **Objectif dans ISO/IEC 5055 :**

- **Détecter** les **violations de bonnes pratiques** dans le code pour :
  - **Réduire les coûts de maintenance**
  - **Prévenir les risques opérationnels**

### **Distinction avec la fiabilité**

| Dimension      | Définition<br>ISO<br>5055                                                                                                                                                                                                                  |  |  |  |
|----------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|--|--|--|
| Fiabilité      | Mesure<br>le<br>risque<br>de<br>défaillance<br>et la<br>stabilité<br>du<br>système<br>sous<br>conditions<br>inattendues.<br>Un<br>système<br>fiable<br>exécute<br>correctement<br>ses<br>fonctions<br>pendant<br>une<br>période<br>donnée. |  |  |  |
| Maintenabilité | Mesure<br>la<br>facilité<br>de<br>modification<br>du<br>système<br>pour<br>corriger,<br>adapter<br>ou<br>améliorer<br>le<br>code,<br>sans<br>introduire<br>de<br>nouvelles<br>erreurs.                                                     |  |  |  |

20

QA ISO 5055 Page 57 of 108

![](_page_57_Picture_1.jpeg)

### **Définition (ISO/IEC 25010) :**

- **Capacité** d'un produit à être **modifié efficacement** et **rapidement** par les **mainteneurs**.
- → Cela inclut **corriger des défauts**, **adapter à de nouveaux environnements**, **améliorer les fonctionnalités**.

### **Objectif dans ISO/IEC 5055 :**

- **Détecter** les **violations de bonnes pratiques** dans le code pour :
  - **Réduire les coûts de maintenance**
  - **Prévenir les risques opérationnels**

### **Distinction avec la fiabilité**

| Dimension      | Définition<br>ISO<br>5055                                                                                                                                                                                                                  |  |  |  |  |
|----------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|--|--|--|--|
| Fiabilité      | Mesure<br>le<br>risque<br>de<br>défaillance<br>et la<br>stabilité<br>du<br>système<br>sous<br>conditions<br>inattendues.<br>Un<br>système<br>fiable<br>exécute<br>correctement<br>ses<br>fonctions<br>pendant<br>une<br>période<br>donnée. |  |  |  |  |
| Maintenabilité | Mesure<br>la<br>facilité<br>de<br>modification<br>du<br>système<br>pour<br>corriger,<br>adapter<br>ou<br>améliorer<br>le<br>code,<br>sans<br>introduire<br>de<br>nouvelles<br>erreurs.                                                     |  |  |  |  |

20

QA ISO 5055 Page 58 of 108

![](_page_58_Figure_0.jpeg)

**\*: CWE-1064:** Invokable Control Element with Signature Containing an Excessive Number of Parameters

QA ISO 5055 Page 59 of 108

![](_page_59_Figure_0.jpeg)

QA ISO 5055 Page 60 of 108

![](_page_60_Figure_0.jpeg)

QA ISO 5055 Page 61 of 108

![](_page_61_Picture_0.jpeg)

17

QA ISO 5055 Page 62 of 108

### **CWE-484: Omitted Break in Switch SOLUTION** <u>♣</u> OrderStatusPrinterFixed.java > ♦ OrderStatusPrinterFixed > ♥ printStatus(int) public class OrderStatusPrinterFixed { public static void printStatus(int code) { 2 3 switch (code) { 4 case 1: 5 System.out.println(x: "CREATED"); break; 6 7 case 2: 8 System.out.println(x: "VALIDATED"); 9 case 3: 10 11 System.out.println(x: "SHIPPED"); 12 13 default: 14 System.out.println(x: "UNKNOWN"); 15 break; 16 17 18 18

QA ISO 5055 Page 63 of 108

```
17
??????????
```

QA ISO 5055 Page 64 of 108

![](_page_64_Figure_0.jpeg)

QA ISO 5055 Page 65 of 108

```
SOLUTION (1/2)
                                                                         18
        CWE-1064: Invokable Control Element with Signature Containing an
                       Excessive Number of Parameters
```

On regroupe tous les paramètres dans un seul objet (par exemple UserRegistrationRequest) pour éviter d'avoir une méthode avec trop d'arguments.

Cet objet centralise les données, ce qui rend l'appel plus clair, plus lisible et beaucoup moins risqué.

Le Builder permet de construire l'objet étape par étape, d'ajouter de la validation, et d'éviter les erreurs d'ordre ou d'oubli.

QA ISO 5055 Page 66 of 108

```
SOLUTION (2/2)
                                                                                         18
               CWE-1064: Invokable Control Element with Signature Containing an
                                 Excessive Number of Parameters
Il permet de construire l'objet
étape par étape avec des
paramètres nommés, ce qui
évite les erreurs d'ordre.
Il rend le code plus lisible et plus
facile à comprendre.
Il simplifie l'évolution du
modèle, car on peut ajouter ou
retirer des attributs sans casser
le code existant.
```

On regroupe tous les paramètres dans un seul objet (par exemple UserRegistrationRequest) pour éviter d'avoir une méthode avec trop d'arguments.

Cet objet centralise les données, ce qui rend l'appel plus clair, plus lisible et beaucoup moins risqué.

Le Builder permet de construire l'objet étape par étape, d'ajouter de la validation, et d'éviter les erreurs d'ordre ou d'oubli.

QA ISO 5055 Page 67 of 108

![](_page_67_Figure_0.jpeg)

QA ISO 5055 Page 68 of 108

```
17
                https://cwe.mitre.org/data/definitions/561.html
                 CWE-561 – Dead Code
                                                   Alourdit le code et complique la
                                                   compréhension pour les
                                                   mainteneurs. Fait perdre du temps lors des
                                                   revues, tests et évolutions. Masque potentiellement de vrais
                                                   défauts ou intentions métier
                                                   oubliées.
                                                            IMPACT
Le code inutilisé contribue à la complexité et diminue la maintenabilité
```

QA ISO 5055 Page 69 of 108

![](_page_69_Figure_0.jpeg)

QA ISO 5055 Page 70 of 108

### CWE-561 - Dead Code

![](_page_70_Picture_1.jpeg)

SOLUTION

à vous de la déterminer

![](_page_70_Picture_4.jpeg)

18

QA ISO 5055 Page 71 of 108

| Nom<br>du seuil<br>(Threshold)                                                                      | Description<br>/ Ce<br>qu'il<br>mesure                                                      | Valeur<br>par<br>défaut  | Interprétation                                                                                          |
|-----------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------|--------------------------|---------------------------------------------------------------------------------------------------------|
| <numberofinheritancelevelsthresholdvalue></numberofinheritancelevelsthresholdvalue>                 | maximum<br>value<br>of number of parent class<br>units                                      | 7<br>niveaux             | Table<br>volumineuse<br>→<br>risque<br>de<br>lenteur dans<br>les<br>requêtes<br>et surcharges<br>d'E/S. |
| <numberofchildrenthresholdvalue></numberofchildrenthresholdvalue>                                   | maximum<br>value<br>of number of child<br>classes                                           | 10<br>enfants            | Trop<br>de<br>jointures<br>→<br>requêtes<br>lourdes, temps<br>d'exécution<br>élevé.                     |
| <percentageofcommentedoutinstructio<br>nsThresholdValue&gt;</percentageofcommentedoutinstructio<br> | maximum<br>value<br>of percentage<br>of instructions<br>that are<br>in<br>comments          | 2%                       | Requête<br>trop<br>complexe<br>→<br>surconsommation<br>CPU<br>et mémoire.                               |
| <indexrangethresholdvalue></indexrangethresholdvalue>                                               | Taille<br>maximale<br>du<br>segment d'un<br>index<br>parcouru<br>lors<br>d'une<br>recherche | 10<br>valeurs            | Si trop<br>de<br>lignes<br>sont scannées<br>→<br>index<br>inefficace.                                   |
| <numberoflinesofcodethresholdvalue></numberoflinesofcodethresholdvalue>                             | maximum<br>value<br>of number of lines<br>of code                                           | 1000<br>lines<br>of code | Trop<br>d'index<br>→<br>ralentit les<br>insertions<br>et<br>mises<br>à jour.                            |
| <parameternumberthreshold></parameternumberthreshold>                                               | maximum<br>value<br>of parameters<br>in<br>signature                                        | 7                        | Trop<br>de<br>requêtes<br>→<br>surcharge<br>réseau<br>ou<br>serveur.                                    |

« Dans la mesure de performance du code selon la norme ASCPEM, plusieurs types de seuils ou thresholds sont définis.

Ces seuils servent à identifier les dépassements de bonnes pratiques en matière d'efficacité du code et de gestion des ressources.

Autrement dit, ce sont des valeurs limites : si le code les dépasse, il peut entraîner une dégradation des performances, une consommation excessive ou un temps de réponse lent.

On distingue sept principaux seuils. »

### DataAccessComponentList

Ce seuil correspond à la liste des composants du logiciel qui gèrent les accès aux données. Il permet de définir clairement les parties du code responsables des opérations sur la base de don nées.

L'objectif est de bien isoler ces composants pour mieux mesurer leur performance et éviter une dispersion des accès aux données dans tout le code.

### NumberOfRowsThresholdValue

Il s'agit du nombre de lignes dans une table de données.

Le seuil par défaut est fixé à 1 000 000 de lignes.

Lorsqu'une table dépasse ce volume, les requêtes et les analyses deviennent plus coûteuses.

Cela peut provoquer un index scan important ou des temps de lecture très longs, surtout si les index sont mal configurés.

QA ISO 5055 Page 72 of 108

### NumberOf.JoinsThresholdValue

Ce seuil définit le nombre maximal de jointures dans une requête SQL.

Le seuil par défaut est 5 jointures.

Au-delà, les requêtes deviennent complexes, plus lentes à exécuter et peuvent entraîner une consommation excessive de mémoire pour le traitement des relations entre tables.

### NumberOfSubQueriesThresholdValue

Il correspond au nombre de sous-requêtes imbriquées dans une requête principale. Le seuil est fixé à 3 sous-requêtes.

Trop de sous-requêtes augmentent la latence, car la base doit exécuter plusieurs requêtes internes avant de produire le résultat final.

Cela nuit à l'efficacité globale du traitement.

### IndexRangeThresholdValue

Ce seuil mesure l'étendue de la recherche dans un index.

Le seuil par défaut est 10.

Si une requête doit parcourir un grand nombre de lignes dans l'index, cela indique une recherche inefficace, par exemple lorsque les critères de filtrage ne sont pas sélectifs. Résultat : la base fait presque un scan complet, perdant l'avantage de l'indexation.

### NumberOfTableIndicesThresholdValue

Ce seuil indique le nombre maximal d'index qu'une table doit contenir, avec un seuil de 3 index.

Trop d'index augmentent la charge mémoire et le coût des mises à jour : à chaque insertion ou modification de données, tous les index doivent être ajustés.

Un équilibre est donc nécessaire entre rapidité de recherche et efficacité de mise à jour.

### NumberOfDataQueriesThresholdValue

Ce seuil représente le nombre maximal de requêtes de données autorisées par composant.

Par défaut : 2 requêtes côté client, et 5 requêtes côté serveur.

L'objectif est de limiter le nombre d'allers-retours avec la base de données, qui dégradent la performance et la consommation réseau.

### NumberOfAggregatedObjectsThresholdValue

Enfin, ce seuil concerne le nombre maximal d'objets agrégés dans une structure de données.

QA ISO 5055 Page 73 of 108

Le seuil par défaut est 5.

Cela signifie qu'un objet ne doit pas contenir trop de sous-objets complexes (non primitifs).

Sinon, la mémoire et le temps d'accès augmentent, rendant le programme moins efficace.

https://chatgpt.com/c/6900863b-8560-8331-aebb-5aef0a60c911

QA ISO 5055 Page 74 of 108

![](_page_74_Picture_0.jpeg)

https://app.pixverse.ai/home

22

QA ISO 5055 Page 75 of 108

![](_page_75_Picture_0.jpeg)

QA ISO 5055 Page 76 of 108

![](_page_76_Figure_0.jpeg)

QA ISO 5055 Page 77 of 108

![](_page_77_Figure_0.jpeg)

QA ISO 5055 Page 78 of 108

# **LA DETTE TECHNIQUE, C'EST COMME UN EMPRUNT…**

Quand on prend un raccourci dans le code, c'est un peu comme emprunter de l'argent pour aller plus vite.

On avance plus rapidement aujourd'hui , mais on devra rembourser plus tard avec des intérêts — sous forme de bugs, de maintenance et de refactorisation.

![](_page_78_Picture_3.jpeg)

23

Le développement continu, qui rend certaines solutions anciennes inefficaces. L'absence de définition claire en amont (on commence sans spécifications consolidées) Le manque de compétences techniques ou de compréhension du domaine Le couplage excessif entre modules

QA ISO 5055 Page 79 of 108

# **DETTE TECHNIQUE**

La dette technique (ou technical debt ) désigne le **coût futur** de **réusinage** ou de **maintenance** qui résulte du fait de privilégier la rapidité ou des raccourcis à court terme au lieu d'une bonne qualité de code.

## **Quelques causes de la dette technique**

![](_page_79_Picture_3.jpeg)

- Le développement continu
- L'absence de définition claire en amont (on commence sans spécifications consolidées)
- Le manque de compétences techniques ou de compréhension du domaine
- Le couplage excessif entre modules

23

Le développement continu, qui rend certaines solutions anciennes inefficaces. L'absence de définition claire en amont (on commence sans spécifications consolidées) Le manque de compétences techniques ou de compréhension du domaine Le couplage excessif entre modules

QA ISO 5055 Page 80 of 108

![](_page_80_Picture_0.jpeg)

### **Indicateurs principaux :**

- Technical Debt (temps estimé pour corriger tous les problèmes).
- Technical Debt Ratio (TDR) : % de dette technique par rapport au coût de développement du code.
- Maintenability Rating (note de A à E selon le TDR).

23

La dette technique correspond à la somme des coûts de résolution des problèmes de maintenabilité.

Le coût de résolution d'un problème correspond à l'effort (en minutes) nécessaire pour résoudre le problème. Il est déduit de l'effort affecté à la règle à l'origine du problème. ==>Une journée de 8 heures est supposée lorsque la dette technique est exprimée en jours.

==> Lorsque le coût de développement d'une ligne de code est prédéfini dans la base de données (par défaut, 30 minutes, peut être modifié, voir Métriques de code ).

QA ISO 5055 Page 81 of 108

## **Types de dettes techniques**

![](_page_81_Picture_1.jpeg)

décisions prises en connaissance de cause, en acceptant les compromis pour aller plus vite, avec l'espoir de revenir plus tard.

### **Dette intentionnelle Dette non intentionnelle Dette environnementale**

code "sale" introduit sans le vouloir, souvent dans la précipitation, sans tests ou revue suffisante.

dette qui s'accumule du fait de facteurs externes mises à jour d'OS, dépendances tierces, API externes, etc

24

\*\* Reporter le refactoring d'un module complexe pour livrer une fonctionnalité rapidement

Ignorer certaines bonnes pratiques de codage pour accélérer la livraison \*\*Dette introduite sans le vouloir, souvent par manque de temps, d'expérience ou de tests.

Caractéristique : le code devient "sale" ou difficile à maintenir sans plan initial pour cela.

### Exemple :

Bugs ou code dupliqué introduits dans la précipitation

Absence de tests unitaires

Relecture insuffisante du code

\*\*\*: Dette qui apparaît à cause de facteurs externes à l'équipe ou au projet.

Caractéristique : souvent imprévisible, dépend d'éléments extérieurs.

### Exemple :

Mise à jour de systèmes d'exploitation qui rend certaines parties du code obsolètes

Changements dans les dépendances ou bibliothèques tierces

QA ISO 5055 Page 82 of 108 Modification d'API externes utilisées dans le projet

Impact : nécessité d'adapter le code ou l'architecture pour rester compatible.

QA ISO 5055 Page 83 of 108

![](_page_83_Figure_0.jpeg)

L'adoption de l'ISO 5055 va au-delà de la simple conformité technique ; elle représente un levier stratégique puissant pour les entreprises, permettant d'optimiser les processus de développement logiciel et d'améliorer la valeur globale des produits.

QA ISO 5055 Page 84 of 108

![](_page_84_Figure_0.jpeg)

QA ISO 5055 Page 85 of 108

![](_page_85_Figure_0.jpeg)

QA ISO 5055 Page 86 of 108

![](_page_86_Figure_0.jpeg)

QA ISO 5055 Page 87 of 108

![](_page_87_Picture_0.jpeg)

QA ISO 5055 Page 88 of 108

# **COMPARAISON DES OUTILS**

| Critère                        | CAST Software                                    | PMD         | Checkstyle     | SpotBugs        | SonarQube                       |
|--------------------------------|--------------------------------------------------|-------------|----------------|-----------------|---------------------------------|
| Niveau d'analyse               | Architecture & Code                              | Code source | Code source    | Bytecode        | Code source & intégration       |
| Portée                         | Multi-langages, grands systèmes Java, Apex       |             | Java           | Java            | Multi-langages                  |
| Conformité ISO 5055 Oui (CISQ) |                                                  | Non         | Non            | Non             | Partielle (inspirée CISQ)       |
| Interface                      | Web + Rapports graphiques                        | CLI/IDE     | IDE            | IDE             | Web UI complète                 |
| Usage principal                | Analyse globale & dette techniqu Qualité de code |             | Style & normes | Bugs potentiels | Suivi continu & dette technique |
| Coût                           | Élevé                                            | Gratuit     | Gratuit        | Gratuit         | Gratuit / Premium               |

30

QA ISO 5055 Page 89 of 108

![](_page_89_Figure_0.jpeg)

- + (Software-as-a-Service)
- + Ces couleurs sont visibles sur la page principale du projet dans SonarQube Cloud, à côté du nom de la branche ou de la pull request.

QA ISO 5055 Page 90 of 108

![](_page_90_Figure_0.jpeg)

QA ISO 5055 Page 91 of 108

![](_page_91_Figure_0.jpeg)

QA ISO 5055 Page 92 of 108

![](_page_92_Figure_0.jpeg)

QA ISO 5055 Page 93 of 108

![](_page_93_Figure_0.jpeg)

QA ISO 5055 Page 94 of 108

![](_page_94_Figure_0.jpeg)

QA ISO 5055 Page 95 of 108

![](_page_95_Figure_0.jpeg)

QA ISO 5055 Page 96 of 108

![](_page_96_Figure_0.jpeg)

QA ISO 5055 Page 97 of 108

![](_page_97_Figure_0.jpeg)

QA ISO 5055 Page 98 of 108

![](_page_98_Figure_0.jpeg)

QA ISO 5055 Page 99 of 108

![](_page_99_Picture_0.jpeg)

QA ISO 5055 Page 100 of 108

# **EXEMPLE D'OUTIL IA**

**1**

### **SNYK**

- Snyk est un outil de **sécurité** pour développeurs qui aide à identifier, corriger et prévenir les vulnérabilités dans le code et les dépendances d'un projet.
- Il s'intègre facilement dans les environnements de développement modernes (GitHub, GitLab, VS Code, Docker, Kubernetes…).

![](_page_100_Picture_5.jpeg)

26

Objectif : Présenter les principaux outils utilisés pour évaluer la maintenabilité du code source selon les standards ISO/IEC 5055.

QA ISO 5055 Page 101 of 108

![](_page_101_Figure_0.jpeg)

QA ISO 5055 Page 102 of 108

![](_page_102_Figure_0.jpeg)

QA ISO 5055 Page 103 of 108

![](_page_103_Figure_0.jpeg)

QA ISO 5055 Page 104 of 108

![](_page_104_Figure_0.jpeg)

QA ISO 5055 Page 105 of 108

![](_page_105_Figure_0.jpeg)

QA ISO 5055 Page 106 of 108

![](_page_106_Figure_0.jpeg)

QA ISO 5055 Page 107 of 108

![](_page_107_Figure_0.jpeg)

QA ISO 5055 Page 108 of 108