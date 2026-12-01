# GitHub Actions

Šest workflow je připraveno pro ruční spuštění a navazující orchestraci. Zatím jde o kostru, nikoli funkční překladač. Každá fáze úmyslně skončí chybou, dokud nebude implementována. Automatický interval 30 minut se zapne až po ověření funkčního řetězce. Publikace musí být oddělena od sestavování nedůvěryhodných zdrojů; zapisovací token nesmí být dostupný při kompilaci. Artefakty se budou předávat mezi úlohami s kontrolou integrity. Při chybě zůstane předchozí vydání nedotčené. Žádné placené API ani workspace.
