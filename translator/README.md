# Propojení agentů

1. python3 translator/pipeline.py extract SOURCE report.json
2. Označit každý kandidát jako ui nebo non_ui. Extraktor je lexikální, nepokrývá grafické texty ani všechny jazykové konstrukce.
3. Po spuštění lokálního modelu: python3 translator/pipeline.py propose SOURCE report.json
4. Zkontrolovat návrhy, skutečnou šířku textu, kontext a označit schválené UI položky approved: true.
5. python3 translator/pipeline.py apply SOURCE report.json

Druhý průchod používá stejný model, nejde o nezávislý model ani důkaz kvality. Automatická klasifikace a publikace zůstávají blokované. Při aktualizaci vytvořit nový report z celého zdroje. Spouštět na izolované pracovní kopii. GitHub Actions dosud nejsou napojeny na tento řetězec.
