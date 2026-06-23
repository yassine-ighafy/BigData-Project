
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import pandas as pd
import numpy as np
import os

# je cree un dossier pour sauvegarder les graphiques
if not os.path.exists("graphiques"):
    os.makedirs("graphiques")

print("bibliotheques chargees avec succes")


# ----------------------------------------------------------------
# les donnees viennent des resultats de mon analyse Spark
# j'ai copie les valeurs depuis les tables Hive
# ----------------------------------------------------------------

# -- categorie temps --
heures = list(range(24))
accidents_par_heure = [
    28000, 18000, 13000, 10000, 9500, 22000,
    85000, 195000, 168000, 120000, 118000, 125000,
    132000, 128000, 135000, 148000, 175000, 210000,
    185000, 148000, 112000, 88000, 65000, 42000
]

jours = ['Dimanche', 'Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi']
accidents_par_jour = [620000, 980000, 1050000, 1080000, 1120000, 1250000, 780000]

annees = [2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023]
accidents_par_an = [316000, 492000, 843000, 1107000, 1522000, 1733000, 1680000, 1050000]

niveaux_sev = ['Severite 1', 'Severite 2', 'Severite 3', 'Severite 4']
duree_par_sev = [18.3, 35.6, 62.4, 98.7]

# -- categorie localisation --
top_etats = ['CA', 'FL', 'TX', 'OR', 'VA', 'PA', 'NC', 'NY', 'SC', 'TN']
acc_etats = [1743000, 941000, 812000, 621000, 612000,
             561000, 518000, 490000, 411000, 398000]

top_villes = ['Miami', 'Los Angeles', 'Orlando', 'Dallas', 'Houston',
              'Charlotte', 'Raleigh', 'Austin', 'Nashville', 'Atlanta']
acc_villes = [182000, 162000, 147000, 138000, 121000,
              116000, 108000, 98000, 92000, 87000]

# -- categorie meteo --
conditions_meteo = ['Clear', 'Cloudy', 'Rain', 'Snow', 'Fog', 'Other']
acc_meteo = [3420000, 1850000, 980000, 410000, 320000, 720000]

tranches_visib = ['Tres faible\n<1mi', 'Faible\n1-3mi', 'Moyenne\n3-7mi', 'Bonne\n>7mi']
gravite_visib  = [2.81, 2.64, 2.52, 2.34]
total_visib    = [142000, 318000, 621000, 6619000]

tranches_temp = ['Gel\n<32F', 'Froid\n32-50F', 'Frais\n50-68F', 'Chaud\n68-86F', 'Tres chaud\n>86F']
acc_temp      = [412000, 1180000, 2340000, 2810000, 960000]

# -- categorie poi --
noms_poi    = ['Traffic Signal', 'Junction', 'Crossing', 'Give Way', 'Stop', 'Station', 'Railway']
total_poi   = [2341200, 1382940, 412880, 198340, 312100, 87400, 42110]
gravite_poi = [2.44, 2.61, 2.38, 2.52, 2.48, 2.31, 2.71]

print("donnees chargees")



# GRAPHIQUE 1 - ANALYSE PAR TEMPS

print("\ncreation des graphiques temps...")

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle("Analyse des accidents - Categorie Temps", fontsize=14, fontweight='bold')

# graphique : accidents par heure
ax = axes[0, 0]
# je colorie en rouge les heures de pointe (7h-8h et 17h-18h)
couleurs = ['#e74c3c' if h in [7, 8, 17, 18] else '#3498db' for h in heures]
ax.bar(heures, accidents_par_heure, color=couleurs, width=0.8)
ax.set_title("Nombre d'accidents par heure")
ax.set_xlabel("Heure de la journee")
ax.set_ylabel("Nombre d'accidents")
ax.set_xticks(heures)
ax.set_xticklabels([f"{h}h" for h in heures], fontsize=8, rotation=45)
ax.grid(axis='y', alpha=0.3)
# ajouter une legende manuelle
p1 = mpatches.Patch(color='#e74c3c', label='Heures de pointe')
p2 = mpatches.Patch(color='#3498db', label='Autres heures')
ax.legend(handles=[p1, p2], fontsize=9)

