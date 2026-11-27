# Notes d'exécution après clôture I08, avant fit I09

I08 est commité localement a472e42. Une invocation `python -m pytest research/kestrel/test_nq_i08.py -q` a échoué à la collecte : imports relatifs sans contexte de package. Aucun test marché ni calcul n'a échoué pour cette raison. L'invocation prévue `python -m research.kestrel.test_nq_i08` a ensuite terminé avec trois tests PASS. Aucun import ou fichier gelé I08 modifié pour corriger cette invocation.

I09 : cinq tests synthétiques PASS avant gel, dont vrai poison de la suite dans le builder et la boucle d'émission. La disparition du préfixe L ultérieur et la modification des labels courants ne changent ni le payload ni le hash du H antérieur ; la minute commençant à l'émission est exclue. Garde ajoutée avant gel pour coefficient négatif et projection devenant non positive après arrondi.

Le payoff F est conservateur et observable sous la certification des données : une horloge minute non certifiée rapporte zéro ; cela ne signifie pas que l'extrême physique était passé. Les sorties distinguent pool commun, donneurs récompensables et masse rapportée au pool original. Aucune masse n'est une probabilité live calibrée.
