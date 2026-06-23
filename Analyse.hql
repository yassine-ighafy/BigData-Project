
-- RÔLE    : Créer la base de données et la table principale
--           dans Hive à partir du dataset nettoyé dans HDFS
-- EXÉCUTER: hive -f 03a_hive_tables.hql



-- ÉTAPE 1 : Créer la base de données 
CREATE DATABASE IF NOT EXISTS projet_bigdata;

-- Sélectionner la base
USE projet_bigdata;


-- ÉTAPE 2 : Supprimer la table si elle existe déjà
-- (utile si on relance le script)
DROP TABLE IF EXISTS projet_bigdata.accidents;


 ÉTAPE 3 : Créer la table principale
--EXTERNAL = Hive ne supprime pas les données si on drop la table
-- STORED AS PARQUET = format optimisé Big Data
-- LOCATION = chemin du fichier nettoyé dans HDFS

CREATE EXTERNAL TABLE projet_bigdata.accidents (
    ID                  STRING,
    Severity            INT,
    Start_Time          TIMESTAMP,
    End_Time            TIMESTAMP,
    Start_Lat           DOUBLE,
    Start_Lng           DOUBLE,
    Street              STRING,
    City                STRING,
    State               STRING,
    Temperature_F       DOUBLE,
    Humidity_pct        DOUBLE,
    Visibility_mi       DOUBLE,
    Wind_Speed_mph      DOUBLE,
    Precipitation_in    DOUBLE,
    Weather_Condition   STRING,
    Crossing            BOOLEAN,
    Give_Way            BOOLEAN,
    Junction            BOOLEAN,
    Railway             BOOLEAN,
    Station             BOOLEAN,
    Stop                BOOLEAN,
    Traffic_Signal      BOOLEAN,
    Sunrise_Sunset      STRING,
    Civil_Twilight      STRING,
    Duration_min        DOUBLE
)
STORED AS PARQUET
LOCATION 'hdfs://namenode:9000/accidents/donnes_nettoyer/';


--  ÉTAPE 4 : Vérifications 

-- Lister les tables créées
SHOW TABLES IN projet_bigdata;

-- Vérifier la structure de la table
DESCRIBE projet_bigdata.accidents;

-- Compter le nombre de lignes (peut prendre quelques minutes)
SELECT COUNT(*) AS total_lignes FROM projet_bigdata.accidents;

-- Voir les 5 premières lignes
SELECT ID, Severity, State, City, Weather_Condition
FROM projet_bigdata.accidents
LIMIT 5;