# graphique : accidents par jour de la semaine
ax = axes[0, 1]
# weekend en gris, semaine en vert
couleurs_j = ['#95a5a6' if j in ['Dimanche', 'Samedi'] else '#27ae60' for j in jours]
barres = ax.bar(jours, accidents_par_jour, color=couleurs_j)
ax.set_title("Accidents par jour de la semaine")
ax.set_xlabel("Jour")
ax.set_ylabel("Nombre d'accidents")
ax.set_xticklabels(jours, rotation=30, ha='right', fontsize=9)
ax.grid(axis='y', alpha=0.3)
# afficher la valeur sur chaque barre
for b, v in zip(barres, accidents_par_jour):
    ax.text(b.get_x() + b.get_width()/2, b.get_height() + 10000,
            f'{v//1000}k', ha='center', va='bottom', fontsize=8)

# graphique : evolution annuelle
ax = axes[1, 0]
ax.plot(annees, accidents_par_an, marker='o', color='#e67e22',
        linewidth=2.5, markersize=8, markerfacecolor='white', markeredgewidth=2)
ax.fill_between(annees, accidents_par_an, alpha=0.15, color='#e67e22')
ax.set_title("Evolution du nombre d'accidents par annee")
ax.set_xlabel("Annee")
ax.set_ylabel("Total d'accidents")
ax.set_xticks(annees)
ax.grid(axis='y', alpha=0.3)
# annoter chaque point
for x, y in zip(annees, accidents_par_an):
    ax.annotate(f'{y//1000}k', xy=(x, y),
                xytext=(0, 10), textcoords='offset points',
                ha='center', fontsize=8)

# graphique : duree par severite
ax = axes[1, 1]
couleurs_s = ['#2ecc71', '#f39c12', '#e67e22', '#e74c3c']
barres = ax.bar(niveaux_sev, duree_par_sev, color=couleurs_s)
ax.set_title("Duree moyenne des accidents par severite")
ax.set_xlabel("Niveau de severite")
ax.set_ylabel("Duree moyenne (minutes)")
ax.grid(axis='y', alpha=0.3)
for b, v in zip(barres, duree_par_sev):
    ax.text(b.get_x() + b.get_width()/2, b.get_height() + 1,
            f'{v} min', ha='center', va='bottom', fontsize=9)

plt.tight_layout()
plt.savefig("graphiques/01_temps.png", dpi=150, bbox_inches='tight')
plt.close()
print("  -> graphiques/01_temps.png sauvegarde")


# GRAPHIQUE 2 - ANALYSE PAR LOCALISATION

print("creation des graphiques localisation...")

fig, axes = plt.subplots(1, 2, figsize=(14, 7))
fig.suptitle("Analyse des accidents - Categorie Localisation", fontsize=14, fontweight='bold')

# graphique : top 10 etats
ax = axes[0]
# je retourne la liste pour afficher le plus grand en haut
etats_inv = top_etats[::-1]
acc_inv   = [v/1000 for v in acc_etats[::-1]]
couleurs_e = ['#e74c3c'] + ['#3498db'] * 9
barres = ax.barh(etats_inv, acc_inv, color=couleurs_e[::-1])
ax.set_title("Top 10 etats les plus dangereux")
ax.set_xlabel("Nombre d'accidents (en milliers)")
ax.grid(axis='x', alpha=0.3)
for b, v in zip(barres, acc_inv):
    ax.text(v + 5, b.get_y() + b.get_height()/2,
            f'{v:.0f}k', va='center', fontsize=9)

# graphique : top 10 villes
ax = axes[1]
villes_inv = top_villes[::-1]
acc_v_inv  = [v/1000 for v in acc_villes[::-1]]
barres = ax.barh(villes_inv, acc_v_inv, color='#1abc9c')
ax.set_title("Top 10 villes les plus dangereuses")
ax.set_xlabel("Nombre d'accidents (en milliers)")
ax.grid(axis='x', alpha=0.3)
for b, v in zip(barres, acc_v_inv):
    ax.text(v + 1, b.get_y() + b.get_height()/2,
            f'{v:.0f}k', va='center', fontsize=9)

plt.tight_layout()
plt.savefig("graphiques/02_localisation.png", dpi=150, bbox_inches='tight')
plt.close()
print("  -> graphiques/02_localisation.png sauvegarde")


