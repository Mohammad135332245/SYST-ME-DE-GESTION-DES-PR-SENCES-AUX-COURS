import data
import clear_screan

# ─────────────────────────────────────────────
# MENU
# ─────────────────────────────────────────────

def menu_enseignant(enseignant_id, enseignant_data):
    # Menu principal de l'enseignant connecté
    while True:
        print("\n========================================")
        print("         MENU ENSEIGNANT")
        print("========================================")
        print("  1. Mes séances attribuées")
        print("  2. Saisir les présences")
        print("  3. Consulter les présences d'une séance")
        print("  4. Mes informations")
        print("  5. Modifier mes informations")
        print("  6. Déconnexion")
        print("========================================")
        choix = input("  Votre choix : ").strip()

        if choix == "1":
            afficher_mes_seances(enseignant_id)
        elif choix == "2":
            saisir_presences(enseignant_id)
        elif choix == "3":
            consulter_presences_seance(enseignant_id)
        elif choix == "4":
            mes_informations(enseignant_id)
        elif choix == "5":
            modifier_mes_informations(enseignant_id)
        elif choix == "6":
            print(f"\n  Au revoir !")
            clear_screan.pause()
            clear_screan.refresh()
            break
        else:
            print("  Choix invalide.")

        clear_screan.pause()
        clear_screan.refresh()

# ─────────────────────────────────────────────
# SÉANCES
# ─────────────────────────────────────────────

def afficher_mes_seances(enseignant_id):
    # Récupère toutes les séances attribuées à cet enseignant et les affiche
    conn = data.get_connection()
    cur  = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT s.id, m.nom AS module, s.date, s.heure, s.salle,
               COUNT(se.etudiant_id) AS nb_etudiants
        FROM seances s
        JOIN modules m ON s.module_id = m.id
        LEFT JOIN seance_etudiants se ON s.id = se.seance_id
        WHERE s.enseignant_id = %s
        GROUP BY s.id, m.nom, s.date, s.heure, s.salle
    """, (enseignant_id,))
    seances = cur.fetchall()
    cur.close()
    conn.close()

    if not seances:
        print("\n  Aucune séance ne vous est attribuée.")
        return

    print(f"\n  {'#':<5} {'Module':<25} {'Date':<14} {'Heure':<8} {'Salle':<12} {'Étudiants'}")
    print("  " + "-" * 75)
    for s in seances:
        print(f"  {s['id']:<5} {s['module']:<25} {str(s['date']):<14} {str(s['heure']):<8} {s['salle']:<12} {s['nb_etudiants']}")

# ─────────────────────────────────────────────
# SAISIE DES PRÉSENCES
# ─────────────────────────────────────────────

def saisir_presences(enseignant_id):
    # Marque présent ou absent chaque étudiant d'une séance choisie
    afficher_mes_seances(enseignant_id)

    try:
        sid = int(input("\n  ID de la séance : "))
    except ValueError:
        print("  ID invalide.")
        return

    # find_by_id de data.py — vérifie que la séance existe
    seance = data.find_by_id("seances", sid)
    if not seance or seance["enseignant_id"] != enseignant_id:
        print("  Séance introuvable ou non attribuée.")
        return

    conn = data.get_connection()
    cur  = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT e.id, e.nom
        FROM etudiants e
        JOIN seance_etudiants se ON e.id = se.etudiant_id
        WHERE se.seance_id = %s
    """, (sid,))
    etudiants_rows = cur.fetchall()

    if not etudiants_rows:
        print("  Aucun étudiant inscrit à cette séance.")
        cur.close()
        conn.close()
        return

    # Construire des objets Etudiant depuis les lignes récupérées
    etudiants_objets = [
        data.Etudiant(
            id       = e["id"],
            nom      = e["nom"],
            email    = e.get("email", ""),
            password = e.get("password", ""),
            role     = "etudiant",
            filiere  = e.get("filiere", ""),
            cne      = e.get("cne", "")
        )
        for e in etudiants_rows
    ]

    print(f"\n  Saisie des présences — Séance #{sid}")
    print("  Tapez 'p' pour Présent, 'a' pour Absent\n")

    for etu in etudiants_objets:
        while True:
            rep = input(f"  {etu.nom} (p/a) : ").strip().lower()
            if rep in ["p", "a"]:
                statut = "present" if rep == "p" else "absent"
                break
            print("  Entrez 'p' ou 'a'.")

        # INSERT ou UPDATE si la présence a déjà été saisie
        cur.execute("""
            INSERT INTO presences (seance_id, etudiant_id, statut)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE statut = %s
        """, (sid, etu.id, statut, statut))

    conn.commit()
    cur.close()
    conn.close()
    print("\n  Présences enregistrées avec succès.")

