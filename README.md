# Colin Soldati — site v3.2

Site statique personnalisé, sans PHP ni WordPress. Les 15 pages HTML sont générées par Python (bibliothèque standard uniquement). Le contenu est stocké en JSON et éditable via Pages CMS. Le dépôt contient uniquement du contenu publiable : aucun mot de passe, message privé ou secret.

## Tester localement

```sh
python3 build.py
python3 -m http.server 8000 --directory dist
```

Ouvrir http://localhost:8000. Les dates sont calculées selon Europe/Zurich. Pour un aperçu figé au 28 novembre 2026 : `SITE_DATE=2026-11-28 python3 build.py`.

## GitHub Pages

1. Créer un dépôt public GitHub (par exemple `colinsoldati-website`), branche `main`. Attention : tout le code et tout le contenu du dépôt seront publics, y compris les brouillons et l'historique. Ne jamais ajouter de contenu confidentiel.
2. Décompresser l'archive et déposer son contenu à la racine, y compris `.github` et `.pages.yml` (fichiers cachés). Ne pas importer le vieux site PHP. Le dossier `dist` est généré automatiquement.
3. Settings > Pages > Build and deployment > Source : GitHub Actions. Dans Actions, lancer `Publish website` au besoin. Une modification sur main déclenche la génération ; un lancement quotidien reclasse les dates (le planificateur GitHub peut avoir du retard).
4. Tester l'URL GitHub avant de modifier les DNS. Les liens internes sont relatifs ; les métadonnées canoniques pointent volontairement vers le futur domaine final.
5. Vérifier le domaine dans les paramètres GitHub du compte avec le TXT fourni, puis définir `colinsoldati.com` dans Settings > Pages > Custom domain. Chez le gestionnaire DNS, configurer l'apex avec les enregistrements A officiels GitHub Pages et `www` en CNAME vers `<compte>.github.io`. Préserver les MX/TXT e-mail existants. Activer Enforce HTTPS une fois le certificat disponible. Voir https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site . Ne pas supprimer Carrd avant validation.
6. Le transfert du domaine vers Infomaniak peut être effectué séparément. Sauvegarder les DNS Cloudflare, vérifier les conditions de transfert, récupérer le code d'autorisation, recréer les DNS chez Infomaniak. Le site peut rester chez Carrd pendant le transfert si les DNS sont reproduits correctement.

## Administration

Sur https://app.pagescms.org, connecter GitHub et autoriser l'application uniquement pour le dépôt du site. `.pages.yml` décrit les écrans Concerts, Textes, Photos et vidéos, Paramètres. Ajouter une date, l'heure facultative, les titres traduits, la ville, la salle, le programme, le lien et cocher Publié. Enregistrer sur main pour déclencher le déploiement. Les concerts passés restent dans les archives. Les trois tournées SJSO sans dates exactes ont été retirées de la version publique ; les ajouter comme concerts individuels lorsque les dates sont connues. Aucun test réel de connexion Pages CMS n'a encore été effectué.

## Contact et statistiques

Le formulaire reste désactivé tant qu'aucun endpoint n'est configuré. Créer un formulaire dans Formspree (ou service compatible), confirmer l'adresse de destination, renseigner son URL HTTPS dans `contact_endpoint`. Tester la réception, la protection anti-spam et adapter la notice de confidentialité au prestataire choisi. Les données des visiteurs ne sont jamais enregistrées dans GitHub. Pour les statistiques, créer un site Cloudflare Web Analytics et renseigner le jeton public dans `analytics_token` ; l'hébergement DNS chez Cloudflare n'est pas nécessaire. Aucune statistique ni aucun envoi ne sont activés par défaut. Vérifier les conditions et la confidentialité des services choisis avant activation.

## SEO et lancement

- URL française principale `/`, pages françaises `/biographie/`, `/concerts/`, `/contact/` et versions `/en/`, `/de/`.
- Canonical, hreflang réciproques et x-default, title et descriptions par langue, Open Graph, JSON-LD Person/WebPage, sitemap.xml, robots.txt, HTML complet sans JS, favicon et portrait WebP.
- Vérifier les textes traduits, dates, liens Cadenza/Instagram/YouTube et crédit photo avant publication. La biographie française a été remplacée en v3.1 par le texte fourni par Colin ; les traductions anglaise et allemande sont à valider. Les autres contenus sont inchangés.
- Identifier les anciennes URLs Carrd réellement indexées et conserver leurs chemins si possible. GitHub Pages ne propose pas de redirections serveur 301 personnalisées ; traiter les éventuels anciens chemins au cas par cas. Les ancres Carrd ne sont pas des pages indexées distinctes.
- Après activation HTTPS, vérifier la propriété de domaine dans Google Search Console via TXT DNS chez Infomaniak, soumettre `https://colinsoldati.com/sitemap.xml`, inspecter les pages et surveiller la couverture. Tester sur PageSpeed Insights et Rich Results Test. Aucun score ni classement n'est garanti. Les événements ne disposent pas encore de pages individuelles avec données Event complètes : Google exige une page dédiée et des informations fiables, dont le lieu et la date.
- Vérifier la licence et le crédit du portrait, les mentions légales et la confidentialité selon les services activés.

## Galerie Médias (v3.2)

La page `/medias/` (EN `/en/media/`, DE `/de/medien/`) affiche initialement le portrait existant. Dans Pages CMS > Médias – galerie publique, ajouter un élément Photo ou Vidéo, importer un fichier (nom descriptif, par exemple `colin-soldati-portrait-violon.webp`), renseigner la légende et la description alternative dans les trois langues, le crédit réel, puis cocher Publié et enregistrer. Le portrait initial est ajouté automatiquement sauf s'il existe déjà dans la galerie publiée. Les photos sont affichées sans recadrage et sont cliquables. Le sitemap XML contient automatiquement les URL des images locales publiées et du portrait. Éviter les fichiers trop lourds : préparer les JPEG/WebP avant import (environ 1600–2400 px pour le grand côté selon la source, sans agrandissement artificiel). Aucune conversion automatique des nouveaux fichiers.

Publier uniquement les images dont tu possèdes les droits de diffusion en ligne ; retirer les métadonnées privées (notamment GPS) avant import. Le dépôt GitHub est public, y compris les fichiers importés mais non affichés. La présence dans le sitemap aide la découverte, sans garantir l'indexation ni le classement dans Google Images. Le formulaire, les statistiques et l'intégration Pages CMS doivent encore être testés en ligne.