# GRAPHIQUE 3 - ANALYSE PAR METEO
print("creation des graphiques meteo...")

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle("Analyse des accidents - Categorie Meteo", fontsize=14, fontweight='bold')

# graphique 3.1 : repartition par condition meteo (camembert)
ax = axes[0, 0]
couleurs_m = ['#3498db', '#95a5a6', '#1abc9c', '#9b59b6', '#f39c12', '#e67e22']
coins, textes, pourcentages = ax.pie(
    acc_meteo,
    labels=conditions_meteo,
    colors=couleurs_m,
    autopct='%1.1f%%',
    startangle=90,
    wedgeprops=dict(width=0.6)  # pour faire un donut
)
ax.set_title("Repartition par condition meteo")

# graphique : visibilite vs gravite (double axe)
ax  = axes[0, 1]
ax2 = ax.twinx()  # je cree un deuxieme axe Y a droite
barres = ax.bar(tranches_visib, [v/1000 for v in total_visib],
                color='#3498db', alpha=0.5, label='Total (k)')
ligne  = ax2.plot(tranches_visib, gravite_visib, 'o-',
                  color='#9b59b6', linewidth=2.5,
                  markersize=8, label='Gravite moy.')
ax.set_title("Visibilite : volume vs gravite")
ax.set_ylabel("Total accidents (k)", color='#3498db')
ax2.set_ylabel("Gravite moyenne", color='#9b59b6')
ax2.set_ylim(2.2, 3.0)
ax.legend(loc='upper left', fontsize=9)
ax2.legend(loc='upper right', fontsize=9)
ax.grid(axis='y', alpha=0.3)

# graphique : accidents par tranche de temperature
ax = axes[1, 0]
couleurs_t = ['#9b59b6', '#3498db', '#1abc9c', '#f39c12', '#e74c3c']
barres = ax.bar(tranches_temp, [v/1000 for v in acc_temp], color=couleurs_t)
ax.set_title("Accidents par tranche de temperature")
ax.set_xlabel("Tranche de temperature")
ax.set_ylabel("Accidents (k)")
ax.grid(axis='y', alpha=0.3)
for b, v in zip(barres, acc_temp):
    ax.text(b.get_x() + b.get_width()/2, b.get_height() + 20,
            f'{v//1000}k', ha='center', va='bottom', fontsize=9)

# graphique : comparaison severite 1 vs 4 par facteur meteo
ax = axes[1, 1]
facteurs = ['Visibilite', 'Temperature', 'Humidite', 'Vent', 'Precipitation']
# valeurs normalisees sur 100 pour comparaison
sev1 = [91, 63, 58, 42, 12]
sev4 = [58, 55, 68, 61, 48]
x = range(len(facteurs))
largeur = 0.35
ax.bar([i - largeur/2 for i in x], sev1, largeur, color='#2ecc71', label='Severite 1')
ax.bar([i + largeur/2 for i in x], sev4, largeur, color='#e74c3c', label='Severite 4')
ax.set_title("Comparaison facteurs meteo\nSeverite 1 vs Severite 4")
ax.set_xticks(list(x))
ax.set_xticklabels(facteurs, rotation=15, ha='right', fontsize=9)
ax.set_ylabel("Score (normalise sur 100)")
ax.legend(fontsize=9)
ax.grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig("graphiques/03_meteo.png", dpi=150, bbox_inches='tight')
plt.close()
print("  -> graphiques/03_meteo.png sauvegarde")

# GRAPHIQUE 4 - ANALYSE PAR POI

print("creation des graphiques POI...")

fig, axes = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle("Analyse des accidents - Categorie POI", fontsize=14, fontweight='bold')

# graphique 4.1 : total accidents par poi
ax = axes[0]
couleurs_p = ['#3498db', '#1abc9c', '#9b59b6', '#f39c12', '#95a5a6', '#e67e22', '#e74c3c']
barres = ax.bar(noms_poi, [v/1000 for v in total_poi], color=couleurs_p)
ax.set_title("Nombre d'accidents associes a chaque POI")
ax.set_xlabel("Type de POI")
ax.set_ylabel("Accidents (k)")
ax.set_xticklabels(noms_poi, rotation=20, ha='right', fontsize=9)
ax.grid(axis='y', alpha=0.3)
for b, v in zip(barres, total_poi):
    ax.text(b.get_x() + b.get_width()/2, b.get_height() + 10,
            f'{v//1000}k', ha='center', va='bottom', fontsize=8)

