
# spark_cleaning.py
# Nettoyage du dataset US Accidents avec PySpark
# Étape 3 du pipeline Big Data

 
#
# SparkSession  : point d'entrée pour utiliser Spark
# col           : référencer une colonne par son nom
# to_timestamp  : convertir texte → vrai format date
# year          : extraire l'année depuis une date
# when/lower/trim : pour normaliser les conditions météo
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_timestamp, year, when, lower, trim
 
#  SESSION SPARK
# SparkSession = la porte d'entrée pour utiliser Spark
# appName      : nom du job (visible dans l'interface Spark)
# master       : local[*] = utiliser tous les cœurs CPU du PC
# driver.memory: allouer 6 GB de RAM pour le traitement
# getOrCreate  : créer une nouvelle session ou réutiliser l'existante
spark = SparkSession.builder \
    .appName("US_Accidents") \
    .master("local[*]") \
    .config("spark.driver.memory", "6g") \
    .getOrCreate()
 
# CHARGER LES DONNÉES DEPUIS HDFS
# spark.read.csv : lire un fichier CSV distribué dans HDFS
# header=True    : première ligne = noms des colonnes
# inferSchema    : détecter automatiquement les types (int, float, string...)
# Résultat : df avec 7.7 millions de lignes et 46 colonnes
df = spark.read.csv(
    # : chemin HDFS 
   "hdfs://namenode:9000/accidents/donnes_brutes/US_Accidents_March23.csv",
    header=True,
    inferSchema=True
)
 
print(f"Colonnes chargées : {len(df.columns)}")  # doit afficher 46
print(f"Lignes chargées   : {df.count():,}")      # doit afficher ~7.7M
 
# SUPPRIMER LES COLONNES INUTILES 
#  déclarer la liste 
# On supprime les colonnes qui :
#   - ont trop de valeurs manquantes (End_Lat, End_Lng = 44% vides)
#   - ne sont pas utiles pour notre analyse
colonnes_a_supprimer = [
    "Description",      # texte libre, difficile à analyser
    "Source",           # source de l'info, pas utile
    "End_Lat",          # 44% de valeurs manquantes
    "End_Lng",          # 44% de valeurs manquantes
    "Number",           # numéro de rue, pas utile
    "Side",             # côté de la route, pas utile
    "Country",          # toujours "US", aucune info
    "Zipcode",          # trop précis, on garde City/State
    "Airport_Code",     # code aéroport, pas utile
    "Weather_Timestamp",# doublon avec Start_Time
    "Wind_Chill(F)",    # similaire à Temperature
    "Wind_Direction",   # direction du vent, pas utile
    "No_Exit",          # très rare, pas utile
    "Traffic_Calming",  # très rare, pas utile
    "Turning_Loop",     # très rare, pas utile
    "County",           # on garde City et State
    "Timezone",         # fuseau horaire, pas utile
    "Bump",             # très rare True, pas utile
    "Distance(mi)",     # remplacé par nos filtres GPS
]
 
# drop(*liste) = supprimer toutes les colonnes de la liste en une fois
# df ici c'est normal : premier appel sur les données brutes
df_clean = df.drop(*colonnes_a_supprimer)
 
print(f"Colonnes avant suppression : {len(df.columns)}")   # 46
print(f"Colonnes après suppression : {len(df_clean.columns)}")  # ~27
 
# CORRECTION 3 : to_timestamp() EN PREMIER 
# OBLIGATOIRE : convertir les dates AVANT d'utiliser year() ou hour()
# Sans ça, year() recevrait du texte → erreur ou résultat incorrect
#
# withColumn("nom", valeur) = remplacer une colonne existante
# to_timestamp("colonne")   = convertir texte → timestamp Spark
df_clean = df_clean.withColumn(
    "Start_Time",
    to_timestamp("Start_Time")  # "2021-02-08 05:46:00" → vrai timestamp
)
df_clean = df_clean.withColumn(
    "End_Time",
    to_timestamp("End_Time")
)
 
#  FILTRES DE QUALITÉ 
# Supprimer les lignes avec des valeurs physiquement impossibles
 
# Filtre 1 : coordonnées GPS valides pour les USA
# Latitude  : entre 24° (sud) et 50° (nord)
# Longitude : entre -125° (ouest) et -65° (est)
# Rejette les erreurs de capteurs GPS hors territoire américain
df_clean = df_clean.filter(
    (col("Start_Lat").between(24.0, 50.0)) &
    (col("Start_Lng").between(-125.0, -65.0))
)
 
