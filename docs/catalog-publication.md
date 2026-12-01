# Synchronizace a publikace

Synchronizace načítá seznam povolených veřejných repozitářů z config/catalog.json, kontroluje deklarovanou licenci a získává aktuální commit výchozí větve. Seznam je zatím prázdný: adaptér oficiálního Flipper katalogu nebyl ověřen. Výstup je seznam kandidátů, nikoli detekce rozdílu proti publikovaným verzím. Publikační fáze ověřuje hash a SDK a záměrně blokuje vydání do doby, než bude dostupná důvěryhodná validace ABI, pokrytí překladu a licenční balíček. Automatický interval a zapisovací oprávnění nejsou zapnuté. Žádné workflow nebylo spuštěno.