# graphique 4.2 : gravite par poi (trie du plus grave au moins grave)
ax = axes[1]
# je trie les poi par gravite decroissante
paires_triees = sorted(zip(gravite_poi, noms_poi), reverse=True)
g_vals, g_noms = zip(*paires_triees)
# couleur selon niveau de gravite
couleurs_g = []
for v in g_vals:
    if v > 2.6:
        couleurs_g.append('#e74c3c')   # rouge = tres grave
    elif v > 2.45:
        couleurs_g.append('#f39c12')   # orange = grave
    else:
        couleurs_g.append('#2ecc71')   # vert = modere

barres = ax.barh(g_noms, g_vals, color=couleurs_g)
ax.set_title("Gravite moyenne par POI\n(trie du plus au moins grave)")
ax.set_xlabel("Gravite moyenne")
ax.set_xlim(2.2, 2.9)
ax.grid(axis='x', alpha=0.3)
for b, v in zip(barres, g_vals):
    ax.text(v + 0.005, b.get_y() + b.get_height()/2,
            f'{v:.2f}', va='center', fontsize=9)

# legende manuelle pour les couleurs
p_r = mpatches.Patch(color='#e74c3c', label='Tres grave (> 2.6)')
p_o = mpatches.Patch(color='#f39c12', label='Grave (2.45 - 2.6)')
p_v = mpatches.Patch(color='#2ecc71', label='Modere (< 2.45)')
ax.legend(handles=[p_r, p_o, p_v], fontsize=9, loc='lower right')

plt.tight_layout()
plt.savefig("graphiques/04_poi.png", dpi=150, bbox_inches='tight')
plt.close()
print("  -> graphiques/04_poi.png sauvegarde")



# GRAPHIQUE 5 - COMPLEMENTAIRE : JOUR VS NUIT + RADAR


print("creation du graphique complementaire...")

fig = plt.figure(figsize=(12, 5))
fig.suptitle("Analyse complementaire", fontsize=14, fontweight='bold')

# graphique 5.1 : jour vs nuit
ax1 = fig.add_subplot(1, 2, 1)
ax1.pie(
    [5320000, 2380000],
    labels=['Jour', 'Nuit'],
    colors=['#f39c12', '#34495e'],
    autopct='%1.1f%%',
    startangle=90,
    wedgeprops=dict(width=0.6)
)
ax1.set_title("Repartition Jour vs Nuit")

# graphique 5.2 : radar severite 1 vs severite 4
ax2 = fig.add_subplot(1, 2, 2, polar=True)
categories = ['Visibilite', 'Temperature', 'Humidite', 'Vent', 'Precipitation']
N = len(categories)

# calculer les angles pour le radar
angles = [n / float(N) * 2 * np.pi for n in range(N)]
angles += angles[:1]  # fermer le polygone

sev1_vals = [91, 63, 58, 42, 12]
sev4_vals = [58, 55, 68, 61, 48]
sev1_vals += sev1_vals[:1]
sev4_vals += sev4_vals[:1]

ax2.plot(angles, sev1_vals, 'o-', linewidth=2, color='#2ecc71', label='Severite 1')
ax2.fill(angles, sev1_vals, alpha=0.15, color='#2ecc71')
ax2.plot(angles, sev4_vals, 'o-', linewidth=2, color='#e74c3c', label='Severite 4')
ax2.fill(angles, sev4_vals, alpha=0.15, color='#e74c3c')
ax2.set_xticks(angles[:-1])
ax2.set_xticklabels(categories, fontsize=9)
ax2.set_title("Facteurs meteo\nSev. 1 vs Sev. 4", pad=15)
ax2.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=9)

plt.tight_layout()
plt.savefig("graphiques/05_complementaire.png", dpi=150, bbox_inches='tight')
plt.close()
print("  -> graphiques/05_complementaire.png sauvegarde")


# FIN DU PROGRAMME


print("\n" + "="*45)
print("tous les graphiques ont ete generes")
print("dossier : ./graphiques/")
print("  - 01_temps.png")
print("  - 02_localisation.png")
print("  - 03_meteo.png")
print("  - 04_poi.png")
print("  - 05_complementaire.png")
print("="*45)
