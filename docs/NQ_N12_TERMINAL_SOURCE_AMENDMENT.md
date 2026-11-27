# N12 r1 — correction de validité du label terminal avant sélection

Le code6dad55f contient déjà avant prepare l'assertion dernier timestamp=
dernier end−300 et available_at=end. Le pilote demande en plus validation de
TOUTE la grille active et exclusion explicite des barres hors blocs pour Q.
Cette garde n'était pas complète dans le premier worker. Aucun score de
sélection/2024 n'a été agrégé ou consulté ; préserver ses sorties comme invalides,
ne pas modifier le worker vivant, ne pas lancer une seconde copie identique.

Révision r1 séparée, même protocole/modèle/paramètres/innovations : le nouveau
label Y/Q est admissible seulement si chaque slot attendu du contrat est unique,
présent et available_at=timestamp+300, dernier slot=end−300 et available_at=end.
Filtrer explicitement sur l'union des blocs actifs attendus avant calcul Q.
Les imprimés hors blocs restent dans la source et sont recensés, ne deviennent
pas des pas de Q. Q somme seulement les différences dont timestamps distants
exactement300s, pas à travers une pause. Si la garde échoue : aucun label Y/Q
ajouté, aucune substitution par la dernière ligne observée. Le jour courant
reste au dénominateur et peut garder ses observations préfixes honnêtes.

Q01/cibles complètes/D20/contrôle ne changent pas. Il s'agit de l'éligibilité de
nouveaux labels terminaux N12, pas d'une correction rétrospective de la cible NQ.
Deux méthodes préannoncées seulement ; le worker invalide n'est pas une nouvelle
comparaison sélectionnée et doit rester déclaré dans le compte des incidents.