# Filtre 2 : années dans la plage officielle du dataset (2016-2023)
# year() extrait l'année depuis le timestamp
# Rejette les dates absurdes (ex: 1900, 2099...)
df_clean = df_clean.filter(
    year(col("Start_Time")).between(2016, 2023)
)
 
# Filtre 3 : la fin doit être APRÈS le début
# Si End_Time < Start_Time → erreur de saisie évidente
df_clean = df_clean.filter(
    col("End_Time") >= col("Start_Time")
)
 
# Filtre 4 : visibilité entre 0 et 100 miles
# Visibilité négative ou 500 miles → erreur de capteur météo
df_clean = df_clean.filter(
    col("Visibility(mi)").between(0.0, 100.0)
)
 
# Filtre 5 : vitesse du vent entre 0 et 200 mph (ou null accepté)
# isNull()  : accepter les lignes sans info de vent
# between() : rejeter les valeurs impossibles (ex: 9999 mph)
df_clean = df_clean.filter(
    col("Wind_Speed(mph)").isNull() |
    col("Wind_Speed(mph)").between(0.0, 200.0)
)
 
# VALEURS MANQUANTES POI 
# POI = Points of Interest (caractéristiques de la route)
# Si l'info est absente → on suppose qu'il n'y avait pas l'élément
# fillna({colonne: valeur}) = remplacer les nulls par la valeur donnée
colonnes_poi = [
    "Crossing", 
    "Give_Way",       
    "Junction",      
    "Railway",        
    "Station",        
    "Stop",           
    "Traffic_Signal"  
]
df_clean = df_clean.fillna(
    {col_name: False for col_name in colonnes_poi}
)
 
#  NORMALISATION MÉTÉO 
# Le dataset a +100 valeurs météo différentes (ex: "Light Rain", "Heavy Rain/Showers"...)
# On les regroupe en 6 catégories claires pour l'analyse
#
# lower(trim(col)) = minuscules + supprimer espaces → comparaison fiable
# contains("rain") = True si "rain" est contenu dans la valeur
# when(...).otherwise("Other") = si aucune condition → "Other"
df_clean = df_clean.withColumn(
    "Weather_Condition",
    when(lower(trim(col("Weather_Condition"))).contains("rain"),  "Rain")
    .when(lower(trim(col("Weather_Condition"))).contains("snow"),  "Snow")
    .when(lower(trim(col("Weather_Condition"))).contains("cloud"), "Cloudy")
    .when(lower(trim(col("Weather_Condition"))).contains("clear"), "Clear")
    .when(lower(trim(col("Weather_Condition"))).contains("fog"),   "Fog")
    .otherwise("Other")
    # Résultat : "Light Rain" → "Rain", "Heavy Snow" → "Snow", etc.
)
 
# SUPPRIMER LES LIGNES VIDES 
# dropna(subset=[...]) = supprimer toute ligne où UNE de ces colonnes est vide
# On garde seulement les lignes avec les infos ESSENTIELLES
#
#   utiliser df_clean 
#    Si on écrit df.dropna() → on repart des données brutes
#    et tous les filtres précédents sont perdus 
df_clean = df_clean.dropna(
    subset=["Severity", "State", "Start_Lat", "Start_Lng", "Start_Time"]
)
 
#  SUPPRIMER LES DOUBLONS 
# dropDuplicates(["ID"]) = garder une seule ligne par ID d'accident
# Plus précis que dropDuplicates() global qui compare toutes les colonnes
df_clean = df_clean.dropDuplicates(["ID"])
 
#  RÉSUMÉ AVANT SAUVEGARDE
lignes_finales = df_clean.count()
print(f"\n{'='*50}")
print(f"Lignes avant nettoyage : 7,728,394")
print(f"Lignes après nettoyage : {lignes_finales:,}")
print(f"Colonnes finales       : {len(df_clean.columns)}")
print(f"{'='*50}\n")
 
# SAUVEGARDER DANS HDFS 
#   sauvegarder AVANT spark.stop() 
#    Si on appelle stop() avant write → données perdues en mémoire
#
# write.parquet() : format Parquet = 10x plus rapide que CSV
#                   compressé, optimisé pour Spark/Hive
# mode("overwrite") : si le dossier existe déjà → remplacer
#  chemin HDFS destination
df_clean.write.mode("overwrite").parquet(
    "hdfs://namenode:9000/accidents/donnes_nettoyer"
)
 
print(" Données nettoyées sauvegardées dans HDFS !")
print("Chemin : hdfs://namenode:9000/accidents/donnes_nettoyer/")
 
#  ARRÊTER SPARK 
# spark.stop() = libérer les ressources mémoire et CPU
# Toujours appeler À LA FIN, après toutes les opérations
spark.stop()
print("Session Spark fermée .")