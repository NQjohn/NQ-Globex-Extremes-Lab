# Placement sur le support possible — EXP-20261124-009

Protocole enregistré avant les scores de cette transformation. Périmètre et caps
inchangés, validation 2019–2024, toutes les 1 551 séances, test final fermé.

À minuit, le HOD final est au moins le haut déjà observé, et le LOD final au plus
le bas déjà observé. Certaines zones issues du rectangle empirique commencent
sous ce haut : les ex aequo de masse d'entraînement peuvent gaspiller une partie
de la largeur sur des valeurs déjà impossibles. Diagnostic limité aux données
connues : 524 des 1 545 zones HOD du modèle006 joint W1 sont dans ce cas ;
aucun label futur n'a été utilisé pour choisir la règle suivante.

Pour chaque nouvelle prévision avant sa publication simulée :

- si la borne basse HOD est sous le haut observé arrondi au tick supérieur,
  translater les deux bornes vers le haut pour y placer la borne basse ;
- si la borne haute LOD est au-dessus du bas observé arrondi au tick inférieur,
  translater les deux bornes vers le bas pour y placer la borne haute ;
- conserver exactement la largeur totale. Aucun élargissement ni changement de cap.

Pour toute vraie cible sur ticks compatible avec le préfixe, cette transformation
conserve les succès précédents et peut en ajouter. Il s'agit d'une inclusion de
l'intersection des anciennes zones avec le support possible, pas d'une hypothèse
sur un label futur. Les nouveaux journaux et l'identifiant009 sont distincts :
aucune ancienne prévision n'est réécrite ou déplacée après publication.

Sources gelées de prévisions avant transformation : les24 variantes minuit de007,
les6 de008, et les2 de006 joint_clipped_mass. Les cutoffs, ancres, facteurs et
dates de fit déjà sauvegardés sont conservés. La transformation reçoit seulement
les deux zones et le préfixe observé. Aucun réentraînement ni choix d'une variante
en fonction de ses succès. Cette reprise couvre toutes les variantes inscrites.

Autre modèle, `observed_only`, sans indicateur ni entraînement :
HOD=[haut observé, haut observé+largeur autorisée au tick] ;
LOD=[bas observé-largeur autorisée au tick, bas observé]. Deux caps, deux variantes.
Disponibilité identique au contrôle minuit, y compris les six absences conservées.
**34 variantes minuit** ; à18h, il n'y a pas de préfixe observé et les résultats
007/008 restent inchangés, sans comptabiliser des duplications comme nouveaux essais.

IC blocs10, 2 000 répétitions, graine271828 ; comparaisons appariées aux zones
sources et au contrôle. Les anciennes expériences restent lisibles. La sélection
exploratoire ne devient pas un test indépendant et ne garantit pas les80%.