# ─────────────────────────────────────────────
# CONSULTATION DES PRÉSENCES
# ─────────────────────────────────────────────

def consulter_presences_seance(enseignant_id):
    # Affiche le détail et le bilan des présences pour une séance choisie
    afficher_mes_seances(enseignant_id)

    try:
        sid = int(input("\n  ID de la séance : "))
    except ValueError:
        print("  ID invalide.")
        return

    # find_by_id de data.py — vérifie que la séance appartient à cet enseignant
    seance = data.find_by_id("seances", sid)
    if not seance or seance["enseignant_id"] != enseignant_id:
        print("  Séance introuvable ou non attribuée.")
        return

    conn = data.get_connection()
    cur  = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT e.nom, p.statut
        FROM presences p
        JOIN etudiants e ON p.etudiant_id = e.id
        WHERE p.seance_id = %s
        ORDER BY e.nom
    """, (sid,))
    presences = cur.fetchall()
    cur.close()
    conn.close()

    if not presences:
        print("  Aucune présence enregistrée pour cette séance.")
        return

    # get_nom de data.py — affiche le nom du module au lieu de l'id
    nom_module = data.get_nom("modules", seance["module_id"])

    presents = sum(1 for p in presences if p["statut"] == "present")
    absents  = len(presences) - presents

    print(f"\n  Présences — {nom_module} | Séance #{sid}")
    print(f"  Présents : {presents}   Absents : {absents}   Total : {len(presences)}\n")
    print(f"  {'Étudiant':<30} {'Statut'}")
    print("  " + "-" * 45)
    for p in presences:
        statut_str = "Présent" if p["statut"] == "present" else "Absent"
        print(f"  {p['nom']:<30} {statut_str}")

# ─────────────────────────────────────────────
# PROFIL
# ─────────────────────────────────────────────

def mes_informations(enseignant_id):
    # find_by_id de data.py — construit un objet Enseignant pour afficher le profil
    row = data.find_by_id("enseignants", enseignant_id)
    if not row:
        print("  Enseignant introuvable.")
        return

    ens = data.Enseignant(
        id       = row["id"],
        nom      = row["nom"],
        email    = row["email"],
        password = row["password"],
        role     = "enseignant",
        matiere  = row["matiere"]
    )

    print("\n  ── Mes Informations ──")
    print(f"  ID      : {ens.id}")
    print(f"  Nom     : {ens.nom}")
    print(f"  Email   : {ens.email}")
    print(f"  Matière : {ens.matiere}")

def modifier_mes_informations(enseignant_id):
    # find_by_id de data.py — construit un objet Enseignant puis met à jour la base
    row = data.find_by_id("enseignants", enseignant_id)
    if not row:
        print("  Enseignant introuvable.")
        return

    ens = data.Enseignant(
        id       = row["id"],
        nom      = row["nom"],
        email    = row["email"],
        password = row["password"],
        role     = "enseignant",
        matiere  = row["matiere"]
    )

    print("\n  ── Modifier mes Informations ── (Entrée = garder la valeur actuelle)")
    nom     = input(f"  Nom [{ens.nom}] : ").strip()        or ens.nom
    email   = input(f"  Email [{ens.email}] : ").strip()    or ens.email
    matiere = input(f"  Matière [{ens.matiere}] : ").strip() or ens.matiere
    mdp     = input("  Nouveau mot de passe (laisser vide = inchangé) : ").strip()

    conn = data.get_connection()
    cur  = conn.cursor(dictionary=True)

    # Vérifier si le nouvel email est déjà utilisé dans enseignants, etudiants ou utilisateurs
    if email != ens.email:
        cur.execute(
            "SELECT id FROM enseignants WHERE email = %s AND id != %s",
            (email, enseignant_id)
        )
        if cur.fetchone():
            print("  Cet email est déjà utilisé par un autre enseignant.")
            cur.close()
            conn.close()
            return
        cur.execute(
            "SELECT id FROM etudiants WHERE email = %s",
            (email,)
        )
        if cur.fetchone():
            print("  Cet email est déjà utilisé par un étudiant.")
            cur.close()
            conn.close()
            return
        cur.execute(
            "SELECT id FROM utilisateurs WHERE email = %s",
            (email,)
        )
        if cur.fetchone():
            print("  Cet email est déjà utilisé.")
            cur.close()
            conn.close()
            return

    if mdp:
        cur.execute(
            "UPDATE enseignants SET nom=%s, email=%s, matiere=%s, password=%s WHERE id=%s",
            (nom, email, matiere, mdp, enseignant_id)
        )
    else:
        cur.execute(
            "UPDATE enseignants SET nom=%s, email=%s, matiere=%s WHERE id=%s",
            (nom, email, matiere, enseignant_id)
        )

    conn.commit()
    cur.close()
    conn.close()
    print("  Informations mises à jour.")